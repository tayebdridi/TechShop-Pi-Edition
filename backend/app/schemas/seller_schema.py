
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SellerCreate(BaseModel):
    country_id: int
    display_name: str = Field(min_length=2, max_length=150)


class SellerUpdate(BaseModel):
    display_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )


class SellerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    country_id: int
    display_name: str
    is_active: bool
    is_suspended: bool
    created_at: datetime
