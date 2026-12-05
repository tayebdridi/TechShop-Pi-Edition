
from sqlalchemy.orm import Session

from backend.app.models.seller_model import Seller
from backend.app.models.user_model import User
from backend.app.models.country_model import Country


class SellerAlreadyExistsError(Exception):
    pass


class UserNotFoundError(Exception):
    pass


class CountryNotFoundError(Exception):
    pass


def create_seller(db: Session, user_id: int, seller_data):
    # Vérifier l'utilisateur
    user = db.query(User).filter(User.id == user_id).first()

    if not user or not user.is_active:
        raise UserNotFoundError

    # Vérifier qu'il n'a pas déjà un profil vendeur
    existing_seller = db.query(Seller).filter(
        Seller.user_id == user_id
    ).first()

    if existing_seller:
        raise SellerAlreadyExistsError

    # Vérifier le pays
    country = db.query(Country).filter(
        Country.id == seller_data.country_id,
        Country.is_active == True
    ).first()

    if not country:
        raise CountryNotFoundError

    seller = Seller(
        user_id=user_id,
        country_id=seller_data.country_id,
        display_name=seller_data.display_name
    )

    db.add(seller)
    db.commit()
    db.refresh(seller)

    return seller


def get_seller(db: Session, seller_id: int):
    return db.query(Seller).filter(
        Seller.id == seller_id
    ).first()


def get_seller_by_user(db: Session, user_id: int):
    return db.query(Seller).filter(
        Seller.user_id == user_id
    ).first()


def get_sellers(db: Session, active_only: bool = False):
    query = db.query(Seller)

    if active_only:
        query = query.filter(
            Seller.is_active == True,
            Seller.is_suspended == False
        )

    return query.all()


def update_seller(db: Session, seller: Seller, seller_data):
    if seller_data.display_name is not None:
        seller.display_name = seller_data.display_name

    db.commit()
    db.refresh(seller)

    return seller
