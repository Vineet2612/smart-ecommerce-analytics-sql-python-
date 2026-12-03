import pytest
from fastapi.testclient import TestClient
from sqlalchemy import insert

from backend.app.core.config import Settings
from backend.app.main import create_app
from backend.app.models import tables as t


@pytest.fixture
def app(tmp_path):
    app = create_app(
        Settings(
            f"sqlite:///{tmp_path / 'test.db'}",
            "test-only-key-with-at-least-32-characters",
            ["http://localhost:5173"],
        )
    )
    t.meta.create_all(app.state.engine)
    with app.state.engine.begin() as db:
        db.execute(
            insert(t.categories).values(category_id=1, category_name="Computers")
        )
        db.execute(
            insert(t.products),
            [
                dict(
                    product_id=n,
                    product_code=f"P{n}",
                    category_id=1,
                    product_name=name,
                    description="Demo product",
                    unit_price=price,
                    unit_cost=10,
                    stock_quantity=stock,
                )
                for n, name, price, stock in [
                    (1, "Mouse", 100, 5),
                    (2, "Keyboard", 200, 10),
                    (3, "Sold out", 300, 0),
                ]
            ],
        )
    yield app
    app.state.engine.dispose()


@pytest.fixture
def client(app):
    with TestClient(app) as client:
        yield client


def signup(client, email="test@example.com"):
    response = client.post(
        "/api/v1/auth/register",
        json=dict(
            email=email,
            password="StrongPass123",
            first_name="Test",
            last_name="User",
            city="Delhi",
            state="Delhi",
        ),
    )
    assert response.status_code == 201, response.text
    data = response.json()
    return {"Authorization": "Bearer " + data["access_token"]}, data["user"][
        "customer_id"
    ]
