
from fastapi import APIRouter, Depends

from backend.app.core.pi_auth import get_current_admin
from backend.app.models.user_model import User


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
