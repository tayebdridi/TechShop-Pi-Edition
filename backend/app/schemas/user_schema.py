
from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    pi_uid: str = Field(min_length=3, max_length=100)
    username: str | None = Field(default=None, max_length=100)
    country_id: int | None = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    pi_uid: str
    username: str | None
    country_id: int | None
    is_active: bool


class AdminUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str | None
    country_id: int | None
    is_active: bool
    is_admin: bool

class AdminUserStatusUpdate(BaseModel):
    is_active: bool