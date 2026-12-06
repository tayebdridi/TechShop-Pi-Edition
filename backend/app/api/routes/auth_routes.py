
import httpx

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.user_model import User


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


class PiAuthRequest(BaseModel):
    accessToken: str = Field(min_length=20)


@router.post("/verify")
def verify_pi_user(
    auth_data: PiAuthRequest,
    db: Session = Depends(get_db),
):
    try:
        response = httpx.get(
            "https://api.minepi.com/v2/me",
            headers={
                "Authorization": f"Bearer {auth_data.accessToken}"
            },
            timeout=10.0,
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Pi authentication service unavailable.",
        )

    if response.status_code == 401:
        raise HTTPException(
            status_code=401,
            detail="Invalid Pi access token.",
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="Unable to verify Pi identity.",
        )

    pi_user = response.json()

    pi_uid = pi_user.get("uid")
    username = pi_user.get("username")

    if not pi_uid:
        raise HTTPException(
            status_code=502,
            detail="Pi identity response is incomplete.",
        )

    user = db.query(User).filter(
        User.pi_uid == pi_uid
    ).first()

    if user and not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="This TechShop account is inactive.",
        )

    if user is None:
        user = User(
            pi_uid=pi_uid,
            username=username,
        )
        db.add(user)

    else:
        user.username = username

    db.commit()
    db.refresh(user)

    return {
        "authenticated": True,
        "user_id": user.id,
        "pi_uid": user.pi_uid,
        "username": user.username,
    }
