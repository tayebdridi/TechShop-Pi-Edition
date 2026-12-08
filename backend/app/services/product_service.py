
from sqlalchemy.orm import Session

from backend.app.models.product_model import Product
from backend.app.models.store_model import Store
from backend.app.models.seller_model import Seller


class StoreNotFoundError(Exception):
    pass


class SellerInactiveError(Exception):
    pass


class StoreInactiveError(Exception):
    pass


class ProductNotFoundError(Exception):
    pass


class ProductSKUAlreadyExistsError(Exception):
    pass


class ReservedStockError(Exception):
    pass


def create_product(db: Session, store_id: int, seller_id: int, product_data):
    # Vérifier la boutique et son propriétaire
    store = db.query(Store).filter(
        Store.id == store_id,
        Store.seller_id == seller_id
    ).first()

    if not store:
        raise StoreNotFoundError

    seller = db.query(Seller).filter(
        Seller.id == seller_id
    ).first()

    if not seller or not seller.is_active or seller.is_suspended:
        raise SellerInactiveError

    if store.is_suspended:
        raise StoreInactiveError

    # Normaliser le SKU
    normalized_sku = product_data.sku.strip().upper()

    # Vérifier l'unicité du SKU dans cette boutique
    existing_product = db.query(Product).filter(
        Product.store_id == store_id,
        Product.sku == normalized_sku
    ).first()

    if existing_product:
        raise ProductSKUAlreadyExistsError

    product = Product(
        store_id=store_id,
        sku=normalized_sku,
        name=product_data.name,
        description=product_data.description,
        price_pi=product_data.price_pi,
        stock_quantity=product_data.stock_quantity,
        image_url=product_data.image_url,
    )

    db.add(product)
    db.commit()
    db.refresh(product)

    return product


def get_product(db: Session, product_id: int):
    return db.query(Product).filter(
        Product.id == product_id
    ).first()


def get_public_products(db: Session):
    return (
        db.query(Product)
        .join(Product.store)
        .join(Store.seller)
        .filter(
            Product.is_published.is_(True),
            Product.is_suspended.is_(False),
            Store.is_published.is_(True),
            Store.is_suspended.is_(False),
            Seller.is_active.is_(True),
            Seller.is_suspended.is_(False),
        )
        .all()
    )


def get_public_product(db: Session, product_id: int):
    return (
        db.query(Product)
        .join(Product.store)
        .join(Store.seller)
        .filter(
            Product.id == product_id,
            Product.is_published.is_(True),
            Product.is_suspended.is_(False),
            Store.is_published.is_(True),
            Store.is_suspended.is_(False),
            Seller.is_active.is_(True),
            Seller.is_suspended.is_(False),
        )
        .first()
    )


def get_seller_products(db: Session, seller_id: int):
    return (
        db.query(Product)
        .join(Product.store)
        .filter(Store.seller_id == seller_id)
        .all()
    )


def update_product(db: Session, product: Product, product_data):
    update_data = product_data.model_dump(exclude_unset=True)

    if not update_data:
        return product

    store = db.query(Store).filter(
        Store.id == product.store_id
    ).first()

    if not store:
        raise StoreNotFoundError

    seller = db.query(Seller).filter(
        Seller.id == store.seller_id
    ).first()

    if not seller or not seller.is_active or seller.is_suspended:
        raise SellerInactiveError

    if store.is_suspended:
        raise StoreInactiveError

    new_stock = update_data.get(
        "stock_quantity",
        product.stock_quantity
    )

    if new_stock < product.reserved_quantity:
        raise ReservedStockError

    for field, value in update_data.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)

    return product


def publish_product(db: Session, product: Product):
    store = db.query(Store).filter(
        Store.id == product.store_id
    ).first()

    if not store:
        raise StoreNotFoundError

    seller = db.query(Seller).filter(
        Seller.id == store.seller_id
    ).first()

    if not seller or not seller.is_active or seller.is_suspended:
        raise SellerInactiveError

    if store.is_suspended:
        raise StoreInactiveError

    product.is_published = True

    db.commit()
    db.refresh(product)

    return product


def unpublish_product(db: Session, product: Product):
    store = db.query(Store).filter(
        Store.id == product.store_id
    ).first()

    if not store:
        raise StoreNotFoundError

    seller = db.query(Seller).filter(
        Seller.id == store.seller_id
    ).first()

    if not seller or not seller.is_active or seller.is_suspended:
        raise SellerInactiveError

    if store.is_suspended:
        raise StoreInactiveError

    product.is_published = False

    db.commit()
    db.refresh(product)

    return product
