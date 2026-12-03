from alembic import command
from alembic.config import Config
from sqlalchemy import insert, select

from backend.app.core.db import connect
from backend.app.models.tables import categories


def test_fresh_migration_and_rerun(tmp_path, monkeypatch):
    url = f"sqlite:///{tmp_path / 'migrations.db'}"
    monkeypatch.setenv("DATABASE_URL", url)
    monkeypatch.setenv("JWT_SECRET", "test-only-migration-secret-at-least-32")
    command.upgrade(Config("alembic.ini"), "head")
    engine = connect(url)
    with engine.begin() as db:
        db.execute(
            insert(categories).values(category_id=1, category_name="Preserve me")
        )
    command.upgrade(Config("alembic.ini"), "head")
    with engine.connect() as db:
        assert db.scalar(select(categories.c.category_name)) == "Preserve me"
    engine.dispose()
