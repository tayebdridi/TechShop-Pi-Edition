import pytest
from unittest.mock import Mock
from backend.app.database import get_db

from backend.app.services.product_service import (
    create_product,
    update_product,
    publish_product,
    unpublish_product,
    StoreNotFoundError,
    SellerInactiveError,
    StoreInactiveError,
)
from backend.app.schemas.product_schema import ProductUpdate

from types import SimpleNamespace

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.core.pi_auth import get_current_pi_user
from backend.app.database import get_db
from backend.app.api.routes import orders_routes


def test_other_seller_cannot_update_store():
    # Simuler l'utilisateur 1, propriétaire du vendeur 1
    app.dependency_overrides[get_current_pi_user] = (
        lambda: SimpleNamespace(id=1)
    )

    try:
        with TestClient(app) as client:
            response = client.patch(
                "/api/stores/2",
                json={
                    "name": "Unauthorized Store Edit",
                    "description": "Ownership security test",
                    "logo_url": None
                }
            )

        assert response.status_code == 403

    finally:
        app.dependency_overrides.pop(get_current_pi_user, None)


def test_other_seller_cannot_publish_store():
    app.dependency_overrides[get_current_pi_user] = (
        lambda: SimpleNamespace(id=1)
    )

    try:
        with TestClient(app) as client:
            response = client.post("/api/stores/2/publish")

        assert response.status_code == 403

    finally:
        app.dependency_overrides.pop(get_current_pi_user, None)


def test_other_seller_cannot_unpublish_store():
    app.dependency_overrides[get_current_pi_user] = (
        lambda: SimpleNamespace(id=1)
    )

    try:
        with TestClient(app) as client:
            response = client.post("/api/stores/2/unpublish")

        assert response.status_code == 403

    finally:
        app.dependency_overrides.pop(get_current_pi_user, None)

def test_other_seller_cannot_access_private_stores():
    app.dependency_overrides[get_current_pi_user] = (
        lambda: SimpleNamespace(id=1)
    )

    try:
        with TestClient(app) as client:
            response = client.get("/api/stores/seller/2")
        assert response.status_code == 403

    finally:
        app.dependency_overrides.pop(get_current_pi_user, None)

def test_seller_can_access_own_stores():
    app.dependency_overrides[get_current_pi_user] = (
        lambda: SimpleNamespace(id=2)
    )

    try:
        with TestClient(app) as client:
            response = client.get("/api/stores/seller/2")
        assert response.status_code == 200

    finally:
        app.dependency_overrides.pop(get_current_pi_user, None)

def test_other_seller_cannot_create_product():
    app.dependency_overrides[get_current_pi_user] = (
        lambda: SimpleNamespace(id=1)
    )

    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/products/stores/2/seller/2",
                json={
                    "sku": "SECURITY-TEST-001",
                    "name": "Security Test Product",
                    "description": "Test ownership protection",
                    "price_pi": "10",
                    "stock_quantity": 5,
                    "image_url": None
                }
            )

        assert response.status_code == 403

    finally:
        app.dependency_overrides.pop(get_current_pi_user, None)

def test_other_seller_cannot_access_private_products():
    app.dependency_overrides[get_current_pi_user] = (
        lambda: SimpleNamespace(id=1)
    )

    try:
        with TestClient(app) as client:
            response = client.get("/api/products/seller/2")

        assert response.status_code == 403

    finally:
        app.dependency_overrides.pop(get_current_pi_user, None)

def test_other_seller_cannot_update_product():
    app.dependency_overrides[get_current_pi_user] = (
        lambda: SimpleNamespace(id=1)
    )

    try:
        with TestClient(app) as client:
            response = client.patch(
                "/api/products/3",
                json={
                    "name": "Unauthorized Product Update"
                }
            )

        assert response.status_code == 403

    finally:
        app.dependency_overrides.pop(get_current_pi_user, None)

def test_other_seller_cannot_publish_product():
    app.dependency_overrides[get_current_pi_user] = (
        lambda: SimpleNamespace(id=1)
    )

    try:
        with TestClient(app) as client:
            response = client.post("/api/products/3/publish")

        assert response.status_code == 403

    finally:
        app.dependency_overrides.pop(get_current_pi_user, None)

def test_other_seller_cannot_unpublish_product():
    app.dependency_overrides[get_current_pi_user] = (
        lambda: SimpleNamespace(id=1)
    )

    try:
        with TestClient(app) as client:
            response = client.post("/api/products/3/unpublish")

        assert response.status_code == 403

    finally:
        app.dependency_overrides.pop(get_current_pi_user, None)

def test_cannot_update_product_when_seller_is_suspended():
    db = Mock()
    product = SimpleNamespace(
        id=3,
        store_id=2,
        stock_quantity=5,
        reserved_quantity=0
    )
    store = SimpleNamespace(id=2, seller_id=2)
    seller = SimpleNamespace(is_active=True, is_suspended=True)

    db.query.return_value.filter.return_value.first.side_effect = [
        store,
        seller
    ]

    with pytest.raises(SellerInactiveError):
        update_product(db, product, ProductUpdate(name="Updated"))

    db.commit.assert_not_called()


def test_cannot_update_product_when_store_is_suspended():
    db = Mock()
    product = SimpleNamespace(
        id=3,
        store_id=2,
        stock_quantity=5,
        reserved_quantity=0
    )
    store = SimpleNamespace(id=2, seller_id=2, is_suspended=True)
    seller = SimpleNamespace(is_active=True, is_suspended=False)

    db.query.return_value.filter.return_value.first.side_effect = [
        store,
        seller
    ]

    with pytest.raises(StoreInactiveError):
        update_product(db, product, ProductUpdate(name="Updated"))

    db.commit.assert_not_called()

def test_cannot_unpublish_product_when_seller_is_suspended():
    db = Mock()
    product = SimpleNamespace(
        id=3,
        store_id=2,
        is_published=True
    )
    store = SimpleNamespace(id=2, seller_id=2)
    seller = SimpleNamespace(is_active=True, is_suspended=True)

    db.query.return_value.filter.return_value.first.side_effect = [
        store,
        seller
    ]

    with pytest.raises(SellerInactiveError):
        unpublish_product(db, product)

    db.commit.assert_not_called()


def test_cannot_unpublish_product_when_store_is_suspended():
    db = Mock()
    product = SimpleNamespace(
        id=3,
        store_id=2,
        is_published=True
    )
    store = SimpleNamespace(
        id=2,
        seller_id=2,
        is_suspended=True
    )
    seller = SimpleNamespace(is_active=True, is_suspended=False)

    db.query.return_value.filter.return_value.first.side_effect = [
        store,
        seller
    ]

    with pytest.raises(StoreInactiveError):
        unpublish_product(db, product)

    db.commit.assert_not_called()

def test_cannot_create_product_when_seller_is_suspended():
    db = Mock()
    store = SimpleNamespace(
        id=2,
        seller_id=2,
        is_suspended=False
    )
    seller = SimpleNamespace(
        is_active=True,
        is_suspended=True
    )

    db.query.return_value.filter.return_value.first.side_effect = [
        store,
        seller
    ]

    product_data = SimpleNamespace(
        sku="TEST-001",
        name="Test Product",
        description="Test",
        price_pi=10,
        stock_quantity=5,
        image_url=None
    )

    with pytest.raises(SellerInactiveError):
        create_product(db, 2, 2, product_data)

    db.commit.assert_not_called()


def test_cannot_create_product_when_store_is_suspended():
    db = Mock()
    store = SimpleNamespace(
        id=2,
        seller_id=2,
        is_suspended=True
    )
    seller = SimpleNamespace(
        is_active=True,
        is_suspended=False
    )

    db.query.return_value.filter.return_value.first.side_effect = [
        store,
        seller
    ]

    product_data = SimpleNamespace(
        sku="TEST-002",
        name="Test Product",
        description="Test",
        price_pi=10,
        stock_quantity=5,
        image_url=None
    )

    with pytest.raises(StoreInactiveError):
        create_product(db, 2, 2, product_data)

    db.commit.assert_not_called()

def test_cannot_publish_product_when_seller_is_suspended():
    db = Mock()
    store = SimpleNamespace(
        id=2,
        seller_id=2,
        is_suspended=False
    )
    seller = SimpleNamespace(
        is_active=True,
        is_suspended=True
    )

    db.query.return_value.filter.return_value.first.side_effect = [
        store,
        seller
    ]

    product = SimpleNamespace(
        id=10,
        store_id=2,
        is_published=False
    )

    with pytest.raises(SellerInactiveError):
        publish_product(db, product)

    db.commit.assert_not_called()


def test_cannot_publish_product_when_store_is_suspended():
    db = Mock()
    store = SimpleNamespace(
        id=2,
        seller_id=2,
        is_suspended=True
    )
    seller = SimpleNamespace(
        is_active=True,
        is_suspended=False
    )

    db.query.return_value.filter.return_value.first.side_effect = [
        store,
        seller
    ]

    product = SimpleNamespace(
        id=11,
        store_id=2,
        is_published=False
    )

    with pytest.raises(StoreInactiveError):
        publish_product(db, product)

    db.commit.assert_not_called()

def test_cannot_create_product_when_store_does_not_exist():
    db = Mock()
    db.query.return_value.filter.return_value.first.return_value = None

    product_data = SimpleNamespace(
        sku="TEST-003",
        name="Test Product",
        description="Test",
        price_pi=10,
        stock_quantity=5,
        image_url=None
    )

    with pytest.raises(StoreNotFoundError):
        create_product(db, 2, 2, product_data)

    db.commit.assert_not_called()


def test_cannot_create_product_when_seller_does_not_exist():
    db = Mock()

    store = SimpleNamespace(
        id=2,
        seller_id=2,
        is_suspended=False
    )

    db.query.return_value.filter.return_value.first.side_effect = [
        store,
        None
    ]

    product_data = SimpleNamespace(
        sku="TEST-004",
        name="Test Product",
        description="Test",
        price_pi=10,
        stock_quantity=5,
        image_url=None
    )

    with pytest.raises(SellerInactiveError):
        create_product(db, 2, 2, product_data)

    db.commit.assert_not_called()

def test_cannot_publish_product_when_store_does_not_exist():
    db = Mock()
    db.query.return_value.filter.return_value.first.return_value = None

    product = SimpleNamespace(
        id=12,
        store_id=2,
        is_published=False
    )

    with pytest.raises(StoreNotFoundError):
        publish_product(db, product)

    db.commit.assert_not_called()


def test_cannot_publish_product_when_seller_does_not_exist():
    db = Mock()

    store = SimpleNamespace(
        id=2,
        seller_id=2,
        is_suspended=False
    )

    db.query.return_value.filter.return_value.first.side_effect = [
        store,
        None
    ]

    product = SimpleNamespace(
        id=13,
        store_id=2,
        is_published=False
    )

    with pytest.raises(SellerInactiveError):
        publish_product(db, product)

    db.commit.assert_not_called()

def test_cannot_update_product_when_store_does_not_exist():
    db = Mock()
    db.query.return_value.filter.return_value.first.return_value = None

    product = SimpleNamespace(
        id=14,
        store_id=2,
        stock_quantity=5,
        reserved_quantity=0
    )
    product_data = Mock()
    product_data.model_dump.return_value = {"name": "Updated Product"}

    with pytest.raises(StoreNotFoundError):
        update_product(db, product, product_data)

    db.commit.assert_not_called()


def test_cannot_update_product_when_seller_does_not_exist():
    db = Mock()

    store = SimpleNamespace(
        id=2,
        seller_id=2,
        is_suspended=False
    )
    db.query.return_value.filter.return_value.first.side_effect = [
        store,
        None
    ]

    product = SimpleNamespace(
        id=15,
        store_id=2,
        stock_quantity=5,
        reserved_quantity=0
    )
    product_data = Mock()
    product_data.model_dump.return_value = {"name": "Updated Product"}

    with pytest.raises(SellerInactiveError):
        update_product(db, product, product_data)

def test_cannot_unpublish_product_when_store_does_not_exist():
    db = Mock()
    db.query.return_value.filter.return_value.first.return_value = None

    product = SimpleNamespace(
        id=16,
        store_id=2,
        is_published=True
    )

    with pytest.raises(StoreNotFoundError):
        unpublish_product(db, product)

    db.commit.assert_not_called()


def test_cannot_unpublish_product_when_seller_does_not_exist():
    db = Mock()

    store = SimpleNamespace(
        id=2,
        seller_id=2,
        is_suspended=False
    )
    db.query.return_value.filter.return_value.first.side_effect = [
        store,
        None
    ]

    product = SimpleNamespace(
        id=17,
        store_id=2,
        is_published=True
    )

    with pytest.raises(SellerInactiveError):
        unpublish_product(db, product)

    db.commit.assert_not_called()

    


def test_suspended_seller_can_access_existing_orders(monkeypatch):
    db = Mock()
    seller = SimpleNamespace(
        id=2,
        is_active=True,
        is_suspended=True
    )
    db.query.return_value.filter.return_value.first.return_value = seller

    get_orders_mock = Mock(return_value=[])
    monkeypatch.setattr(
        orders_routes,
        "get_seller_orders",
        get_orders_mock
    )

    app.dependency_overrides[get_current_pi_user] = (
        lambda: SimpleNamespace(id=2)
    )
    app.dependency_overrides[get_db] = lambda: db

    try:
        with TestClient(app) as client:
            response = client.get("/api/orders/seller/my-orders")

        assert response.status_code == 200
        get_orders_mock.assert_called_once_with(db, 2)

    finally:
        app.dependency_overrides.pop(get_current_pi_user, None)
        app.dependency_overrides.pop(get_db, None)


def test_active_seller_can_access_own_orders(monkeypatch):
    db = Mock()
    seller = SimpleNamespace(
        id=2,
        is_active=True,
        is_suspended=False
    )
    db.query.return_value.filter.return_value.first.return_value = seller

    get_orders_mock = Mock(return_value=[])
    monkeypatch.setattr(
        orders_routes,
        "get_seller_orders",
        get_orders_mock
    )

    app.dependency_overrides[get_current_pi_user] = (
        lambda: SimpleNamespace(id=2)
    )
    app.dependency_overrides[get_db] = lambda: db

    try:
        with TestClient(app) as client:
            response = client.get("/api/orders/seller/my-orders")

        assert response.status_code == 200
        get_orders_mock.assert_called_once_with(db, 2)

    finally:
        app.dependency_overrides.pop(get_current_pi_user, None)
        app.dependency_overrides.pop(get_db, None)

def test_customer_can_access_only_own_orders(monkeypatch):
    db = Mock()

    get_orders_mock = Mock(return_value=[])

    monkeypatch.setattr(
        orders_routes,
        "get_customer_orders",
        get_orders_mock
    )

    app.dependency_overrides[get_current_pi_user] = (
        lambda: SimpleNamespace(id=5)
    )
    app.dependency_overrides[get_db] = lambda: db

    try:
        with TestClient(app) as client:
            response = client.get("/api/orders/my-orders")

        assert response.status_code == 200
        get_orders_mock.assert_called_once_with(db, 5)

    finally:
        app.dependency_overrides.pop(get_current_pi_user, None)
        app.dependency_overrides.pop(get_db, None)

def test_non_seller_cannot_access_seller_orders():
    db = Mock()
    db.query.return_value.filter.return_value.first.return_value = None

    app.dependency_overrides[get_current_pi_user] = (
        lambda: SimpleNamespace(id=99)
    )
    app.dependency_overrides[get_db] = lambda: db

    try:
        with TestClient(app) as client:
            response = client.get("/api/orders/seller/my-orders")

        assert response.status_code == 404
        assert response.json()["detail"] == "Seller account not found."

    finally:
        app.dependency_overrides.pop(get_current_pi_user, None)
        app.dependency_overrides.pop(get_db, None)

