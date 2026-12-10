
import httpx

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.user_model import User


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_pi_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Pi authentication required.",
        )

    try:
        response = httpx.get(
            "https://api.minepi.com/v2/me",
            headers={
                "Authorization": f"Bearer {credentials.credentials}"
            },
            timeout=10.0,
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Pi authentication service unavailable.",
        )

    if response.status_code == 401:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired Pi access token.",
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Unable to verify Pi identity.",
        )

    pi_data = response.json()
    pi_uid = pi_data.get("uid")
    print("PI AUTH UID:", pi_uid) # Debugging line
    if not pi_uid:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Pi identity response is incomplete.",
        )

    user = db.query(User).filter(
        User.pi_uid == pi_uid
    ).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="TechShop account not found. Please sign in again.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="TechShop account is inactive.",
        )

    return user

def get_current_admin(
    current_user: User = Depends(get_current_pi_user),
):
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required.",
        )

    return current_user
