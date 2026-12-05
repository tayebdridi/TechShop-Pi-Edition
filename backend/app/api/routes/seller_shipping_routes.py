
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.schemas.seller_shipping_schema import (
    SellerShippingCreate,
    SellerShippingUpdate,
    SellerShippingResponse,
)
from backend.app.services import seller_shipping_service as service


router = APIRouter(
    prefix="/sellers/{seller_id}/shipping-countries",
    tags=["Seller Shipping"],
)


@router.post(
    "/",
    response_model=SellerShippingResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_shipping_country(
    seller_id: int,
    shipping_data: SellerShippingCreate,
    db: Session = Depends(get_db),
):
    try:
        return service.create_shipping_country(
            db, seller_id, shipping_data
        )
    except service.SellerNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Seller not found.",
        )
    except service.CountryNotFoundError:
        raise HTTPException(
            status_code=400,
            detail="Country not found or inactive.",
        )
    except service.ShippingCountryAlreadyExistsError:
        raise HTTPException(
            status_code=409,
            detail="Shipping country already exists.",
        )


@router.get("/", response_model=list[SellerShippingResponse])
def list_shipping_countries(
    seller_id: int,
    enabled_only: bool = False,
    db: Session = Depends(get_db),
):
    return service.get_seller_shipping_countries(
        db, seller_id, enabled_only
    )


@router.patch(
    "/{shipping_id}",
    response_model=SellerShippingResponse,
)
def edit_shipping_country(
    seller_id: int,
    shipping_id: int,
    shipping_data: SellerShippingUpdate,
    db: Session = Depends(get_db),
):
    shipping_country = service.get_shipping_country(
        db, seller_id, shipping_id
    )

    if shipping_country is None:
        raise HTTPException(
            status_code=404,
            detail="Shipping country not found.",
        )

    return service.update_shipping_country(
        db, shipping_country, shipping_data
    )
