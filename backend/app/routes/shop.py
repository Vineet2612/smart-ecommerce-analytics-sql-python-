from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request
from sqlalchemy import delete, func, insert, select, update

from backend.app.core.security import throttle
from backend.app.models import tables as t
from backend.app.repositories import shop
from backend.app.routes.deps import admin, current, db
from backend.app.schemas import data as s
from backend.app.services import orders

router = APIRouter(tags=["Shop"])


@router.get("/products", response_model=s.Page)
def products(
    page: int = Query(1, ge=1),
    size: int = Query(12, ge=1, le=48),
    q: str = Query("", max_length=100),
    category: int | None = Query(None, gt=0),
    low: Decimal | None = Query(None, ge=0),
    high: Decimal | None = Query(None, ge=0),
    available: bool | None = None,
    sort: Literal[
        "newest", "price_asc", "price_desc", "popularity", "relevance"
    ] = "newest",
    conn=Depends(db, scope="function"),
):
    if low is not None and high is not None and low > high:
        raise HTTPException(422, "Minimum price must not exceed maximum price.")
    return shop.catalog(conn, page, size, q, category, low, high, available, sort)


@router.get("/products/{id}", response_model=s.ProductOut)
def product(id: int, conn=Depends(db, scope="function")):
    row = (
        conn.execute(
            select(t.products).where(
                t.products.c.product_id == id, t.products.c.is_active.is_(True)
            )
        )
        .mappings()
        .first()
    )
    if not row:
        raise HTTPException(404, "Product not found.")
    return row


@router.get("/categories", response_model=list[s.Category])
def categories(conn=Depends(db, scope="function")):
    return (
        conn.execute(select(t.categories).order_by(t.categories.c.category_name))
        .mappings()
        .all()
    )


@router.get("/customers/me", response_model=s.User)
def me(user=Depends(current)):
    return user


@router.get("/customers/me/orders", response_model=s.OrdersOut)
def history(
    page: int = Query(1, ge=1),
    size: int = Query(12, ge=1, le=48),
    conn=Depends(db, scope="function"),
    user=Depends(current),
):
    return orders.history(conn, user["customer_id"], page, size)


@router.get("/customers/me/recommendations", response_model=list[s.RecOut])
def recommendations(conn=Depends(db, scope="function"), user=Depends(current)):
    return shop.suggestions(conn, user["customer_id"])


@router.get("/cart", response_model=s.CartOut)
def cart(conn=Depends(db, scope="function"), user=Depends(current)):
    return shop.basket(conn, user["customer_id"])


@router.post("/cart/items", response_model=s.CartOut, status_code=201)
def add(data: s.Add, conn=Depends(db, scope="function"), user=Depends(current)):
    orders.edit_cart(
        conn, user["customer_id"], data.quantity, product_id=data.product_id
    )
    return shop.basket(conn, user["customer_id"])


@router.patch("/cart/items/{id}", response_model=s.CartOut)
def edit(
    id: int, data: s.Qty, conn=Depends(db, scope="function"), user=Depends(current)
):
    orders.edit_cart(conn, user["customer_id"], data.quantity, item_id=id)
    return shop.basket(conn, user["customer_id"])


@router.delete("/cart/items/{id}", response_model=s.Message)
def remove(id: int, conn=Depends(db, scope="function"), user=Depends(current)):
    orders.lock(conn, user["customer_id"])
    row = conn.execute(
        delete(t.cart).where(
            t.cart.c.id == id, t.cart.c.customer_id == user["customer_id"]
        )
    )
    if not row.rowcount:
        raise HTTPException(404, "Cart item not found.")
    return {"message": "Item removed."}


@router.post("/orders", response_model=s.OrderOut, status_code=201)
def place(
    idempotency_key: str = Header(min_length=8, max_length=64),
    conn=Depends(db, scope="function"),
    user=Depends(current),
):
    return orders.place(conn, user["customer_id"], idempotency_key)


@router.get("/orders/{id}", response_model=s.OrderOut)
def order(id: int, conn=Depends(db, scope="function"), user=Depends(current)):
    return orders.detail(conn, id, user["customer_id"])


@router.post("/events", response_model=s.EventOut, status_code=201)
def event(
    data: s.Event,
    request: Request,
    conn=Depends(db, scope="function"),
    user=Depends(current),
):
    uid = user["customer_id"]
    throttle(request.app.state.engine, f"events:{uid}", 120)
    if not conn.scalar(
        select(t.products.c.product_id).where(
            t.products.c.product_id == data.product_id
        )
    ):
        raise HTTPException(404, "Product not found.")
    if data.kind == "recommendation_click":
        impression = conn.scalar(
            select(t.events.c.id).where(
                t.events.c.id == data.impression_id,
                t.events.c.customer_id == uid,
                t.events.c.product_id == data.product_id,
                t.events.c.kind == "recommendation_impression",
            )
        )
        if not impression:
            raise HTTPException(
                422, "A matching recommendation impression is required."
            )
    elif data.impression_id is not None:
        raise HTTPException(422, "Only clicks reference an impression.")
    if data.kind == "view":
        conn.execute(
            insert(t.views).values(
                customer_id=uid, product_id=data.product_id, session_id="web"
            )
        )
    eid = conn.execute(
        insert(t.events).values(customer_id=uid, **data.model_dump())
    ).inserted_primary_key[0]
    return {"id": eid}


@router.get("/admin/products", response_model=s.Page, dependencies=[Depends(admin)])
def inventory(
    page: int = Query(1, ge=1),
    size: int = Query(12, ge=1, le=48),
    conn=Depends(db, scope="function"),
):
    return shop.catalog(conn, page, size, admin=True)


@router.post(
    "/admin/products",
    response_model=s.ProductOut,
    status_code=201,
    dependencies=[Depends(admin)],
)
def create(data: s.Product, conn=Depends(db, scope="function")):
    check_product(conn, data)
    pid = conn.execute(
        insert(t.products).values(**data.model_dump())
    ).inserted_primary_key[0]
    return (
        conn.execute(select(t.products).where(t.products.c.product_id == pid))
        .mappings()
        .one()
    )


@router.put(
    "/admin/products/{id}", response_model=s.ProductOut, dependencies=[Depends(admin)]
)
def save(id: int, data: s.Product, conn=Depends(db, scope="function")):
    check_product(conn, data)
    if not conn.scalar(
        select(t.products.c.product_id).where(t.products.c.product_id == id)
    ):
        raise HTTPException(404, "Product not found.")
    conn.execute(
        update(t.products)
        .where(t.products.c.product_id == id)
        .values(**data.model_dump())
    )
    return (
        conn.execute(select(t.products).where(t.products.c.product_id == id))
        .mappings()
        .one()
    )


def check_product(conn, data):
    if data.unit_cost > data.unit_price:
        raise HTTPException(422, "Price must cover product cost.")
    if not conn.scalar(
        select(t.categories.c.category_id).where(
            t.categories.c.category_id == data.category_id
        )
    ):
        raise HTTPException(422, "Choose an existing category.")


@router.get("/admin/orders", response_model=s.OrdersOut, dependencies=[Depends(admin)])
def all_orders(
    page: int = Query(1, ge=1),
    size: int = Query(12, ge=1, le=48),
    conn=Depends(db, scope="function"),
):
    return orders.history(conn, None, page, size)


@router.patch(
    "/admin/orders/{id}", response_model=s.OrderOut, dependencies=[Depends(admin)]
)
def status(id: int, data: s.Status, conn=Depends(db, scope="function")):
    return orders.status(conn, id, data.status)


@router.get("/admin/analytics", dependencies=[Depends(admin)])
def analytics(conn=Depends(db, scope="function")):
    counts = dict(
        conn.execute(
            select(t.events.c.kind, func.count()).group_by(t.events.c.kind)
        ).all()
    )
    impressions = counts.get("recommendation_impression", 0)
    return {
        "events": counts,
        "ctr": (
            counts.get("recommendation_click", 0) / impressions if impressions else 0
        ),
        "note": "CTR is unique recorded clicks / recorded impressions; purchases count order lines, not units or paid revenue.",
    }
