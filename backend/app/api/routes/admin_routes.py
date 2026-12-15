
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.database import get_db
from datetime import datetime
from backend.app.core.pi_auth import get_current_admin

# models
from backend.app.models.user_model import User
from backend.app.models.store_moderation_model import StoreModerationCase
from backend.app.models.store_model import Store
from backend.app.models.seller_model import Seller
from backend.app.models.notification_model import Notification

# schemas
from backend.app.schemas.user_schema import AdminUserResponse
from backend.app.schemas.user_schema import AdminUserStatusUpdate
from backend.app.schemas.store_moderation_schema import StoreModerationDecision
from backend.app.schemas.store_schema import AdminStoreStatusUpdate

# services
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
        "message": "Access granted.",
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


@router.patch("/store-moderation/{case_id}/decision")
def admin_decide_store_moderation(
    case_id: int,
    data: StoreModerationDecision,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    case = (
        db.query(StoreModerationCase)
        .filter(StoreModerationCase.id == case_id)
        .first()
    )

    if case is None:
        raise HTTPException(
            status_code=404,
            detail="Moderation case not found.",
        )

    if case.status != "open":
        raise HTTPException(
            status_code=400,
            detail="This moderation case is already closed.",
        )

    case.decision = data.action

    if data.action == "suspend":
        store = db.query(Store).filter(
            Store.id == case.store_id
        ).first()

        if store is None:
            raise HTTPException(
                status_code=404,
                detail="Store not found.",
            )

        store.is_suspended = True
        case.suspension_triggered = True

    elif data.action == "warn":
        seller = db.query(Seller).filter(
            Seller.id == case.seller_id
        ).first()

        if seller is None:
            raise HTTPException(
                status_code=404,
                detail="Seller not found.",
            )

        notification = Notification(
            user_id=seller.user_id,
            title="Avertissement de modération",
            message=data.resolution,
            type="warning",
        )

        db.add(notification)

    now = datetime.utcnow()

    case.status = "resolved"
    case.resolution = data.resolution
    case.resolved_by_admin_id = current_admin.id
    case.reviewed_at = now
    case.resolved_at = now

    db.commit()
    db.refresh(case)

    return {
        "message": "Moderation decision recorded.",
        "case_id": case.id,
        "action": case.decision,
        "status": case.status,
        "suspension_triggered": case.suspension_triggered,
    }

@router.get("/users", response_model=list[AdminUserResponse])
def admin_get_users(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    return get_users(db)

@router.get("/stores")
def admin_get_stores(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    return (
        db.query(Store)
        .order_by(Store.id.desc())
        .all()
    )

@router.patch("/stores/{store_id}/status")
def admin_update_store_status(
    store_id: int,
    status_data: AdminStoreStatusUpdate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    store = db.query(Store).filter(Store.id == store_id).first()

    if not store:
        raise HTTPException(
            status_code=404,
            detail="Store not found."
        )

    store.is_suspended = status_data.is_suspended

    db.commit()
    db.refresh(store)

    return {
        "message": (
            "Store suspended successfully."
            if store.is_suspended
            else "Store reactivated successfully."
        ),
        "store_id": store.id,
        "is_suspended": store.is_suspended,
    }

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
            detail="User not found.",
        )

    if user.id == current_admin.id and not data.is_active:
        raise HTTPException(
            status_code=400,
            detail="You cannot deactivate your own account.",
        )

    user.is_active = data.is_active
    db.commit()
    db.refresh(user)

    return {
        "message": "User status updated.",
        "user_id": user.id,
        "is_active": user.is_active,
    }