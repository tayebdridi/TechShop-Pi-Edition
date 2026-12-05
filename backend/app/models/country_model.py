
from sqlalchemy import (
    Boolean,
    Column,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from backend.app.database import Base


class Country(Base):
    __tablename__ = "countries"

    id = Column(Integer, primary_key=True, index=True)
    iso_code = Column(String(2), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    phone_prefix = Column(String(10), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)


class PlatformCountryConfig(Base):
    __tablename__ = "platform_country_configs"

    id = Column(Integer, primary_key=True, index=True)

    country_id = Column(
        Integer,
        ForeignKey("countries.id"),
        unique=True,
        nullable=False,
    )

    pi_buying_enabled = Column(Boolean, default=False, nullable=False)
    pi_selling_enabled = Column(Boolean, default=False, nullable=False)


class SellerShippingCountry(Base):
    __tablename__ = "seller_shipping_countries"

    id = Column(Integer, primary_key=True, index=True)

    seller_id = Column(
        Integer,
        ForeignKey("sellers.id"),
        nullable=False,
    )

    country_id = Column(
        Integer,
        ForeignKey("countries.id"),
        nullable=False,
    )

    is_enabled = Column(Boolean, default=True, nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "seller_id",
            "country_id",
            name="uq_seller_shipping_country",
        ),
    )
