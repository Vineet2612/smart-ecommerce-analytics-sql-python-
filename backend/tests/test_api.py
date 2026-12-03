from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

from sqlalchemy import func, select, update

from backend.app.core.security import now
from backend.app.models import tables as t
from backend.tests.conftest import signup

BASE = "/api/v1"


def test_auth_and_revocation(client, app):
    headers, uid = signup(client)
    raw = client.cookies.get("refresh")
    assert client.get(BASE + "/customers/me", headers=headers).status_code == 200
    with app.state.engine.connect() as db:
        hashed = db.scalar(select(t.accounts.c.password_hash))
        assert hashed.startswith("$argon2") and "StrongPass" not in hashed
    fresh = client.post(BASE + "/auth/refresh")
    assert fresh.status_code == 200
    assert client.cookies.get("refresh") != raw
    assert (
        client.post(
            BASE + "/auth/refresh", headers={"Cookie": f"refresh={raw}"}
        ).status_code
        == 401
    )
    assert client.post(BASE + "/auth/logout").status_code == 200
    assert client.get(BASE + "/customers/me", headers=headers).status_code == 401
    assert (
        client.post(
            BASE + "/auth/login",
            json={"email": "test@example.com", "password": "wrong"},
        ).status_code
        == 401
    )
    assert (
        client.post(
            BASE + "/auth/login",
            json={"email": "test@example.com", "password": "StrongPass123"},
        ).status_code
        == 200
    )


def test_password_and_role_validation(client):
    data = dict(
        email="bad@example.com",
        password="weak",
        first_name="A",
        last_name="B",
        city="C",
        state="D",
    )
    response = client.post(BASE + "/auth/register", json=data)
    assert response.status_code == 422
    assert "weak" not in response.text
    data.update(password="StrongPass123", role="admin")
    assert client.post(BASE + "/auth/register", json=data).status_code == 422
    assert client.get(BASE + "/cart").status_code == 401


def test_filters(client):
    data = client.get(BASE + "/products?sort=price_desc&size=1&available=true").json()
    assert data["total"] == 2 and data["items"][0]["product_name"] == "Keyboard"
    assert (
        client.get(BASE + "/products?q=Mouse&low=50&high=150&category=1").json()[
            "total"
        ]
        == 1
    )
    assert client.get(BASE + "/products?q=%27%20OR%201=1--").json()["total"] == 0
    assert client.get(BASE + "/products?size=100000").status_code == 422
    assert client.get(BASE + "/products?low=200&high=1").status_code == 422
    assert client.get(BASE + "/products/999").status_code == 404
    assert (
        client.get(BASE + "/products?page=2&size=2").json()["items"][0]["product_id"]
        == 3
    )


def test_checkout_and_ownership(client, app):
    headers, uid = signup(client)
    assert (
        client.post(
            BASE + "/cart/items", headers=headers, json={"product_id": 1, "quantity": 2}
        ).status_code
        == 201
    )
    response = client.post(
        BASE + "/orders", headers={**headers, "Idempotency-Key": "order-key-one"}
    )
    assert response.status_code == 201, response.text
    order = response.json()
    assert order["total"] == "200.00"
    assert (
        client.post(
            BASE + "/orders", headers={**headers, "Idempotency-Key": "order-key-one"}
        ).json()["order_id"]
        == order["order_id"]
    )
    assert client.get(BASE + "/cart", headers=headers).json()["items"] == []
    with app.state.engine.connect() as db:
        assert (
            db.scalar(
                select(t.products.c.stock_quantity).where(t.products.c.product_id == 1)
            )
            == 3
        )
        assert db.scalar(select(func.count()).select_from(t.payments)) == 1
    other, _ = signup(client, "other@example.com")
    assert (
        client.get(BASE + f"/orders/{order['order_id']}", headers=other).status_code
        == 404
    )
    assert client.get(BASE + "/admin/orders", headers=other).status_code == 403
    assert (
        client.get(BASE + "/customers/me/orders", headers=headers).json()["total"] == 1
    )


def test_rollback(client, app):
    headers, uid = signup(client)
    for pid in [1, 2]:
        assert (
            client.post(
                BASE + "/cart/items",
                headers=headers,
                json={"product_id": pid, "quantity": 1},
            ).status_code
            == 201
        )
    with app.state.engine.begin() as db:
        db.execute(
            update(t.products)
            .where(t.products.c.product_id == 2)
            .values(stock_quantity=0)
        )
    response = client.post(
        BASE + "/orders", headers={**headers, "Idempotency-Key": "rollback-key"}
    )
    assert response.status_code == 409
    with app.state.engine.connect() as db:
        assert db.scalar(select(func.count()).select_from(t.orders)) == 0
        assert db.scalar(select(func.count()).select_from(t.payments)) == 0
        assert (
            db.scalar(
                select(t.products.c.stock_quantity).where(t.products.c.product_id == 1)
            )
            == 5
        )
        assert db.scalar(select(func.count()).select_from(t.cart)) == 2


def test_cart_validation_and_isolation(client):
    headers, _ = signup(client)
    for qty in [0, -1, 100, 1.5]:
        assert (
            client.post(
                BASE + "/cart/items",
                headers=headers,
                json={"product_id": 1, "quantity": qty},
            ).status_code
            == 422
        )
    assert (
        client.post(
            BASE + "/cart/items",
            headers=headers,
            json={"product_id": 1, "quantity": 1, "unit_price": 0},
        ).status_code
        == 422
    )
    item = client.post(
        BASE + "/cart/items", headers=headers, json={"product_id": 1, "quantity": 1}
    ).json()["items"][0]
    other, _ = signup(client, "other@example.com")
    assert (
        client.patch(
            BASE + f"/cart/items/{item['id']}", headers=other, json={"quantity": 2}
        ).status_code
        == 404
    )
    assert (
        client.delete(BASE + f"/cart/items/{item['id']}", headers=other).status_code
        == 404
    )


def test_recommendations_and_events(client, app):
    headers, uid = signup(client)
    recs = client.get(BASE + "/customers/me/recommendations", headers=headers)
    assert recs.status_code == 200 and len(recs.json()) == 2
    assert all(r["reason"] for r in recs.json())
    event = client.post(
        BASE + "/events",
        headers=headers,
        json={"product_id": 1, "kind": "recommendation_impression"},
    )
    assert event.status_code == 201, event.text
    click = {
        "product_id": 1,
        "kind": "recommendation_click",
        "impression_id": event.json()["id"],
    }
    assert client.post(BASE + "/events", headers=headers, json=click).status_code == 201
    assert client.post(BASE + "/events", headers=headers, json=click).status_code == 409
    with app.state.engine.begin() as db:
        db.execute(
            update(t.accounts)
            .where(t.accounts.c.customer_id == uid)
            .values(role="admin")
        )
    assert client.get(BASE + "/admin/analytics", headers=headers).json()["ctr"] == 1


def test_admin_status_and_stock(client, app):
    headers, uid = signup(client)
    client.post(
        BASE + "/cart/items", headers=headers, json={"product_id": 1, "quantity": 1}
    )
    oid = client.post(
        BASE + "/orders", headers={**headers, "Idempotency-Key": "cancel-test"}
    ).json()["order_id"]
    with app.state.engine.begin() as db:
        db.execute(
            update(t.accounts)
            .where(t.accounts.c.customer_id == uid)
            .values(role="admin")
        )
    url = BASE + f"/admin/orders/{oid}"
    assert (
        client.patch(url, headers=headers, json={"status": "delivered"}).status_code
        == 409
    )
    assert (
        client.patch(url, headers=headers, json={"status": "cancelled"}).status_code
        == 200
    )
    assert (
        client.patch(url, headers=headers, json={"status": "cancelled"}).status_code
        == 409
    )
    with app.state.engine.connect() as db:
        assert (
            db.scalar(
                select(t.products.c.stock_quantity).where(t.products.c.product_id == 1)
            )
            == 5
        )


def test_expired_tokens(client, app):
    headers, uid = signup(client)
    with app.state.engine.begin() as db:
        db.execute(update(t.sessions).values(expires_at=now() - timedelta(days=1)))
    assert client.get(BASE + "/cart", headers=headers).status_code == 401
    assert client.post(BASE + "/auth/refresh").status_code == 401


def test_rate_limit_and_origin(client):
    for _ in range(10):
        response = client.post(
            BASE + "/auth/login",
            json={"email": "none@example.com", "password": "wrong"},
        )
        assert response.status_code == 401
    assert (
        client.post(
            BASE + "/auth/login",
            json={"email": "none@example.com", "password": "wrong"},
        ).status_code
        == 429
    )
    assert (
        client.post(
            BASE + "/auth/refresh", headers={"Origin": "https://evil.example"}
        ).status_code
        == 403
    )


def test_concurrent_retry(client, app):
    headers, uid = signup(client)
    client.post(
        BASE + "/cart/items", headers=headers, json={"product_id": 1, "quantity": 2}
    )

    def place(_):
        return client.post(
            BASE + "/orders",
            headers={**headers, "Idempotency-Key": "same-concurrent-key"},
        )

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(place, range(2)))
    assert [r.status_code for r in results] == [201, 201]
    assert results[0].json()["order_id"] == results[1].json()["order_id"]


def test_health_and_docs(client):
    assert client.get("/health").status_code == 200
    assert client.get("/ready").status_code == 200
    assert client.get("/openapi.json").status_code == 200
    response = client.get("/not-found")
    assert response.status_code == 404 and response.json()["error"]["request_id"]


def test_saved_recs_hide_identity_and_owned_products(client, app):
    headers, uid = signup(client)
    with app.state.engine.begin() as db:
        db.execute(
            t.recs.insert().values(
                customer_id=uid,
                product_id=2,
                recommendation_rank=1,
                score=0.5,
                reason="Customer C101 bought this",
            )
        )
        oid = db.execute(
            t.orders.insert().values(
                customer_id=uid, order_number="REC-TEST", status="delivered"
            )
        ).inserted_primary_key[0]
        db.execute(
            t.items.insert().values(
                order_id=oid, product_id=1, quantity=1, unit_price=100
            )
        )
    response = client.get(BASE + "/customers/me/recommendations", headers=headers)
    assert response.status_code == 200
    assert response.json()[0]["product_id"] == 2
    assert "C101" not in response.text
    assert all(row["product_id"] != 1 for row in response.json())


def test_admin_products(client, app):
    headers, uid = signup(client)
    data = dict(
        product_code="PNEW",
        product_name="New product",
        category_id=1,
        description="New",
        unit_price="50.00",
        unit_cost="20.00",
        stock_quantity=5,
        is_active=True,
    )
    assert (
        client.post(BASE + "/admin/products", headers=headers, json=data).status_code
        == 403
    )
    with app.state.engine.begin() as db:
        db.execute(
            update(t.accounts)
            .where(t.accounts.c.customer_id == uid)
            .values(role="admin")
        )
    response = client.post(BASE + "/admin/products", headers=headers, json=data)
    assert response.status_code == 201
    assert "unit_cost" not in response.json()
    pid = response.json()["product_id"]
    data["is_active"] = False
    assert (
        client.put(
            BASE + f"/admin/products/{pid}", headers=headers, json=data
        ).status_code
        == 200
    )
    assert client.get(BASE + f"/products/{pid}").status_code == 404
    data["unit_cost"] = "90.00"
    assert (
        client.put(
            BASE + f"/admin/products/{pid}", headers=headers, json=data
        ).status_code
        == 422
    )


def test_expired_jwt(client, app):
    import jwt

    headers, uid = signup(client)
    token = headers["Authorization"].split()[1]
    data = jwt.decode(
        token, app.state.settings.key, algorithms=["HS256"], audience="storefront"
    )
    data["exp"] = 1
    bad = jwt.encode(data, app.state.settings.key, algorithm="HS256")
    assert (
        client.get(
            BASE + "/cart", headers={"Authorization": "Bearer " + bad}
        ).status_code
        == 401
    )
