
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.schemas.order_schema import OrderCreate, OrderResponse
from backend.app.services.order_service import (
    create_order,
    get_order,
    get_customer_orders,
    cancel_order,
    expire_pending_orders
)

router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)

# Endpoint pour créer une nouvelle commande
@router.post("/", response_model=OrderResponse, status_code=201)
def create_new_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db)
):
    # Temporary identity for development.
    # Pi authentication will replace this later.
    customer_pi_uid = "TEST-PI-USER"

    return create_order(
        db=db,
        customer_pi_uid=customer_pi_uid,
        order_data=order_data
    )

# Endpoint pour lister toutes les commandes d'un client
@router.get("/", response_model=list[OrderResponse])
def list_customer_orders(
    db: Session = Depends(get_db)
):
    customer_pi_uid = "TEST-PI-USER"

    return get_customer_orders(
        db=db,
        customer_pi_uid=customer_pi_uid
    )

# Endpoint pour récupérer une commande spécifique par son ID
@router.get("/{order_id}", response_model=OrderResponse)
def read_order(
    order_id: int,
    db: Session = Depends(get_db)
):
    customer_pi_uid = "TEST-PI-USER"

    return get_order(
        db=db,
        order_id=order_id,
        customer_pi_uid=customer_pi_uid
    )

# Endpoint pour annuler une commande spécifique par son ID
@router.patch("/{order_id}/cancel", response_model=OrderResponse)
def cancel_customer_order(
    order_id: int,
    db: Session = Depends(get_db)
):
    customer_pi_uid = "TEST-PI-USER"

    return cancel_order(
        db=db,
        order_id=order_id,
        customer_pi_uid=customer_pi_uid
    )

# Endpoint pour expirer les commandes en attente de paiement
@router.post("/expire-pending")
def expire_orders(
    db: Session = Depends(get_db)
):
    return expire_pending_orders(db)
