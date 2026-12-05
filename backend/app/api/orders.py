
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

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
    expire_pending_orders,
    get_customer_orders,
    get_seller_orders,
    CheckoutError,
)

router = APIRouter(
    prefix="/orders",
    tags=["Orders"],
)

# Temporary development identity.
# Pi authentication will replace this later.
TEST_CUSTOMER_PI_UID = "TECHSHOP_TEST_USER_001"


@router.post(
    "/checkout",
    response_model=CheckoutResponse,
    status_code=status.HTTP_201_CREATED,
)
def checkout(
    checkout_data: CheckoutRequest,
    db: Session = Depends(get_db),
):
    customer = db.query(User).filter(
        User.pi_uid == TEST_CUSTOMER_PI_UID
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test customer not found.",
        )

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


@router.post("/expire-pending")
def expire_orders(
    db: Session = Depends(get_db),
):
    try:
        return expire_pending_orders(db)
    except CheckoutError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )

@router.get("/my-orders", response_model=list[OrderResponse])
def my_orders(
    db: Session = Depends(get_db),
):
    customer = db.query(User).filter(
        User.pi_uid == TEST_CUSTOMER_PI_UID
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test customer not found.",
        )

    return get_customer_orders(db, customer.id)

@router.get("/seller/{seller_id}", response_model=list[OrderResponse])
def seller_orders(
    seller_id: int,
    db: Session = Depends(get_db),
):
    seller = db.query(Seller).filter(
        Seller.id == seller_id
    ).first()

    if seller is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Seller not found.",
        )

    return get_seller_orders(db, seller.id)