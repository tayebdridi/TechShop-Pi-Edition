
from sqlalchemy.orm import Session

from backend.app.models import Country, PlatformCountryConfig
from backend.app.schemas.country_config_schema import (
    CountryConfigCreate,
    CountryConfigUpdate,
)


def create_country_config(
    db: Session,
    config_data: CountryConfigCreate,
):
    country = db.query(Country).filter(
        Country.id == config_data.country_id
    ).first()

    if country is None:
        return None

    existing = db.query(PlatformCountryConfig).filter(
        PlatformCountryConfig.country_id == config_data.country_id
    ).first()

    if existing:
        return None

    config = PlatformCountryConfig(**config_data.model_dump())

    db.add(config)
    db.commit()
    db.refresh(config)

    return config


def get_country_config(db: Session, country_id: int):
    return db.query(PlatformCountryConfig).filter(
        PlatformCountryConfig.country_id == country_id
    ).first()


def get_all_country_configs(db: Session):
    return db.query(PlatformCountryConfig).all()


def update_country_config(
    db: Session,
    config: PlatformCountryConfig,
    config_data: CountryConfigUpdate,
):
    update_data = config_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(config, field, value)

    db.commit()
    db.refresh(config)

    return config
