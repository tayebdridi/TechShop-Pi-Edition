
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.app.core.pi_auth import get_current_pi_user

from backend.app.database import get_db
from backend.app.models.user_model import User
from backend.app.models.seller_model import Seller

from backend.app.schemas.order_schema import (
    CheckoutRequest,
    CheckoutResponse,
    OrderResponse,
)

from backend.app.services.order_service import (
    create_checkout,
    get_customer_orders,
    get_seller_orders,
    CheckoutError,
)

router = APIRouter(
    prefix="/orders",
    tags=["Orders"],
)


@router.post(
    "/checkout",
    response_model=CheckoutResponse,
    status_code=status.HTTP_201_CREATED,
)
def checkout(
    checkout_data: CheckoutRequest,
    customer: User = Depends(get_current_pi_user),
    db: Session = Depends(get_db),
):
    try:
        return create_checkout(
            db=db,
            customer_id=customer.id,
            checkout_data=checkout_data,
        )

    except CheckoutError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.get("/my-orders", response_model=list[OrderResponse])
def my_orders(
    customer: User = Depends(get_current_pi_user),
    db: Session = Depends(get_db),
):
    return get_customer_orders(db, customer.id)

@router.get("/seller/my-orders", response_model=list[OrderResponse])
def seller_orders(
    current_user: User = Depends(get_current_pi_user),
    db: Session = Depends(get_db),
):
    seller = db.query(Seller).filter(
        Seller.user_id == current_user.id
    ).first()

    if seller is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Seller account not found.",
        )

    if not seller.is_active or seller.is_suspended:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Seller account is inactive or suspended.",
        )

    return get_seller_orders(db, seller.id)
