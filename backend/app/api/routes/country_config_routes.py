
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.schemas.country_config_schema import (
    CountryConfigCreate,
    CountryConfigUpdate,
    CountryConfigResponse,
)
from backend.app.services import country_config_service


router = APIRouter(
    prefix="/country-configs",
    tags=["Country Configurations"],
)


@router.post(
    "/",
    response_model=CountryConfigResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_config(
    config_data: CountryConfigCreate,
    db: Session = Depends(get_db),
):
    config = country_config_service.create_country_config(
        db, config_data
    )

    if config is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Country not found or configuration already exists.",
        )

    return config


@router.get("/", response_model=list[CountryConfigResponse])
def list_configs(db: Session = Depends(get_db)):
    return country_config_service.get_all_country_configs(db)


@router.get("/{country_id}", response_model=CountryConfigResponse)
def read_config(
    country_id: int,
    db: Session = Depends(get_db),
):
    config = country_config_service.get_country_config(
        db, country_id
    )

    if config is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Country configuration not found.",
        )

    return config


@router.patch("/{country_id}", response_model=CountryConfigResponse)
def edit_config(
    country_id: int,
    config_data: CountryConfigUpdate,
    db: Session = Depends(get_db),
):
    config = country_config_service.get_country_config(
        db, country_id
    )

    if config is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Country configuration not found.",
        )

    return country_config_service.update_country_config(
        db, config, config_data
    )
