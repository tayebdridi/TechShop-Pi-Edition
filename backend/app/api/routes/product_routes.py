
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.schemas.product_schema import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
)
from backend.app.services.product_service import (
    create_product,
    get_product,
    get_public_products,
    get_public_product,
    get_seller_products,
    update_product,
    publish_product,
    unpublish_product,
    StoreNotFoundError,
    SellerInactiveError,
    StoreInactiveError,
    ProductSKUAlreadyExistsError,
    ReservedStockError,
)

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


# Create a product
@router.post(
    "/stores/{store_id}/seller/{seller_id}",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED
)
def create_product_endpoint(
    store_id: int,
    seller_id: int,
    product_data: ProductCreate,
    db: Session = Depends(get_db)
):
    try:
        return create_product(db, store_id, seller_id, product_data)

    except StoreNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Store not found for this seller."
        )

    except SellerInactiveError:
        raise HTTPException(
            status_code=403,
            detail="Seller is inactive or suspended."
        )

    except StoreInactiveError:
        raise HTTPException(
            status_code=403,
            detail="Store is suspended."
        )

    except ProductSKUAlreadyExistsError:
        raise HTTPException(
            status_code=409,
            detail="This SKU already exists in this store."
        )


# Public product catalogue
@router.get("/", response_model=list[ProductResponse])
def list_public_products(
    db: Session = Depends(get_db)
):
    return get_public_products(db)


# Seller products
@router.get("/seller/{seller_id}", response_model=list[ProductResponse])
def list_seller_products(
    seller_id: int,
    db: Session = Depends(get_db)
):
    return get_seller_products(db, seller_id)


# Public product details
@router.get("/public/{product_id}", response_model=ProductResponse)
def get_public_product_endpoint(
    product_id: int,
    db: Session = Depends(get_db)
):
    product = get_public_product(db, product_id)

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found."
        )

    return product


# Publish product
@router.post("/{product_id}/publish", response_model=ProductResponse)
def publish_product_endpoint(
    product_id: int,
    db: Session = Depends(get_db)
):
    product = get_product(db, product_id)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")

    try:
        return publish_product(db, product)

    except SellerInactiveError:
        raise HTTPException(status_code=403, detail="Seller is inactive or suspended.")

    except StoreInactiveError:
        raise HTTPException(status_code=403, detail="Store is suspended.")

    except StoreNotFoundError:
        raise HTTPException(status_code=404, detail="Store not found.")


# Unpublish product
@router.post("/{product_id}/unpublish", response_model=ProductResponse)
def unpublish_product_endpoint(
    product_id: int,
    db: Session = Depends(get_db)
):
    product = get_product(db, product_id)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")

    return unpublish_product(db, product)


# Update product
@router.patch("/{product_id}", response_model=ProductResponse)
def update_product_endpoint(
    product_id: int,
    product_data: ProductUpdate,
    db: Session = Depends(get_db)
):
    product = get_product(db, product_id)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")

    try:
        return update_product(db, product, product_data)

    except ReservedStockError:
        raise HTTPException(
            status_code=409,
            detail="Stock cannot be lower than reserved quantity."
        )
