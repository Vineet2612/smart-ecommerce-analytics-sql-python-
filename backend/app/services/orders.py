"""One transaction owns stock, order lines, payment and cart changes."""

import uuid

from fastapi import HTTPException
from sqlalchemy import delete, func, insert, select, update

from backend.app.models.tables import (
    cart,
    customers,
    events,
    items,
    keys,
    orders,
    payments,
    products,
)


def lock(db, uid):
    # Serializes cart edits and checkout for one customer, including retries.
    db.execute(
        update(customers)
        .where(customers.c.customer_id == uid)
        .values(is_active=customers.c.is_active)
    )


def edit_cart(db, uid, quantity, product_id=None, item_id=None):
    lock(db, uid)
    old = (
        db.execute(
            select(cart).where(
                cart.c.customer_id == uid,
                cart.c.id == item_id if item_id else cart.c.product_id == product_id,
            )
        )
        .mappings()
        .first()
    )
    if item_id and not old:
        raise HTTPException(404, "Cart item not found.")
    pid = old["product_id"] if old else product_id
    p = (
        db.execute(
            select(products).where(products.c.product_id == pid).with_for_update()
        )
        .mappings()
        .first()
    )
    qty = quantity if item_id or not old else old["quantity"] + quantity
    if not p or not p["is_active"] or qty > p["stock_quantity"] or qty > 99:
        raise HTTPException(409, "That quantity is not available.")
    if old:
        db.execute(
            update(cart)
            .where(cart.c.id == old["id"])
            .values(quantity=qty, updated_at=func.now())
        )
    else:
        db.execute(insert(cart).values(customer_id=uid, product_id=pid, quantity=qty))
    if not item_id:
        db.execute(
            insert(events).values(customer_id=uid, product_id=pid, kind="add_to_cart")
        )


def detail(db, oid, uid=None):
    query = select(orders).where(orders.c.order_id == oid)
    if uid is not None:
        query = query.where(orders.c.customer_id == uid)
    row = db.execute(query).mappings().first()
    if not row:
        raise HTTPException(404, "Order not found.")
    lines = (
        db.execute(
            select(items, products.c.product_name)
            .join(products)
            .where(items.c.order_id == oid)
        )
        .mappings()
        .all()
    )
    total = sum(
        (r["unit_price"] * r["quantity"] - r["discount_amount"] for r in lines), 0
    )
    return dict(
        row, items=lines, total=total + row["shipping_amount"] - row["discount_amount"]
    )


def history(db, uid, page, size):
    query = select(orders.c.order_id)
    if uid is not None:
        query = query.where(orders.c.customer_id == uid)
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    ids = db.scalars(
        query.order_by(orders.c.order_id.desc()).offset((page - 1) * size).limit(size)
    ).all()
    # Fetch all page lines in a single query (no per-order database requests).
    heads = (
        db.execute(
            select(orders)
            .where(orders.c.order_id.in_(ids))
            .order_by(orders.c.order_id.desc())
        )
        .mappings()
        .all()
    )
    lines = (
        db.execute(
            select(items, products.c.product_name)
            .join(products)
            .where(items.c.order_id.in_(ids))
        )
        .mappings()
        .all()
    )
    grouped = {oid: [] for oid in ids}
    for line in lines:
        grouped[line["order_id"]].append(line)
    result = []
    for head in heads:
        rows = grouped[head["order_id"]]
        total_sum = sum(
            (r["quantity"] * r["unit_price"] - r["discount_amount"] for r in rows), 0
        )
        result.append(
            dict(
                head,
                items=rows,
                total=total_sum + head["shipping_amount"] - head["discount_amount"],
            )
        )
    return dict(items=result, total=total, page=page, size=size)


def place(db, uid, key):
    lock(db, uid)
    old = db.scalar(
        select(keys.c.order_id).where(keys.c.customer_id == uid, keys.c.key == key)
    )
    if old:
        return detail(db, old, uid)
    rows = (
        db.execute(
            select(cart).where(cart.c.customer_id == uid).order_by(cart.c.product_id)
        )
        .mappings()
        .all()
    )
    if not rows:
        raise HTTPException(409, "Your cart is empty.")
    oid = db.execute(
        insert(orders).values(
            order_number="WEB-" + uuid.uuid4().hex[:16],
            customer_id=uid,
            status="pending",
        )
    ).inserted_primary_key[0]
    total = 0
    for row in rows:
        p = (
            db.execute(
                select(products)
                .where(products.c.product_id == row["product_id"])
                .with_for_update()
            )
            .mappings()
            .one()
        )
        changed = db.execute(
            update(products)
            .where(
                products.c.product_id == p["product_id"],
                products.c.is_active.is_(True),
                products.c.stock_quantity >= row["quantity"],
            )
            .values(stock_quantity=products.c.stock_quantity - row["quantity"])
        )
        if changed.rowcount != 1:
            raise HTTPException(
                409, f"{p['product_name']} is no longer available in that quantity."
            )
        db.execute(
            insert(items).values(
                order_id=oid,
                product_id=p["product_id"],
                quantity=row["quantity"],
                unit_price=p["unit_price"],
            )
        )
        db.execute(
            insert(events).values(
                customer_id=uid, product_id=p["product_id"], kind="purchase"
            )
        )
        total += p["unit_price"] * row["quantity"]
    db.execute(
        insert(payments).values(
            order_id=oid,
            amount=total,
            payment_method="cash_on_delivery",
            payment_status="pending",
        )
    )
    db.execute(insert(keys).values(customer_id=uid, key=key, order_id=oid))
    db.execute(delete(cart).where(cart.c.customer_id == uid))
    return detail(db, oid, uid)


def status(db, oid, value):
    row = (
        db.execute(select(orders).where(orders.c.order_id == oid).with_for_update())
        .mappings()
        .first()
    )
    if not row:
        raise HTTPException(404, "Order not found.")
    transitions = {
        "pending": ["confirmed", "cancelled"],
        "confirmed": ["shipped", "cancelled"],
        "paid": ["shipped"],
        "shipped": ["delivered"],
    }
    if value not in transitions.get(row["status"], []):
        raise HTTPException(409, "That status change is not allowed.")
    if value == "cancelled":
        for item in db.execute(
            select(items).where(items.c.order_id == oid).order_by(items.c.product_id)
        ).mappings():
            db.execute(
                update(products)
                .where(products.c.product_id == item["product_id"])
                .values(stock_quantity=products.c.stock_quantity + item["quantity"])
            )
        db.execute(
            update(payments)
            .where(payments.c.order_id == oid)
            .values(payment_status="failed")
        )
    if value == "delivered":
        db.execute(
            update(payments)
            .where(payments.c.order_id == oid)
            .values(payment_status="completed")
        )
    db.execute(update(orders).where(orders.c.order_id == oid).values(status=value))
    return detail(db, oid)
