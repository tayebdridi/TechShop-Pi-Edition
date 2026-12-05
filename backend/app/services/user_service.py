
from sqlalchemy.orm import Session

from backend.app.models import User, Country
from backend.app.schemas.user_schema import UserCreate


class UserAlreadyExistsError(Exception):
    pass


class CountryNotFoundError(Exception):
    pass


def create_user(db: Session, user_data: UserCreate):
    existing = db.query(User).filter(
        User.pi_uid == user_data.pi_uid
    ).first()

    if existing:
        raise UserAlreadyExistsError()

    if user_data.country_id is not None:
        country = db.query(Country).filter(
            Country.id == user_data.country_id
        ).first()

        if country is None or not country.is_active:
            raise CountryNotFoundError()

    user = User(
        pi_uid=user_data.pi_uid,
        username=user_data.username,
        country_id=user_data.country_id,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def get_user(db: Session, user_id: int):
    return db.query(User).filter(
        User.id == user_id
    ).first()


def get_user_by_pi_uid(db: Session, pi_uid: str):
    return db.query(User).filter(
        User.pi_uid == pi_uid
    ).first()


def get_users(db: Session, active_only: bool = False):
    query = db.query(User)

    if active_only:
        query = query.filter(User.is_active.is_(True))

    return query.order_by(User.id.asc()).all()
