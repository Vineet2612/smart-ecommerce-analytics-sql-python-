"""Small repeatable API/SQL measurements; use a local demo database."""

import json
import statistics
import time

from fastapi.testclient import TestClient
from sqlalchemy import text

from backend.app.main import create_app


def main():
    app = create_app()
    report = {}
    with TestClient(app) as client:
        for path in [
            "/api/v1/products?available=true&sort=price_asc",
            "/api/v1/products?q=Mouse",
            "/api/v1/categories",
        ]:
            times = []
            for _ in range(10):
                start = time.perf_counter()
                response = client.get(path)
                assert response.status_code == 200
                times.append((time.perf_counter() - start) * 1000)
            report[path] = {
                "median_ms": round(statistics.median(times), 2),
                "max_ms": round(max(times), 2),
            }
    with app.state.engine.connect() as db:
        if db.dialect.name == "mysql":
            report["explain"] = [
                dict(r)
                for r in db.execute(
                    text(
                        "EXPLAIN SELECT product_id, product_name FROM products WHERE is_active = true AND unit_price BETWEEN :low AND :high ORDER BY unit_price, product_id LIMIT 12"
                    ),
                    {"low": 100, "high": 3000},
                ).mappings()
            ]
    print(json.dumps(report, indent=2, default=str))
    app.state.engine.dispose()


if __name__ == "__main__":
    main()
