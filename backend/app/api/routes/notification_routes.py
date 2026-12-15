from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.core.pi_auth import get_current_pi_user
from backend.app.models.notification_model import Notification
from backend.app.schemas.notification_schema import (
    NotificationResponse,
    UnreadNotificationCountResponse,
)

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
)

@router.get(
    "/",
    response_model=list[NotificationResponse],
)
def get_my_notifications(
    current_user=Depends(get_current_pi_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
        .all()
    )

@router.get(
    "/unread-count",
    response_model=UnreadNotificationCountResponse,
)
def get_unread_notifications_count(
    current_user=Depends(get_current_pi_user),
    db: Session = Depends(get_db),
):
    unread_count = (
        db.query(Notification)
        .filter(
            Notification.user_id == current_user.id,
            Notification.is_read.is_(False),
        )
        .count()
    )

    return {"unread_count": unread_count}

@router.patch("/{notification_id}/read")
def mark_notification_as_read(
    notification_id: int,
    current_user=Depends(get_current_pi_user),
    db: Session = Depends(get_db),
):
    notification = (
        db.query(Notification)
        .filter(
            Notification.id == notification_id,
            Notification.user_id == current_user.id,
        )
        .first()
    )

    if notification is None:
        raise HTTPException(
            status_code=404,
            detail="Notification not found.",
        )

    notification.is_read = True
    db.commit()

    return {
        "message": "Notification marked as read.",
        "notification_id": notification.id,
        "is_read": notification.is_read,
    }