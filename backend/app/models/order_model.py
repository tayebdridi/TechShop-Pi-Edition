
from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import relationship

from backend.app.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    order_number = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )

    customer_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    seller_id = Column(
        Integer,
        ForeignKey("sellers.id"),
        nullable=False,
        index=True,
    )

    total_pi = Column(Numeric(18, 8), nullable=False)
    commission_rate = Column(Numeric(5, 4), nullable=False)
    commission_pi = Column(Numeric(18, 8), nullable=False)
    seller_net_pi = Column(Numeric(18, 8), nullable=False)

    status = Column(
        String(30),
        default="pending_payment",
        nullable=False,
        index=True,
    )

    # Shipping address snapshot
    recipient_name = Column(String(150), nullable=False)
    recipient_phone = Column(String(30), nullable=False)
    shipping_country = Column(String(100), nullable=False)
    shipping_state = Column(String(100), nullable=True)
    shipping_city = Column(String(100), nullable=False)
    shipping_postal_code = Column(String(30), nullable=True)
    shipping_address_line1 = Column(String(255), nullable=False)
    shipping_address_line2 = Column(String(255), nullable=True)
    shipping_notes = Column(String(500), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    expires_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    customer = relationship("User", back_populates="orders")
    seller = relationship("Seller", back_populates="orders")

    items = relationship(
        "OrderItem",
        back_populates="order",
    )

    payments = relationship(
        "Payment",
        back_populates="order",
    )

    __table_args__ = (
        CheckConstraint("total_pi > 0"),
        CheckConstraint("commission_rate >= 0 AND commission_rate <= 1"),
        CheckConstraint("commission_pi >= 0"),
        CheckConstraint("seller_net_pi >= 0"),
    )


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False,
        index=True,
    )

    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False,
    )

    store_id = Column(
        Integer,
        ForeignKey("stores.id"),
        nullable=False,
        index=True,
    )

    product_name = Column(String(150), nullable=False)
    store_name = Column(String(150), nullable=False)

    quantity = Column(Integer, nullable=False)
    unit_price_pi = Column(Numeric(18, 8), nullable=False)
    subtotal_pi = Column(Numeric(18, 8), nullable=False)

    order = relationship("Order", back_populates="items")
    product = relationship("Product")
    store = relationship("Store")

    __table_args__ = (
        CheckConstraint("quantity > 0"),
        CheckConstraint("unit_price_pi > 0"),
        CheckConstraint("subtotal_pi > 0"),
    )
