
from fastapi import HTTPException

from backend.app.database import SessionLocal
from backend.app.services.order_service import get_payable_order

db = SessionLocal()

try:
    order = get_payable_order(
        db=db,
        order_id=7,
        customer_pi_uid="TEST-PI-USER"
    )

    print("ERREUR : commande acceptée")

except HTTPException as e:
    print("HTTP Status:", e.status_code)
    print("Message:", e.detail)

finally:
    db.close()
