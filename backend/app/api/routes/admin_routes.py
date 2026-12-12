
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.database import get_db

from backend.app.core.pi_auth import get_current_admin
from backend.app.models.user_model import User
from backend.app.models.store_moderation_model import StoreModerationCase
from backend.app.schemas.user_schema import AdminUserResponse
from backend.app.schemas.user_schema import AdminUserStatusUpdate
from backend.app.services.user_service import get_users

router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
)


@router.get("/access-check")
def admin_access_check(
    current_admin: User = Depends(get_current_admin),
):
    return {
        "message": "Accès administrateur autorisé.",
        "admin_id": current_admin.id,
        "username": current_admin.username,
    }

@router.get("/store-moderation")
def get_store_moderation_cases(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    return (
        db.query(StoreModerationCase)
        .order_by(StoreModerationCase.created_at.desc())
        .all()
    )

@router.get("/users", response_model=list[AdminUserResponse])
def admin_get_users(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    return get_users(db)

@router.patch("/users/{user_id}/status")
def admin_update_user_status(
    user_id: int,
    data: AdminUserStatusUpdate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="Utilisateur introuvable.",
        )

    if user.id == current_admin.id and not data.is_active:
        raise HTTPException(
            status_code=400,
            detail="Vous ne pouvez pas désactiver votre propre compte.",
        )

    user.is_active = data.is_active
    db.commit()
    db.refresh(user)

    return {
        "message": "Statut utilisateur mis à jour.",
        "user_id": user.id,
        "is_active": user.is_active,
    }