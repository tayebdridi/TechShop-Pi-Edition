
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from backend.app.core import pi_auth


def test_inactive_user_is_rejected(monkeypatch):
    fake_response = SimpleNamespace(
        status_code=200,
        json=lambda: {"uid": "test-pi-uid"},
    )

    monkeypatch.setattr(
        pi_auth.httpx,
        "get",
        lambda *args, **kwargs: fake_response,
    )

    inactive_user = SimpleNamespace(
        pi_uid="test-pi-uid",
        is_active=False,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = inactive_user

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="fake-token",
    )

    with pytest.raises(HTTPException) as exc_info:
        pi_auth.get_current_pi_user(
            credentials=credentials,
            db=db,
        )

    assert exc_info.value.status_code == 403
    assert exc_info.value.detail == "TechShop account is inactive."


def test_non_admin_user_is_rejected():
    user = SimpleNamespace(
        id=1,
        username="TechShopAdmin",
        is_active=True,
        is_admin=False,
    )

    with pytest.raises(HTTPException) as exc_info:
        pi_auth.get_current_admin(current_user=user)

    assert exc_info.value.status_code == 403
    assert exc_info.value.detail == "Administrator access required."


def test_admin_user_is_allowed():
    admin = SimpleNamespace(
        id=2,
        username="TayebDridi",
        is_active=True,
        is_admin=True,
    )

    result = pi_auth.get_current_admin(current_user=admin)

    assert result is admin
    assert result.is_admin is True
