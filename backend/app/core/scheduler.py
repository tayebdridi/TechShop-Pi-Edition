
import asyncio
import logging

from backend.app.database import SessionLocal
from backend.app.services.order_service import expire_pending_orders


logger = logging.getLogger(__name__)


async def expiration_loop():
    while True:
        try:
            with SessionLocal() as db:
                result = expire_pending_orders(db)

                if result["expired_count"] > 0:
                    logger.info(
                        "%s commande(s) expirée(s)",
                        result["expired_count"]
                    )

        except Exception:
            logger.exception("Erreur dans le traitement des expirations")

        await asyncio.sleep(60)
