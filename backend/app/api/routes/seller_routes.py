
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.app.core.pi_auth import get_current_pi_user
from backend.app.database import get_db
from backend.app.schemas.seller_schema import (
    SellerCreate,
    SellerUpdate,
    SellerResponse,
)
from backend.app.services.seller_service import (
    create_seller,
    get_seller,
    get_sellers,
    get_seller_by_user,
    update_seller,
    SellerAlreadyExistsError,
    UserNotFoundError,
    CountryNotFoundError,
)

router = APIRouter(
    prefix="/sellers",
    tags=["Sellers"]
)


@router.post(
    "/users/{user_id}",
    response_model=SellerResponse,
    status_code=status.HTTP_201_CREATED
)

@router.post(
    "/users/{user_id}",
    response_model=SellerResponse,
    status_code=status.HTTP_201_CREATED
)
def create_seller_endpoint(
    user_id: int,
    seller_data: SellerCreate,
    current_user=Depends(get_current_pi_user),
    db: Session = Depends(get_db)
):
    if user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You can only create your own seller profile."
        )

    try:
        return create_seller(db, current_user.id, seller_data)
    except SellerAlreadyExistsError:
        raise HTTPException(status_code=409, detail="This user already has a seller profile.")
    except UserNotFoundError:
        raise HTTPException(status_code=404, detail="User not found or inactive.")
    except CountryNotFoundError:
        raise HTTPException(status_code=404, detail="Country not found or inactive.")

@router.get("/", response_model=list[SellerResponse])
def list_sellers(
    active_only: bool = False,
    db: Session = Depends(get_db)
):
    return get_sellers(db, active_only)

@router.get("/by-user/{user_id}", response_model=SellerResponse)
def get_seller_by_user_endpoint(
    user_id: int,
    db: Session = Depends(get_db)
):
    seller = get_seller_by_user(db, user_id)

    if not seller:
        raise HTTPException(
            status_code=404,
            detail="Seller profile not found."
        )

    return seller


@router.get("/{seller_id}", response_model=SellerResponse)
def get_seller_endpoint(
    seller_id: int,
    db: Session = Depends(get_db)
):
    seller = get_seller(db, seller_id)

    if not seller:
        raise HTTPException(
            status_code=404,
            detail="Seller not found."
        )

    return seller


@router.patch("/{seller_id}", response_model=SellerResponse)
def update_seller_endpoint(
    seller_id: int,
    seller_data: SellerUpdate,
    current_user=Depends(get_current_pi_user),
    db: Session = Depends(get_db)
):
    seller = get_seller(db, seller_id)

    if not seller:
        raise HTTPException(status_code=404, detail="Seller not found.")

    if seller.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You can only update your own seller profile."
        )

    return update_seller(db, seller, seller_data)