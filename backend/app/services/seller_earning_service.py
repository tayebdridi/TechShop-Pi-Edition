from sqlalchemy.orm import Session

from backend.app.models.order_model import Order
from backend.app.models.seller_earning_model import SellerEarning
from backend.app.models.payment_model import Payment
from backend.app.models.order_dispute_model import OrderDispute

from datetime import datetime, timedelta, timezone

def register_seller_earning(db: Session, order_id: int):
    order = db.query(Order).filter(Order.id == order_id).first()

    if not order:
        raise ValueError("Commande introuvable.")

    existing = (
        db.query(SellerEarning)
        .filter(SellerEarning.order_id == order_id)
        .first()
    )

    payment = (
        db.query(Payment)
        .filter(
            Payment.order_id == order_id,
            Payment.status == "completed",
        )
        .first()
    )

    if not payment:
        raise ValueError("Le paiement Pi n'est pas confirmé.")

    if existing:
        return existing

    earning = SellerEarning(
        order_id=order.id,
        seller_id=order.seller_id,
        amount_pi=order.seller_net_pi,
        status="pending_delivery",
    )

    db.add(earning)
    db.commit()
    db.refresh(earning)

    return earning

def confirm_delivery(db: Session, order_id: int, customer_id: int):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.customer_id == customer_id,
    ).first()

    if order.status != "shipped":
        raise ValueError("La commande n'a pas encore été expédiée.")
    
    if not order:
        raise ValueError("Commande introuvable.")

    earning = db.query(SellerEarning).filter(
        SellerEarning.order_id == order_id
    ).first()

    if not earning:
        raise ValueError("Gain vendeur introuvable.")

    if earning.delivery_confirmed_at:
        return earning

    if earning.status != "pending_delivery":
        raise ValueError("Cette commande ne peut pas être confirmée.")

    now = datetime.now(timezone.utc)

    earning.delivery_confirmed_at = now
    earning.available_at = now + timedelta(days=7)
    dispute = db.query(OrderDispute).filter(
    OrderDispute.order_id == order_id,
    OrderDispute.status == "open",
).first()

    if dispute:
        raise ValueError("Cette commande fait l'objet d'un litige.")
    earning.status = "pending_protection"
    order.status = "delivered"

    db.commit()
    db.refresh(earning)

    return earning


def mark_order_shipped(db: Session, order_id: int, seller_id: int):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.seller_id == seller_id,
    ).first()

    if not order:
        raise ValueError("Commande introuvable.")

    payment = db.query(Payment).filter(
        Payment.order_id == order_id,
        Payment.status == "completed",
    ).first()

    if not payment:
        raise ValueError("Le paiement Pi n'est pas confirmé.")

    if order.status == "shipped":
        return order

    if order.status not in ("paid", "processing"):
        raise ValueError("Cette commande ne peut pas être expédiée.")

    order.status = "shipped"

    db.commit()
    db.refresh(order)

    return order


def release_available_earnings(db: Session):
    now = datetime.now(timezone.utc)

    earnings = db.query(SellerEarning).filter(
        SellerEarning.status == "pending_protection",
        SellerEarning.available_at <= now,
    ).all()

    released_count = 0

    for earning in earnings:
        dispute = db.query(OrderDispute).filter(
            OrderDispute.order_id == earning.order_id,
            OrderDispute.status == "open",
        ).first()

        if dispute:
            continue

        earning.status = "available"
        released_count += 1

    if released_count:
        db.commit()

    return released_count
