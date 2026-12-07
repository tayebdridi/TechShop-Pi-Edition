
from sqlalchemy.orm import Session

from backend.app.models.store_model import Store
from backend.app.models.seller_model import Seller


class SellerNotFoundError(Exception):
    pass


class SellerInactiveError(Exception):
    pass


class StoreSlugAlreadyExistsError(Exception):
    pass


class StoreNotFoundError(Exception):
    pass


def create_store(db: Session, seller_id: int, store_data):
    seller = db.query(Seller).filter(
        Seller.id == seller_id
    ).first()

    if not seller:
        raise SellerNotFoundError

    if not seller.is_active or seller.is_suspended:
        raise SellerInactiveError

    normalized_slug = store_data.slug.strip().lower()

    existing_store = db.query(Store).filter(
        Store.slug == normalized_slug
    ).first()

    if existing_store:
        raise StoreSlugAlreadyExistsError

    store = Store(
        seller_id=seller_id,
        name=store_data.name,
        slug=normalized_slug,
        description=store_data.description,
        logo_url=str(store_data.logo_url) if store_data.logo_url else None,
    )

    db.add(store)
    db.commit()
    db.refresh(store)

    return store


def get_store(db: Session, store_id: int):
    return db.query(Store).filter(
        Store.id == store_id
    ).first()


def get_store_by_slug(db: Session, slug: str):
     return db.query(Store).join(Store.seller).filter(
        Store.slug == slug.lower().strip(),
        Store.is_published == True,
        Store.is_suspended == False,
        Seller.is_active == True,
        Seller.is_suspended == False
    ).first()


def get_stores(db: Session, published_only: bool = False):
    query = db.query(Store)

    if published_only:
        query = query.join(Store.seller).filter(
            Store.is_published == True,
            Store.is_suspended == False,
            Seller.is_active == True,
            Seller.is_suspended == False
        )

    return query.all()

def get_public_store(db: Session, store_id: int):
    return db.query(Store).join(Store.seller).filter(
        Store.id == store_id,
        Store.is_published == True,
        Store.is_suspended == False,
        Seller.is_active == True,
        Seller.is_suspended == False
    ).first()

def get_seller_stores(db: Session, seller_id: int):
    return db.query(Store).filter(
        Store.seller_id == seller_id
    ).all()


def update_store(db: Session, store: Store, store_data):
    if store_data.name is not None:
        store.name = store_data.name

    if store_data.description is not None:
        store.description = store_data.description

    if store_data.logo_url is not None:
        store.logo_url = str(store_data.logo_url)

    db.commit()
    db.refresh(store)

    return store


def publish_store(db: Session, store: Store):
    seller = db.query(Seller).filter(
        Seller.id == store.seller_id
    ).first()

    if not seller or not seller.is_active or seller.is_suspended:
        raise SellerInactiveError

    if store.is_suspended:
        raise SellerInactiveError

    store.is_published = True

    db.commit()
    db.refresh(store)

    return store


def unpublish_store(db: Session, store: Store):
    store.is_published = False

    db.commit()
    db.refresh(store)

    return store
