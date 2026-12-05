
import secrets
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_

from backend.app.models.product_model import Product
from backend.app.models.order_model import Order, OrderItem
from backend.app.schemas.order_schema import OrderCreate

from datetime import datetime, timedelta, timezone

# Service pour créer une commande
def create_order(
    db: Session,
    customer_pi_uid: str,
    order_data: OrderCreate
):
    try:
        # Refuser les produits répétés dans la même commande
        product_ids = [item.product_id for item in order_data.items]

        if len(product_ids) != len(set(product_ids)):
            raise HTTPException(
                status_code=400,
                detail="A product can only appear once in an order"
            )

        order_items = []
        total_pi = Decimal("0")

        # Vérifier les produits et calculer les montants
        for item in order_data.items:
            product = db.query(Product).filter(
                Product.id == item.product_id
            ).first()

            if product is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Product {item.product_id} not found"
                )

            if not product.is_active:
                raise HTTPException(
                    status_code=400,
                    detail=f"Product {product.name} is inactive"
                )

            available_stock = (
    product.stock_quantity - product.reserved_quantity
)

            if available_stock < item.quantity:
                raise HTTPException(
                status_code=400,
                detail=f"Insufficient available stock for {product.name}"
            )

            unit_price = Decimal(str(product.price_pi))
            subtotal = unit_price * item.quantity

            order_items.append(
                OrderItem(
                    product_id=product.id,
                    product_name=product.name,
                    quantity=item.quantity,
                    unit_price_pi=unit_price,
                    subtotal_pi=subtotal
                )
            )

            product.reserved_quantity += item.quantity

            total_pi += subtotal

        # Créer la commande
        order = Order(
            order_number=f"TS-{secrets.token_hex(8).upper()}",
            customer_pi_uid=customer_pi_uid,
            total_pi=total_pi,
            status="pending_payment",
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=15)
        )

        order.items = order_items

        db.add(order)
        db.commit()
        db.refresh(order)

        return order

    except Exception:
        db.rollback()
        raise

# Service pour récupérer une commande par son ID et le Pi UID du client
def get_order(
    db: Session,
    order_id: int,
    customer_pi_uid: str
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.customer_pi_uid == customer_pi_uid
    ).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order

# Service pour récupérer une commande par son numéro et le Pi UID du client
# Vérifier qu'une commande peut encore être payée
def get_payable_order(
    db: Session,
    order_id: int,
    customer_pi_uid: str
):
    order = get_order(
        db=db,
        order_id=order_id,
        customer_pi_uid=customer_pi_uid
    )

    if order.status != "pending_payment":
        raise HTTPException(
            status_code=400,
            detail="This order is not awaiting payment"
        )

    if order.expires_at is None:
        raise HTTPException(
            status_code=400,
            detail="This order has no payment expiration time"
        )

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    expires_at = order.expires_at

    if expires_at.tzinfo is not None:
        expires_at = expires_at.astimezone(
            timezone.utc
        ).replace(tzinfo=None)

    if expires_at <= now:
        raise HTTPException(
            status_code=400,
            detail="Payment period has expired"
        )

    return order

# Service pour récupérer toutes les commandes d'un client par son Pi UID
def get_customer_orders(
    db: Session,
    customer_pi_uid: str
):
    return db.query(Order).filter(
        Order.customer_pi_uid == customer_pi_uid
    ).order_by(
        Order.created_at.desc()
    ).all()

# Service pour annuler une commande
def cancel_order(
    db: Session,
    order_id: int,
    customer_pi_uid: str
):
    order = get_order(
        db=db,
        order_id=order_id,
        customer_pi_uid=customer_pi_uid
    )

    if order.status != "pending_payment":
        raise HTTPException(
            status_code=400,
            detail="Only orders pending payment can be cancelled"
        )

    try:
        for item in order.items:
            product = db.query(Product).filter(
                Product.id == item.product_id
            ).with_for_update().first()

            if product is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Product {item.product_id} not found"
                )

            if product.reserved_quantity < item.quantity:
                raise HTTPException(
                    status_code=400,
                    detail="Reserved stock inconsistency"
                )

            product.reserved_quantity -= item.quantity

        order.status = "cancelled"

        db.commit()
        db.refresh(order)

        return order

    except Exception:
        db.rollback()
        raise

# Service pour expirer les commandes en attente de paiement après un certain délai
def expire_pending_orders(db: Session):
    now = datetime.now(timezone.utc)

    expired_orders = db.query(Order).filter(
        Order.status == "pending_payment",
        Order.expires_at <= now
    ).all()

    expired_count = 0

    try:
        for order in expired_orders:
            for item in order.items:
                product = db.query(Product).filter(
                    Product.id == item.product_id
                ).first()

                if product is None:
                    raise HTTPException(
                        status_code=404,
                        detail=f"Product {item.product_id} not found"
                    )

                if product.reserved_quantity < item.quantity:
                    raise HTTPException(
                        status_code=400,
                        detail="Reserved stock inconsistency"
                    )

                product.reserved_quantity -= item.quantity

            order.status = "expired"
            expired_count += 1

        db.commit()
        return {"expired_count": expired_count}

    except Exception:
        db.rollback()
        raise