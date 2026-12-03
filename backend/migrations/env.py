from alembic import context

from backend.app.core.config import Settings
from backend.app.core.db import connect
from backend.app.models.tables import meta

engine = connect(Settings.read().url)
with engine.connect() as conn:
    context.configure(connection=conn, target_metadata=meta, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()
