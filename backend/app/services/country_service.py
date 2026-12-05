
from sqlalchemy.orm import Session

from backend.app.models import Country
from backend.app.schemas.country_schema import CountryCreate, CountryUpdate


def create_country(db: Session, country_data: CountryCreate):
    country = Country(
        iso_code=country_data.iso_code.upper(),
        name=country_data.name,
        phone_prefix=country_data.phone_prefix,
    )

    db.add(country)
    db.commit()
    db.refresh(country)

    return country


def get_country(db: Session, country_id: int):
    return db.query(Country).filter(Country.id == country_id).first()


def get_country_by_code(db: Session, iso_code: str):
    return (
        db.query(Country)
        .filter(Country.iso_code == iso_code.upper())
        .first()
    )


def get_countries(db: Session, active_only: bool = False):
    query = db.query(Country)

    if active_only:
        query = query.filter(Country.is_active.is_(True))

    return query.order_by(Country.name.asc()).all()


def update_country(
    db: Session,
    country: Country,
    country_data: CountryUpdate,
):
    update_data = country_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(country, field, value)

    db.commit()
    db.refresh(country)

    return country
