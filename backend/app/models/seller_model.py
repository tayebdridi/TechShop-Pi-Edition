
from sqlalchemy import (Boolean, Column, DateTime, ForeignKey, Integer, String, func,)
from sqlalchemy.orm import relationship

from backend.app.database import Base

class Seller(Base):
    __tablename__ = "sellers"
    
    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False,
    )

    country_id = Column(
        Integer,
        ForeignKey("countries.id"),
        nullable=False,
    )

    display_name = Column(String(150), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    is_active = Column(Boolean, default=True, nullable=False)
    is_suspended = Column(Boolean, default=False, nullable=False)

    # Relationships
    user = relationship("User", back_populates="seller")
    country = relationship("Country")

    stores = relationship(
        "Store",
        back_populates="seller",
    )

    shipping_countries = relationship(
        "SellerShippingCountry",
    )

    orders = relationship(
        "Order",
        back_populates="seller"
    )
