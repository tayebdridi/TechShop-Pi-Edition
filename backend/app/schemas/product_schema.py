
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProductCreate(BaseModel):
    sku: str = Field(min_length=2, max_length=50)
    name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    price_pi: Decimal = Field(gt=0, max_digits=18, decimal_places=8)
    stock_quantity: int = Field(ge=0)
    image_url: str | None = Field(default=None, max_length=500)


class ProductUpdate(BaseModel):
    model_config = ConfigDict(validate_default=False)

    name: str = Field(default=None, min_length=2, max_length=150)
    description: str | None = None
    price_pi: Decimal = Field(default=None, gt=0, max_digits=18, decimal_places=8)
    stock_quantity: int = Field(default=None, ge=0)
    image_url: str | None = Field(default=None, max_length=500)
    
    @field_validator("name", "price_pi", "stock_quantity", mode="before")
    @classmethod
    def reject_null_values(cls, value):
        if value is None:
            raise ValueError("This field cannot be null.")
        return value

class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    store_id: int
    sku: str
    name: str
    description: str | None
    price_pi: Decimal
    stock_quantity: int
    reserved_quantity: int
    image_url: str | None
    is_published: bool
    is_suspended: bool
