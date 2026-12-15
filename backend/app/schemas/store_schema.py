
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class StoreCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    slug: str = Field(min_length=2, max_length=180)
    description: str | None = None
    logo_url: HttpUrl | None = None


class StoreUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )
    description: str | None = None
    logo_url: HttpUrl | None = None


class StoreResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    seller_id: int
    name: str
    slug: str
    description: str | None
    logo_url: str | None
    is_published: bool
    is_suspended: bool
    created_at: datetime

class AdminStoreStatusUpdate(BaseModel):
    is_suspended: bool