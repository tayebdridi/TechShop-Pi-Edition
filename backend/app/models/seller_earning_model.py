
from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
)

from backend.app.database import Base


class SellerEarning(Base):
    __tablename__ = "seller_earnings"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False,
        unique=True,
        index=True,
    )

    seller_id = Column(
        Integer,
        ForeignKey("sellers.id"),
        nullable=False,
        index=True,
    )

    amount_pi = Column(Numeric(18, 8), nullable=False)

    status = Column(
        String(30),
        default="pending_delivery",
        nullable=False,
        index=True,
    )

    delivery_confirmed_at = Column(DateTime(timezone=True), nullable=True)
    available_at = Column(DateTime(timezone=True), nullable=True)
    paid_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    __table_args__ = (
        CheckConstraint("amount_pi > 0"),
    )
