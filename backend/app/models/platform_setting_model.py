
from sqlalchemy import Column, DateTime, Integer, String, func

from backend.app.database import Base


class PlatformSetting(Base):
    __tablename__ = "platform_settings"

    id = Column(Integer, primary_key=True, index=True)

    setting_key = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
    )

    setting_value = Column(String(255), nullable=False)

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
