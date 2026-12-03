"""Add the storefront beside the analytics tables."""

from alembic import op
from sqlalchemy import inspect

from backend.app.models.tables import meta

revision = "002"
down_revision = "001"
branch_labels = depends_on = None


def upgrade():
    db = op.get_bind()
    meta.create_all(
        db, tables=[t for t in meta.sorted_tables if t.name.startswith("web_")]
    )
    if db.dialect.name == "mysql":
        op.execute(
            "ALTER TABLE orders MODIFY status ENUM('pending','confirmed','paid','shipped','delivered','cancelled','refunded') NOT NULL DEFAULT 'pending'"
        )
    indexes = {i["name"] for i in inspect(db).get_indexes("products")}
    if "ix_web_products_price" not in indexes:
        op.create_index(
            "ix_web_products_price",
            "products",
            ["is_active", "unit_price", "product_id"],
        )


def downgrade():
    raise RuntimeError(
        "Back up and migrate web data explicitly before removing storefront tables."
    )
