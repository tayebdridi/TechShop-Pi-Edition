
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.app.core.pi_auth import get_current_pi_user

from backend.app.database import get_db
from backend.app.models.user_model import User
from backend.app.models.seller_model import Seller

from backend.app.services.seller_earning_service import (
     mark_order_shipped,
    confirm_delivery,
)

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
    return get_seller_orders(db, seller.id)

@router.post("/seller/{order_id}/ship")
def ship_order(
    order_id: int,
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

    try:
        order = mark_order_shipped(
            db=db,
            order_id=order_id,
            seller_id=seller.id,
        )
        return {
            "message": "Commande expédiée.",
            "order_id": order.id,
            "status": order.status,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.post("/{order_id}/confirm-delivery")
def confirm_order_delivery(
    order_id: int,
    current_user: User = Depends(get_current_pi_user),
    db: Session = Depends(get_db),
):
    try:
        earning = confirm_delivery(
            db=db,
            order_id=order_id,
            customer_id=current_user.id,
        )

        return {
            "message": "Réception confirmée.",
            "order_id": order_id,
            "earning_status": earning.status,
            "available_at": earning.available_at,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
