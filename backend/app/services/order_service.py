
import secrets
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy.orm import Session

from backend.app.models.cart_model import Cart, CartItem
from backend.app.models.country_model import (
    Country,
    PlatformCountryConfig,
    SellerShippingCountry,
)

from backend.app.models.order_model import Order, OrderItem
from backend.app.models.payment_model import Payment
from backend.app.models.platform_setting_model import PlatformSetting
from backend.app.models.product_model import Product
from backend.app.models.store_model import Store
from backend.app.models.seller_model import Seller
from backend.app.models.user_model import User


PI_DECIMAL = Decimal("0.00000001")
DEFAULT_COMMISSION_RATE = Decimal("0.05")
PAYMENT_EXPIRATION_MINUTES = 15


class CheckoutError(Exception):
    pass


def get_commission_rate(db: Session) -> Decimal:
    setting = db.query(PlatformSetting).filter(
        PlatformSetting.setting_key == "platform_commission_rate"
    ).first()

    if setting is None:
        return DEFAULT_COMMISSION_RATE

    try:
        rate = Decimal(setting.setting_value)
    except Exception:
        raise CheckoutError("Invalid platform commission configuration.")

    if not rate.is_finite() or rate < 0 or rate > 1:
        raise CheckoutError("Platform commission must be between 0 and 1.")

    return rate


def create_checkout(
    db: Session,
    customer_id: int,
    checkout_data,
):
    try:
        # 1. Validate customer
        customer = db.query(User).filter(
            User.id == customer_id
        ).first()

        if customer is None or not customer.is_active:
            raise CheckoutError("Customer not found or inactive.")

        if customer.country_id is None:
            raise CheckoutError("Customer country is not configured.")

        customer_country_config = db.query(
            PlatformCountryConfig
        ).filter(
            PlatformCountryConfig.country_id == customer.country_id,
            PlatformCountryConfig.pi_buying_enabled.is_(True),
        ).first()

        if customer_country_config is None:
            raise CheckoutError(
                "Pi buying is not available in the customer's country."
            )

        # 2. Validate delivery country
        shipping_country = db.query(Country).filter(
            Country.id == checkout_data.shipping_country_id,
            Country.is_active.is_(True),
        ).first()

        if shipping_country is None:
            raise CheckoutError("Delivery country is unavailable.")

        # 3. Retrieve customer's cart
        cart = db.query(Cart).filter(
            Cart.user_id == customer_id
        ).first()

        if cart is None:
            raise CheckoutError("Shopping cart not found.")

        cart_items = db.query(CartItem).filter(
            CartItem.cart_id == cart.id
        ).all()

        if not cart_items:
            raise CheckoutError("Shopping cart is empty.")

        # 4. Validate products and group items by seller
        seller_groups = {}

        for cart_item in cart_items:
            product = db.query(Product).filter(
                Product.id == cart_item.product_id
            ).first()

            if product is None:
                raise CheckoutError(
                    f"Product {cart_item.product_id} no longer exists."
                )

            if not product.is_published or product.is_suspended:
                raise CheckoutError(
                    f"Product '{product.name}' is unavailable."
                )

            store = db.query(Store).filter(
                Store.id == product.store_id
            ).first()

            if (
                store is None
                or not store.is_published
                or store.is_suspended
            ):
                raise CheckoutError(
                    f"The store for '{product.name}' is unavailable."
                )

            seller = db.query(Seller).filter(
                Seller.id == store.seller_id
            ).first()

            if (
                seller is None
                or not seller.is_active
                or seller.is_suspended
            ):
                raise CheckoutError(
                    f"The seller for '{product.name}' is unavailable."
                )

            # Seller's country must allow Pi selling
            seller_country_config = db.query(
                PlatformCountryConfig
            ).filter(
                PlatformCountryConfig.country_id == seller.country_id,
                PlatformCountryConfig.pi_selling_enabled.is_(True),
            ).first()

            if seller_country_config is None:
                raise CheckoutError(
                    f"Pi selling is unavailable for seller '{seller.display_name}'."
                )

            # Seller must deliver to the selected country
            shipping_allowed = db.query(
                SellerShippingCountry
            ).filter(
                SellerShippingCountry.seller_id == seller.id,
                SellerShippingCountry.country_id == shipping_country.id,
                SellerShippingCountry.is_enabled.is_(True),
            ).first()

            if shipping_allowed is None:
                raise CheckoutError(
                    f"Seller '{seller.display_name}' does not deliver "
                    f"to {shipping_country.name}."
                )

            available_stock = (
                product.stock_quantity - product.reserved_quantity
            )

            if available_stock < cart_item.quantity:
                raise CheckoutError(
                    f"Insufficient stock for '{product.name}'."
                )

            if seller.id not in seller_groups:
                seller_groups[seller.id] = {
                    "seller": seller,
                    "items": [],
                }

            seller_groups[seller.id]["items"].append({
                "cart_item": cart_item,
                "product": product,
                "store": store,
                "quantity": cart_item.quantity,
                "unit_price": Decimal(str(product.price_pi)),
            })

        # 5. Calculate commission and expiration
        commission_rate = get_commission_rate(db)

        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(
            minutes=PAYMENT_EXPIRATION_MINUTES
        )

        created_orders = []
        total_checkout_amount = Decimal("0")

        # 6. Reserve stock and create one order per seller
        for group in seller_groups.values():
            seller = group["seller"]
            items = group["items"]

            order_total = sum(
                item["unit_price"] * item["quantity"]
                for item in items
            ).quantize(PI_DECIMAL, rounding=ROUND_HALF_UP)

            commission = (
                order_total * commission_rate
            ).quantize(PI_DECIMAL, rounding=ROUND_HALF_UP)

            seller_net = order_total - commission

            # Reserve stock using a conditional update.
            # This prevents reserving more than the available quantity.
            for item in items:
                product = item["product"]
                quantity = item["quantity"]

                rows_updated = db.query(Product).filter(
                    Product.id == product.id,
                    Product.stock_quantity - Product.reserved_quantity
                    >= quantity,
                ).update(
                    {
                        Product.reserved_quantity:
                            Product.reserved_quantity + quantity
                    },
                    synchronize_session=False,
                )

                if rows_updated != 1:
                    raise CheckoutError(
                        f"Stock changed during checkout for '{product.name}'."
                    )

            order = Order(
                order_number=f"TS-{secrets.token_hex(8).upper()}",
                customer_id=customer.id,
                seller_id=seller.id,
                total_pi=order_total,
                commission_rate=commission_rate,
                commission_pi=commission,
                seller_net_pi=seller_net,
                status="pending_payment",
                recipient_name=checkout_data.recipient_name,
                recipient_phone=checkout_data.recipient_phone,
                shipping_country=shipping_country.name,
                shipping_state=checkout_data.shipping_state,
                shipping_city=checkout_data.shipping_city,
                shipping_postal_code=checkout_data.shipping_postal_code,
                shipping_address_line1=checkout_data.shipping_address_line1,
                shipping_address_line2=checkout_data.shipping_address_line2,
                shipping_notes=checkout_data.shipping_notes,
                expires_at=expires_at,
            )

            order.items = [
                OrderItem(
                    product_id=item["product"].id,
                    store_id=item["store"].id,
                    product_name=item["product"].name,
                    store_name=item["store"].name,
                    quantity=item["quantity"],
                    unit_price_pi=item["unit_price"],
                    subtotal_pi=(
                        item["unit_price"] * item["quantity"]
                    ).quantize(PI_DECIMAL),
                )
                for item in items
            ]

            db.add(order)
            db.flush()

            # Prepare one payment record for this seller's order.
            db.add(
                Payment(
                    order_id=order.id,
                    amount_pi=order_total,
                    status="created",
                )
            )

            created_orders.append(order)
            total_checkout_amount += order_total

        # 7. Empty the cart only after all orders are created
        for cart_item in cart_items:
            db.delete(cart_item)

        # 8. Commit everything together
        db.commit()

        for order in created_orders:
            db.refresh(order)

        return {
            "orders": created_orders,
            "total_orders": len(created_orders),
            "total_amount_pi": total_checkout_amount,
        }

    except Exception:
        db.rollback()
        raise


def expire_pending_orders(db: Session):
    now = datetime.now(timezone.utc)

    try:
        expired_orders = db.query(Order).filter(
            Order.status == "pending_payment",
            Order.expires_at.isnot(None),
            Order.expires_at <= now,
        ).all()

        expired_count = 0

        for order in expired_orders:
            for item in order.items:
                rows_updated = db.query(Product).filter(
                    Product.id == item.product_id,
                    Product.reserved_quantity >= item.quantity,
                ).update(
                    {
                        Product.reserved_quantity:
                            Product.reserved_quantity - item.quantity
                    },
                    synchronize_session=False,
                )

                if rows_updated != 1:
                    raise CheckoutError(
                        f"Reserved stock inconsistency for product "
                        f"{item.product_id}."
                    )

            order.status = "expired"

            for payment in order.payments:
                if payment.status == "created":
                    payment.status = "expired"

            expired_count += 1

        db.commit()

        return {"expired_count": expired_count}

    except Exception:
        db.rollback()
        raise

def get_customer_orders(db: Session, customer_id: int):
    return (
        db.query(Order)
        .filter(Order.customer_id == customer_id)
        .order_by(Order.created_at.desc())
        .all()
    )

def get_seller_orders(db: Session, seller_id: int):
    return (
        db.query(Order)
        .filter(Order.seller_id == seller_id)
        .order_by(Order.created_at.desc())
        .all()
    )
