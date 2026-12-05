
from pydantic import BaseModel, ConfigDict


class SellerShippingCreate(BaseModel):
    country_id: int
    is_enabled: bool = True


class SellerShippingUpdate(BaseModel):
    is_enabled: bool


class SellerShippingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    seller_id: int
    country_id: int
    is_enabled: bool
