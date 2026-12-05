
from pydantic import BaseModel, ConfigDict


class CountryConfigCreate(BaseModel):
    country_id: int
    pi_buying_enabled: bool = False
    pi_selling_enabled: bool = False


class CountryConfigUpdate(BaseModel):
    pi_buying_enabled: bool | None = None
    pi_selling_enabled: bool | None = None


class CountryConfigResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    country_id: int
    pi_buying_enabled: bool
    pi_selling_enabled: bool
