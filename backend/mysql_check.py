"""Run a real MySQL checkout check against a disposable CI/demo database."""

import uuid
from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient

from backend.app.main import create_app


def main():
    app = create_app()
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": f"check-{uuid.uuid4().hex[:8]}@example.com",
                "password": "TestPassword123",
                "first_name": "Integration",
                "last_name": "Check",
                "city": "Delhi",
                "state": "Delhi",
            },
        )
        assert response.status_code == 201, response.text
        headers = {"Authorization": "Bearer " + response.json()["access_token"]}
        product = client.get("/api/v1/products?available=true").json()["items"][0]
        response = client.post(
            "/api/v1/cart/items",
            headers=headers,
            json={"product_id": product["product_id"], "quantity": 1},
        )
        assert response.status_code == 201, response.text
        key = {**headers, "Idempotency-Key": uuid.uuid4().hex}

        def submit(_):
            return client.post("/api/v1/orders", headers=key)

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(submit, range(2)))
        for result in results:
            assert result.status_code == 201, result.text
        assert results[0].json()["order_id"] == results[1].json()["order_id"]
        second = client.post("/api/v1/orders", headers=key)
        assert results[0].json()["order_id"] == second.json()["order_id"]
        assert (
            client.get(
                "/api/v1/customers/me/recommendations", headers=headers
            ).status_code
            == 200
        )
        print(
            "MySQL registration, concurrent checkout, retry and recommendations passed."
        )
    app.state.engine.dispose()


if __name__ == "__main__":
    main()
