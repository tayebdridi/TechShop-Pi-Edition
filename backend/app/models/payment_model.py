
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


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False,
        index=True,
    )

    pi_payment_id = Column(
        String(150),
        unique=True,
        nullable=True,
    )

    pi_txid = Column(
        String(150),
        unique=True,
        nullable=True,
    )

    amount_pi = Column(Numeric(18, 8), nullable=False)

    status = Column(
        String(30),
        default="created",
        nullable=False,
        index=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    completed_at = Column(DateTime(timezone=True), nullable=True)

    order = relationship("Order", back_populates="payments")

    __table_args__ = (
        CheckConstraint("amount_pi > 0"),
    )
