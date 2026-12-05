
from decimal import Decimal

from sqlalchemy.orm import Session

from backend.app.models.cart_model import Cart, CartItem
from backend.app.models.product_model import Product
from backend.app.models.store_model import Store
from backend.app.models.seller_model import Seller
from backend.app.models.user_model import User


class UserNotFoundError(Exception):
    pass


class CartNotFoundError(Exception):
    pass


class CartItemNotFoundError(Exception):
    pass


class ProductUnavailableError(Exception):
    pass


class InsufficientStockError(Exception):
    pass


def get_or_create_cart(db: Session, user_id: int):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise UserNotFoundError

    cart = db.query(Cart).filter(
        Cart.user_id == user_id
    ).first()

    if not cart:
        cart = Cart(user_id=user_id)
        db.add(cart)
        db.commit()
        db.refresh(cart)

    return cart


def get_cart(db: Session, user_id: int):
    cart = get_or_create_cart(db, user_id)

    items = []
    total_items = 0
    total_price_pi = Decimal("0")

    for item in cart.items:
        product = item.product

        subtotal = product.price_pi * item.quantity

        items.append({
            "id": item.id,
            "product_id": product.id,
            "quantity": item.quantity,
            "product_name": product.name,
            "price_pi": product.price_pi,
            "image_url": product.image_url,
        })

        total_items += item.quantity
        total_price_pi += subtotal

    return {
        "id": cart.id,
        "user_id": cart.user_id,
        "items": items,
        "total_items": total_items,
        "total_price_pi": total_price_pi,
    }


def add_item(db: Session, user_id: int, product_id: int, quantity: int):
    cart = get_or_create_cart(db, user_id)

    product = db.query(Product).join(
        Store, Product.store_id == Store.id
    ).join(
        Seller, Store.seller_id == Seller.id
    ).filter(
        Product.id == product_id,
        Product.is_published.is_(True),
        Product.is_suspended.is_(False),
        Store.is_published.is_(True),
        Store.is_suspended.is_(False),
        Seller.is_active.is_(True),
        Seller.is_suspended.is_(False),
    ).first()

    if not product:
        raise ProductUnavailableError

    available_stock = (
        product.stock_quantity - product.reserved_quantity
    )

    existing_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.product_id == product_id
    ).first()

    current_quantity = existing_item.quantity if existing_item else 0
    new_quantity = current_quantity + quantity

    if new_quantity > available_stock:
        raise InsufficientStockError

    if existing_item:
        existing_item.quantity = new_quantity
    else:
        db.add(CartItem(
            cart_id=cart.id,
            product_id=product_id,
            quantity=quantity,
        ))

    db.commit()

    return get_cart(db, user_id)


def update_item(
    db: Session,
    user_id: int,
    item_id: int,
    quantity: int
):
    cart = db.query(Cart).filter(
        Cart.user_id == user_id
    ).first()

    if not cart:
        raise CartNotFoundError

    item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.cart_id == cart.id
    ).first()

    if not item:
        raise CartItemNotFoundError

    product = item.product

    available_stock = (
        product.stock_quantity - product.reserved_quantity
    )

    if quantity > available_stock:
        raise InsufficientStockError

    item.quantity = quantity

    db.commit()

    return get_cart(db, user_id)


def remove_item(db: Session, user_id: int, item_id: int):
    cart = db.query(Cart).filter(
        Cart.user_id == user_id
    ).first()

    if not cart:
        raise CartNotFoundError

    item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.cart_id == cart.id
    ).first()

    if not item:
        raise CartItemNotFoundError

    db.delete(item)
    db.commit()

    return get_cart(db, user_id)
