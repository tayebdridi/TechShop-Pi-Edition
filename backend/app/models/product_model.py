
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from backend.app.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)

    store_id = Column(
        Integer,
        ForeignKey("stores.id"),
        nullable=False,
        index=True,
    )
    
    cart_items = relationship(
        "CartItem",
        back_populates="product",
    )
    
    sku = Column(String(50), nullable=False)
    name = Column(String(150), nullable=False, index=True)
    description = Column(Text, nullable=True)

    price_pi = Column(Numeric(18, 8), nullable=False)

    stock_quantity = Column(Integer, default=0, nullable=False)
    reserved_quantity = Column(Integer, default=0, nullable=False)

    image_url = Column(String(500), nullable=True)

    is_published = Column(Boolean, default=False, nullable=False)
    is_suspended = Column(Boolean, default=False, nullable=False)

    # Relationships
    store = relationship("Store", back_populates="products")

    __table_args__ = (
        UniqueConstraint(
            "store_id",
            "sku",
            name="uq_product_store_sku",
        ),
        CheckConstraint("price_pi > 0", name="ck_product_price_positive"),
        CheckConstraint("stock_quantity >= 0", name="ck_product_stock_nonnegative"),
        CheckConstraint("reserved_quantity >= 0", name="ck_product_reserved_nonnegative"),
        CheckConstraint(
            "reserved_quantity <= stock_quantity",
            name="ck_product_reserved_lte_stock",
        ),
    )
