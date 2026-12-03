"""Core tables retain the names used by the original SQL project."""

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Index,
    Integer,
    MetaData,
    Numeric,
    String,
    Table,
    UniqueConstraint,
    func,
)
from sqlalchemy import Column as C
from sqlalchemy import ForeignKey as FK
from sqlalchemy.dialects.mysql import BIGINT, INTEGER, SMALLINT

meta = MetaData()
id_type = Integer().with_variant(INTEGER(unsigned=True), "mysql")
big_type = Integer().with_variant(BIGINT(unsigned=True), "mysql")
small_type = Integer().with_variant(SMALLINT(unsigned=True), "mysql")


def stamp(name="created_at"):
    return C(name, DateTime, nullable=False, server_default=func.now())


customers = Table(
    "customers",
    meta,
    C("customer_id", id_type, primary_key=True),
    C("customer_code", String(10), unique=True, nullable=False),
    C("first_name", String(50), nullable=False),
    C("last_name", String(50), nullable=False),
    C("email", String(255), unique=True, nullable=False),
    C("phone", String(20), unique=True),
    C("city", String(80), nullable=False),
    C("state", String(80), nullable=False),
    stamp("joined_at"),
    C("is_active", Boolean, nullable=False, server_default="1"),
)
categories = Table(
    "categories",
    meta,
    C("category_id", small_type, primary_key=True),
    C("category_name", String(100), unique=True, nullable=False),
    C("description", String(500)),
)
products = Table(
    "products",
    meta,
    C("product_id", id_type, primary_key=True),
    C("product_code", String(20), unique=True, nullable=False),
    C("category_id", small_type, FK("categories.category_id"), nullable=False),
    C("product_name", String(150), nullable=False),
    C("description", String(500)),
    C("unit_price", Numeric(12, 2), nullable=False),
    C("unit_cost", Numeric(12, 2), nullable=False),
    C("stock_quantity", Integer, nullable=False, server_default="0"),
    C("is_active", Boolean, nullable=False, server_default="1"),
    stamp(),
    CheckConstraint("unit_price >= unit_cost AND unit_cost >= 0", name="ck_web_price"),
    CheckConstraint("stock_quantity >= 0", name="ck_web_stock"),
)
orders = Table(
    "orders",
    meta,
    C("order_id", big_type, primary_key=True),
    C("order_number", String(20), unique=True, nullable=False),
    C("customer_id", id_type, FK("customers.customer_id"), nullable=False),
    stamp("order_date"),
    C("status", String(20), nullable=False, server_default="pending"),
    C("shipping_amount", Numeric(10, 2), nullable=False, server_default="0"),
    C("discount_amount", Numeric(10, 2), nullable=False, server_default="0"),
)
items = Table(
    "order_items",
    meta,
    C("order_item_id", big_type, primary_key=True),
    C("order_id", big_type, FK("orders.order_id"), nullable=False),
    C("product_id", id_type, FK("products.product_id"), nullable=False),
    C("quantity", Integer, nullable=False),
    C("unit_price", Numeric(12, 2), nullable=False),
    C("discount_amount", Numeric(10, 2), nullable=False, server_default="0"),
    UniqueConstraint("order_id", "product_id"),
    CheckConstraint("quantity > 0"),
)
payments = Table(
    "payments",
    meta,
    C("payment_id", big_type, primary_key=True),
    C("order_id", big_type, FK("orders.order_id"), nullable=False),
    stamp("payment_date"),
    C("amount", Numeric(12, 2), nullable=False),
    C("payment_method", String(30), nullable=False),
    C("payment_status", String(20), nullable=False),
    C("transaction_reference", String(100), unique=True),
)
recs = Table(
    "recommendations",
    meta,
    C("customer_id", id_type, FK("customers.customer_id"), primary_key=True),
    C("product_id", id_type, FK("products.product_id"), primary_key=True),
    C("recommendation_rank", Integer, nullable=False),
    C("score", Numeric(12, 6), nullable=False),
    C("reason", String(500), nullable=False),
    stamp("generated_at"),
)
views = Table(
    "product_views",
    meta,
    C("view_id", big_type, primary_key=True),
    C("customer_id", id_type, FK("customers.customer_id")),
    C("product_id", id_type, FK("products.product_id"), nullable=False),
    stamp("viewed_at"),
    C("session_id", String(64), nullable=False),
)
accounts = Table(
    "web_accounts",
    meta,
    C("customer_id", id_type, FK("customers.customer_id"), primary_key=True),
    C("password_hash", String(255), nullable=False),
    C("role", String(20), nullable=False, server_default="customer"),
    stamp(),
    stamp("updated_at"),
    CheckConstraint("role IN ('customer', 'admin')"),
)
sessions = Table(
    "web_sessions",
    meta,
    C("id", String(36), primary_key=True),
    C("customer_id", id_type, FK("customers.customer_id"), nullable=False),
    C("token_hash", String(64), nullable=False),
    C("expires_at", DateTime, nullable=False),
    stamp(),
)
cart = Table(
    "web_cart",
    meta,
    C("id", id_type, primary_key=True),
    C("customer_id", id_type, FK("customers.customer_id"), nullable=False),
    C("product_id", id_type, FK("products.product_id"), nullable=False),
    C("quantity", Integer, nullable=False),
    stamp(),
    stamp("updated_at"),
    UniqueConstraint("customer_id", "product_id"),
    CheckConstraint("quantity BETWEEN 1 AND 99"),
)
keys = Table(
    "web_order_keys",
    meta,
    C("customer_id", id_type, FK("customers.customer_id"), primary_key=True),
    C("key", String(64), primary_key=True),
    C("order_id", big_type, FK("orders.order_id"), nullable=False),
    stamp(),
)
events = Table(
    "web_events",
    meta,
    C("id", big_type, primary_key=True),
    C("customer_id", id_type, FK("customers.customer_id"), nullable=False),
    C("product_id", id_type, FK("products.product_id"), nullable=False),
    C("kind", String(32), nullable=False),
    C("impression_id", big_type, FK("web_events.id")),
    stamp(),
    UniqueConstraint("impression_id", "kind"),
)
limits = Table(
    "web_limits",
    meta,
    C("key", String(64), primary_key=True),
    C("count", Integer, nullable=False),
    C("expires_at", DateTime, nullable=False),
)
Index("ix_web_events_kind_date", events.c.kind, events.c.created_at)
Index("ix_web_sessions_customer", sessions.c.customer_id)
Index("ix_web_cart_customer", cart.c.customer_id)
Index("ix_web_limits_expiry", limits.c.expires_at)
