
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.schemas.country_schema import (
    CountryCreate,
    CountryUpdate,
    CountryResponse,
)
from backend.app.services import country_service


router = APIRouter(
    prefix="/countries",
    tags=["Countries"],
)


@router.post(
    "/",
    response_model=CountryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_country(
    country_data: CountryCreate,
    db: Session = Depends(get_db),
):
    existing = country_service.get_country_by_code(
        db, country_data.iso_code
    )

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Country already exists.",
        )

    return country_service.create_country(db, country_data)


@router.get("/", response_model=list[CountryResponse])
def list_countries(
    active_only: bool = False,
    db: Session = Depends(get_db),
):
    return country_service.get_countries(db, active_only)


@router.get("/{country_id}", response_model=CountryResponse)
def read_country(
    country_id: int,
    db: Session = Depends(get_db),
):
    country = country_service.get_country(db, country_id)

    if country is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Country not found.",
        )

    return country


@router.patch("/{country_id}", response_model=CountryResponse)
def edit_country(
    country_id: int,
    country_data: CountryUpdate,
    db: Session = Depends(get_db),
):
    country = country_service.get_country(db, country_id)

    if country is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Country not found.",
        )

    return country_service.update_country(
        db, country, country_data
    )
