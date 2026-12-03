"""Load original demo rows once. Existing customer data is never overwritten."""

import argparse
import os
import re
from pathlib import Path

from sqlalchemy import insert, select

from backend.app.core.config import Settings
from backend.app.core.db import connect
from backend.app.core.security import hasher
from backend.app.models.tables import accounts, categories, customers, products


def seed(engine):
    with engine.begin() as db:
        if db.scalar(select(customers.c.customer_id).limit(1)):
            return
        if db.dialect.name == "mysql":
            sql = (
                Path(__file__).resolve().parents[1] / "sql/02_seed_data.sql"
            ).read_text(encoding="utf-8")
            for stmt in re.sub(r"--[^\n]*", "", sql).split(";"):
                if stmt.strip() and not stmt.strip().startswith("USE "):
                    db.exec_driver_sql(stmt)
        else:
            db.execute(
                insert(categories),
                [
                    {
                        "category_id": 1,
                        "category_name": "Computers",
                        "description": "Everyday work essentials",
                    },
                    {
                        "category_id": 2,
                        "category_name": "Home",
                        "description": "Small everyday comforts",
                    },
                ],
            )
            names = [
                ("Wireless Mouse", "Ergonomic wireless mouse", 1200),
                ("Mechanical Keyboard", "Backlit mechanical keyboard", 2500),
                ("HD Webcam", "1080p USB webcam", 3200),
                ("USB-C Hub", "Seven-port USB-C hub", 1800),
                ("24-inch Monitor", "Full-HD IPS monitor", 14500),
                ("Coffee Maker", "Programmable drip coffee maker", 3800),
            ]
            for n, (name, desc, price) in enumerate(names, 1):
                db.execute(
                    insert(products).values(
                        product_id=n,
                        product_code=f"P{n:03}",
                        category_id=2 if n == 6 else 1,
                        product_name=name,
                        description=desc,
                        unit_price=price,
                        unit_cost=price // 2,
                        stock_quantity=30,
                    )
                )
            db.execute(
                insert(customers).values(
                    customer_code="C101",
                    first_name="Aarav",
                    last_name="Sharma",
                    email="aarav@example.com",
                    city="Delhi",
                    state="Delhi",
                )
            )


def account(engine, email, password, role):
    # A deliberate local administrator operation; registration never claims old customers.
    if len(password) < 10:
        raise ValueError("Use a demo password of at least 10 characters.")
    with engine.begin() as db:
        uid = db.scalar(
            select(customers.c.customer_id).where(customers.c.email == email)
        )
        if not uid:
            raise ValueError(
                "Register the account first or choose an existing seeded email."
            )
        if db.scalar(
            select(accounts.c.customer_id).where(accounts.c.customer_id == uid)
        ):
            raise ValueError(
                "Account already exists; seed does not replace credentials."
            )
        db.execute(
            insert(accounts).values(
                customer_id=uid, password_hash=hasher.hash(password), role=role
            )
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--account", help="Existing customer email to enable for web login"
    )
    parser.add_argument("--role", choices=["customer", "admin"], default="customer")
    args = parser.parse_args()
    engine = connect(Settings.read().url)
    seed(engine)
    if args.account:
        account(engine, args.account, os.environ["DEMO_PASSWORD"], args.role)
    print("Demo data ready. Existing data was preserved.")


if __name__ == "__main__":
    main()
