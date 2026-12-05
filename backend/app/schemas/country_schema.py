
from pydantic import BaseModel, ConfigDict, Field

class CountryCreate(BaseModel):
    iso_code: str = Field(min_length=2, max_length=2)
    name: str = Field(min_length=2, max_length=100)
    phone_prefix: str | None = Field(default=None, max_length=10)


class CountryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    phone_prefix: str | None = Field(default=None, max_length=10)
    is_active: bool | None = None


class CountryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    iso_code: str
    name: str
    phone_prefix: str | None
    is_active: bool
