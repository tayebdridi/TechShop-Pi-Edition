
from sqlalchemy.orm import Session

from backend.app.models import (
    Seller,
    Country,
    SellerShippingCountry,
)
from backend.app.schemas.seller_shipping_schema import (
    SellerShippingCreate,
    SellerShippingUpdate,
)


class SellerNotFoundError(Exception):
    pass


class CountryNotFoundError(Exception):
    pass


class ShippingCountryAlreadyExistsError(Exception):
    pass


def create_shipping_country(
    db: Session,
    seller_id: int,
    shipping_data: SellerShippingCreate,
):
    seller = db.query(Seller).filter(
        Seller.id == seller_id
    ).first()

    if seller is None:
        raise SellerNotFoundError()

    country = db.query(Country).filter(
        Country.id == shipping_data.country_id
    ).first()

    if country is None or not country.is_active:
        raise CountryNotFoundError()

    existing = db.query(SellerShippingCountry).filter(
        SellerShippingCountry.seller_id == seller_id,
        SellerShippingCountry.country_id == shipping_data.country_id,
    ).first()

    if existing:
        raise ShippingCountryAlreadyExistsError()

    shipping_country = SellerShippingCountry(
        seller_id=seller_id,
        country_id=shipping_data.country_id,
        is_enabled=shipping_data.is_enabled,
    )

    db.add(shipping_country)
    db.commit()
    db.refresh(shipping_country)

    return shipping_country


def get_seller_shipping_countries(
    db: Session,
    seller_id: int,
    enabled_only: bool = False,
):
    query = db.query(SellerShippingCountry).filter(
        SellerShippingCountry.seller_id == seller_id
    )

    if enabled_only:
        query = query.filter(
            SellerShippingCountry.is_enabled.is_(True)
        )

    return query.all()


def update_shipping_country(
    db: Session,
    shipping_country: SellerShippingCountry,
    shipping_data: SellerShippingUpdate,
):
    shipping_country.is_enabled = shipping_data.is_enabled

    db.commit()
    db.refresh(shipping_country)

    return shipping_country


def get_shipping_country(
    db: Session,
    seller_id: int,
    shipping_id: int,
):
    return db.query(SellerShippingCountry).filter(
        SellerShippingCountry.id == shipping_id,
        SellerShippingCountry.seller_id == seller_id,
    ).first()
