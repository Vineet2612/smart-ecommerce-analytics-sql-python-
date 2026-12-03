"""Adopt the original database without dropping any existing tables."""

import re
from pathlib import Path

from alembic import op
from sqlalchemy import inspect

from backend.app.models.tables import meta

revision = "001"
down_revision = None
branch_labels = depends_on = None
ROOT = Path(__file__).resolve().parents[3]


def statements(name):
    sql = (ROOT / "sql" / name).read_text(encoding="utf-8")
    sql = re.sub(r"--[^\n]*", "", sql)
    return [x.strip() for x in sql.split(";") if x.strip()]


def upgrade():
    db = op.get_bind()
    if db.dialect.name != "mysql":
        meta.create_all(
            db, tables=[t for t in meta.sorted_tables if not t.name.startswith("web_")]
        )
        return
    existing = set(inspect(db).get_table_names())
    for stmt in statements("01_schema.sql"):
        match = re.match(r"CREATE TABLE (\w+)", stmt)
        if match and match.group(1) not in existing:
            op.execute(stmt)
        elif stmt.startswith("CREATE INDEX"):
            table = re.search(r"ON (\w+)", stmt).group(1)
            if table not in existing:
                op.execute(stmt)
    for stmt in statements("03_views.sql"):
        if not stmt.startswith("USE "):
            op.execute(stmt)


def downgrade():
    raise RuntimeError(
        "The original SQL database is preserved. Restore a backup to undo the baseline."
    )
