
from pydantic import BaseModel, ConfigDict, Field
from decimal import Decimal
from datetime import datetime


# ---------- Checkout ----------

class CheckoutRequest(BaseModel):
    recipient_name: str = Field(min_length=2, max_length=150)
    recipient_phone: str = Field(min_length=5, max_length=30)

    shipping_country_id: int = Field(gt=0)
    shipping_state: str | None = Field(default=None, max_length=100)
    shipping_city: str = Field(min_length=2, max_length=100)
    shipping_postal_code: str | None = Field(default=None, max_length=30)
    shipping_address_line1: str = Field(min_length=5, max_length=255)
    shipping_address_line2: str | None = Field(default=None, max_length=255)
    shipping_notes: str | None = Field(default=None, max_length=500)


# ---------- Legacy order input ----------

class OrderItemCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class OrderCreate(BaseModel):
    items: list[OrderItemCreate] = Field(min_length=1)


# ---------- Responses ----------

class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    store_id: int
    product_name: str
    store_name: str
    quantity: int
    unit_price_pi: Decimal
    subtotal_pi: Decimal

    model_config = ConfigDict(from_attributes=True)


class OrderResponse(BaseModel):
    id: int
    order_number: str
    customer_id: int
    seller_id: int

    total_pi: Decimal
    commission_rate: Decimal
    commission_pi: Decimal
    seller_net_pi: Decimal

    status: str

    recipient_name: str
    recipient_phone: str
    shipping_country: str
    shipping_state: str | None
    shipping_city: str
    shipping_postal_code: str | None
    shipping_address_line1: str
    shipping_address_line2: str | None
    shipping_notes: str | None

    created_at: datetime
    expires_at: datetime

    items: list[OrderItemResponse]

    model_config = ConfigDict(from_attributes=True)


class CheckoutResponse(BaseModel):
    orders: list[OrderResponse]
    total_orders: int
    total_amount_pi: Decimal
