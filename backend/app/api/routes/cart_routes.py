
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.schemas.cart_schema import (
    CartItemAdd,
    CartItemUpdate,
    CartResponse,
)
from backend.app.services.cart_service import (
    get_cart,
    add_item,
    update_item,
    remove_item,
    UserNotFoundError,
    CartNotFoundError,
    CartItemNotFoundError,
    ProductUnavailableError,
    InsufficientStockError,
)

router = APIRouter(
    prefix="/cart",
    tags=["Cart"]
)


# Get user cart
@router.get("/{user_id}", response_model=CartResponse)
def get_cart_endpoint(
    user_id: int,
    db: Session = Depends(get_db)
):
    try:
        return get_cart(db, user_id)

    except UserNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="User not found."
        )


# Add item to cart
@router.post(
    "/{user_id}/items",
    response_model=CartResponse,
    status_code=status.HTTP_200_OK
)
def add_cart_item_endpoint(
    user_id: int,
    item_data: CartItemAdd,
    db: Session = Depends(get_db)
):
    try:
        return add_item(
            db,
            user_id,
            item_data.product_id,
            item_data.quantity
        )

    except UserNotFoundError:
        raise HTTPException(status_code=404, detail="User not found.")

    except ProductUnavailableError:
        raise HTTPException(status_code=404, detail="Product unavailable.")

    except InsufficientStockError:
        raise HTTPException(status_code=409, detail="Insufficient stock.")


# Update cart item quantity
@router.patch("/{user_id}/items/{item_id}", response_model=CartResponse)
def update_cart_item_endpoint(
    user_id: int,
    item_id: int,
    item_data: CartItemUpdate,
    db: Session = Depends(get_db)
):
    try:
        return update_item(
            db,
            user_id,
            item_id,
            item_data.quantity
        )

    except CartNotFoundError:
        raise HTTPException(status_code=404, detail="Cart not found.")

    except CartItemNotFoundError:
        raise HTTPException(status_code=404, detail="Cart item not found.")

    except InsufficientStockError:
        raise HTTPException(status_code=409, detail="Insufficient stock.")


# Remove item from cart
@router.delete("/{user_id}/items/{item_id}", response_model=CartResponse)
def remove_cart_item_endpoint(
    user_id: int,
    item_id: int,
    db: Session = Depends(get_db)
):
    try:
        return remove_item(db, user_id, item_id)

    except CartNotFoundError:
        raise HTTPException(status_code=404, detail="Cart not found.")

    except CartItemNotFoundError:
        raise HTTPException(status_code=404, detail="Cart item not found.")
