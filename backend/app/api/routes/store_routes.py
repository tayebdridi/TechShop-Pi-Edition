
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.app.core.pi_auth import get_current_pi_user
from backend.app.services.seller_service import get_seller_by_user
from backend.app.database import get_db
from backend.app.schemas.store_schema import (
    StoreCreate,
    StoreUpdate,
    StoreResponse,
)
from backend.app.services.store_service import (
    create_store,
    get_store,
    get_store_by_slug,
    get_stores,
    get_seller_stores,
    get_public_store,
    update_store,
    publish_store,
    unpublish_store,
    SellerNotFoundError,
    SellerInactiveError,
    StoreSlugAlreadyExistsError,
    StoreNotFoundError,
)

router = APIRouter(
    prefix="/stores",
    tags=["Stores"]
)


# Create a store
@router.post(
    "/seller/{seller_id}",
    response_model=StoreResponse,
    status_code=status.HTTP_201_CREATED
)

def create_store_endpoint(
    seller_id: int,
    store_data: StoreCreate,
    current_user=Depends(get_current_pi_user),
    db: Session = Depends(get_db)
):
    seller = get_seller_by_user(db, current_user.id)

    if not seller or seller.id != seller_id:
        raise HTTPException(
            status_code=403,
            detail="You can only create a store for your own seller profile."
        )

    try:
        return create_store(db, seller_id, store_data)

    except SellerNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Seller not found."
        )

    except SellerInactiveError:
        raise HTTPException(
            status_code=403,
            detail="Seller is inactive or suspended."
        )

    except StoreSlugAlreadyExistsError:
        raise HTTPException(
            status_code=409,
            detail="This store slug already exists."
        )

# List stores
@router.get("/", response_model=list[StoreResponse])
def list_stores(
    published_only: bool = True,
    db: Session = Depends(get_db)
):
    return get_stores(db, published_only)


# Get store by slug
@router.get("/slug/{slug}", response_model=StoreResponse)
def get_store_by_slug_endpoint(
    slug: str,
    db: Session = Depends(get_db)
):
    store = get_store_by_slug(db, slug)

    if not store:
        raise HTTPException(
            status_code=404,
            detail="Store not found."
        )

    return store


# Get seller stores
@router.get("/seller/{seller_id}", response_model=list[StoreResponse])
def list_seller_stores(
    seller_id: int,
    current_user=Depends(get_current_pi_user),
    db: Session = Depends(get_db)
):
    seller = get_seller_by_user(db, current_user.id)

    if not seller or seller.id != seller_id:
        raise HTTPException(
            status_code=403,
            detail="You can only access your own stores."
        )

    return get_seller_stores(db, seller_id)


# Publish store
@router.post("/{store_id}/publish", response_model=StoreResponse)

def publish_store_endpoint(
    store_id: int,
    current_user=Depends(get_current_pi_user),
    db: Session = Depends(get_db)
):
    store = get_store(db, store_id)

    if not store:
        raise HTTPException(
            status_code=404,
            detail="Store not found."
        )

    seller = get_seller_by_user(db, current_user.id)

    if not seller or store.seller_id != seller.id:
        raise HTTPException(
            status_code=403,
            detail="You can only publish your own store."
        )

    try:
        return publish_store(db, store)

    except SellerInactiveError:
        raise HTTPException(
            status_code=403,
            detail="Seller or store is suspended."
        )

# Unpublish store
@router.post("/{store_id}/unpublish", response_model=StoreResponse)

def unpublish_store_endpoint(
    store_id: int,
    current_user=Depends(get_current_pi_user),
    db: Session = Depends(get_db)
):
    store = get_store(db, store_id)

    if not store:
        raise HTTPException(
            status_code=404,
            detail="Store not found."
        )

    seller = get_seller_by_user(db, current_user.id)

    if not seller or store.seller_id != seller.id:
        raise HTTPException(
            status_code=403,
            detail="You can only unpublish your own store."
        )

    return unpublish_store(db, store)

# Update store
@router.patch("/{store_id}", response_model=StoreResponse)

def update_store_endpoint(
    store_id: int,
    store_data: StoreUpdate,
    current_user=Depends(get_current_pi_user),
    db: Session = Depends(get_db)
):
    store = get_store(db, store_id)

    if not store:
        raise HTTPException(
            status_code=404,
            detail="Store not found."
        )

    seller = get_seller_by_user(db, current_user.id)

    if not seller or store.seller_id != seller.id:
        raise HTTPException(
            status_code=403,
            detail="You can only update your own store."
        )

    return update_store(db, store, store_data)


# Get store by ID
@router.get("/{store_id}", response_model=StoreResponse)
def get_store_endpoint(
    store_id: int,
    db: Session = Depends(get_db)
):
    store =  get_public_store(db, store_id)

    if not store:
        raise HTTPException(status_code=404, detail="Store not found.")

    return store
