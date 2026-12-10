
from sqlalchemy import (Boolean, Column, DateTime, ForeignKey, Integer, String, func, false)
from sqlalchemy.orm import relationship

from backend.app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    pi_uid = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
    )

    username = Column(String(100), nullable=True)

    country_id = Column(
        Integer,
        ForeignKey("countries.id"),
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    is_active = Column(Boolean, default=True, nullable=False)
    is_admin = Column(Boolean, default=False, server_default=false(),
        nullable=False,
    )

    # Relationships
    country = relationship("Country")

    seller = relationship(
        "Seller",
        back_populates="user",
        uselist=False,
    )

    cart = relationship(
        "Cart",
        back_populates="user",
        uselist=False,
    )

    orders = relationship(
        "Order",
        back_populates="customer",
    )
