
from urllib.parse import quote

import httpx

from backend.app.core.pi_config import PI_API_BASE_URL, PI_API_KEY


class PiAPIError(Exception):
    """Erreur lors d'une communication avec l'API Pi."""


def _pi_request(method: str, endpoint: str, payload: dict | None = None):
    url = f"{PI_API_BASE_URL}/{endpoint.lstrip('/')}"

    headers = {
        "Authorization": f"Key {PI_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        response = httpx.request(
            method=method,
            url=url,
            headers=headers,
            json=payload,
            timeout=15.0,
        )
        response.raise_for_status()

    except httpx.HTTPStatusError as exc:
        raise PiAPIError(
            f"Pi API returned HTTP {exc.response.status_code}"
        ) from exc

    except httpx.RequestError as exc:
        raise PiAPIError("Unable to communicate with Pi API") from exc

    try:
        return response.json()
    except ValueError:
        return {}


def approve_payment(payment_id: str):
    encoded_id = quote(payment_id, safe="")

    return _pi_request(
        "POST",
        f"/payments/{encoded_id}/approve",
    )


def complete_payment(payment_id: str, txid: str):
    encoded_id = quote(payment_id, safe="")

    return _pi_request(
        "POST",
        f"/payments/{encoded_id}/complete",
        payload={"txid": txid},
    )
