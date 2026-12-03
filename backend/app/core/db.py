from sqlalchemy import create_engine, event


def connect(url):
    args = (
        {"check_same_thread": False, "timeout": 20} if url.startswith("sqlite") else {}
    )
    # After waiting for a customer lock, checkout must see the winner's key/cart.
    # MySQL's default repeatable-read snapshot may predate that winning commit.
    options = {"isolation_level": "READ COMMITTED"} if url.startswith("mysql") else {}
    engine = create_engine(url, pool_pre_ping=True, connect_args=args, **options)
    if url.startswith("sqlite"):

        @event.listens_for(engine, "connect")
        def setup(db, _):
            db.execute("PRAGMA foreign_keys=ON")

    return engine
