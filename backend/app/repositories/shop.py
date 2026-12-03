"""All catalog queries use bound parameters, including search text."""

from sqlalchemy import case, desc, func, select

from backend.app.models.tables import cart, recs
from backend.app.models.tables import items as i
from backend.app.models.tables import orders as o
from backend.app.models.tables import products as p

paid = ("paid", "shipped", "delivered")


def popular():
    return (
        select(i.c.product_id, func.sum(i.c.quantity).label("sold"))
        .join(o)
        .where(o.c.status.in_(paid))
        .group_by(i.c.product_id)
        .subquery()
    )


def catalog(
    db,
    page=1,
    size=12,
    q="",
    category=None,
    low=None,
    high=None,
    available=None,
    sort="newest",
    admin=False,
):
    pop = popular()
    query = select(p).outerjoin(pop, p.c.product_id == pop.c.product_id)
    if not admin:
        query = query.where(p.c.is_active.is_(True))
    if q:
        query = query.where(p.c.product_name.contains(q, autoescape=True))
    if category:
        query = query.where(p.c.category_id == category)
    if low is not None:
        query = query.where(p.c.unit_price >= low)
    if high is not None:
        query = query.where(p.c.unit_price <= high)
    if available is not None:
        query = query.where(
            p.c.stock_quantity > 0 if available else p.c.stock_quantity == 0
        )
    sorts = {
        "price_asc": p.c.unit_price,
        "price_desc": p.c.unit_price.desc(),
        "newest": p.c.created_at.desc(),
        "popularity": func.coalesce(pop.c.sold, 0).desc(),
        "relevance": case((func.lower(p.c.product_name) == q.lower(), 0), else_=1),
    }
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    rows = (
        db.execute(
            query.order_by(sorts[sort], p.c.product_id)
            .limit(size)
            .offset((page - 1) * size)
        )
        .mappings()
        .all()
    )
    return {"items": rows, "total": total, "page": page, "size": size}


def basket(db, uid):
    rows = (
        db.execute(
            select(
                cart.c.id,
                cart.c.quantity,
                p.c.product_id,
                p.c.product_name,
                p.c.unit_price,
                p.c.stock_quantity,
            )
            .join(p)
            .where(cart.c.customer_id == uid)
            .order_by(cart.c.id)
        )
        .mappings()
        .all()
    )
    return {
        "items": rows,
        "total": sum((r["quantity"] * r["unit_price"] for r in rows), 0),
    }


def suggestions(db, uid):
    # Use the existing pipeline output; don't expose another customer's code.
    owned = (
        select(i.c.product_id)
        .join(o)
        .where(o.c.customer_id == uid, o.c.status.in_(paid))
    )
    query = (
        select(p)
        .join(recs)
        .where(
            recs.c.customer_id == uid,
            p.c.is_active.is_(True),
            p.c.stock_quantity > 0,
            p.c.product_id.not_in(owned),
        )
        .order_by(recs.c.recommendation_rank)
        .limit(8)
    )
    rows = [
        dict(r, reason="Customers with similar purchases also chose this product.")
        for r in db.execute(query).mappings()
    ]
    chosen = [r["product_id"] for r in rows]
    pop = popular()
    fallback = (
        select(p, func.coalesce(pop.c.sold, 0).label("sold"))
        .outerjoin(pop, p.c.product_id == pop.c.product_id)
        .where(
            p.c.is_active.is_(True),
            p.c.stock_quantity > 0,
            p.c.product_id.not_in(owned),
            p.c.product_id.not_in(chosen),
        )
        .order_by(desc("sold"), p.c.product_id)
        .limit(8 - len(rows))
    )
    for row in db.execute(fallback).mappings():
        rows.append(
            dict(
                row,
                reason=(
                    "Popular with our customers."
                    if row["sold"]
                    else "Discover a product from our catalog."
                ),
            )
        )
    return rows
