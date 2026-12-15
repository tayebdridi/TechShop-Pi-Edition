
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)

from backend.app.database import Base


class StoreModerationCase(Base):
    __tablename__ = "store_moderation_cases"

    id = Column(Integer, primary_key=True, index=True)

    store_id = Column(
        Integer,
        ForeignKey("stores.id"),
        nullable=False,
        index=True,
    )

    seller_id = Column(
        Integer,
        ForeignKey("sellers.id"),
        nullable=False,
        index=True,
    )

    reported_by_user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True,
    )

    violation_type = Column(String(100), nullable=False)
    severity = Column(String(30), default="medium", nullable=False)
    description = Column(Text, nullable=False)
    evidence = Column(Text, nullable=True)

    status = Column(
        String(30),
        default="open",
        nullable=False,
        index=True,
    )
    decision = Column(String(30), nullable=True)
    suspension_triggered = Column(
        Boolean,
        default=False,
        nullable=False,
    )

    seller_response = Column(Text, nullable=True)
    resolution = Column(Text, nullable=True)

    resolved_by_admin_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
