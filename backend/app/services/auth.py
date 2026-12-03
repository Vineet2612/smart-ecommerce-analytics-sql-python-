import secrets

from fastapi import HTTPException
from sqlalchemy import delete, insert, select

from backend.app.core.security import digest, dummy, hasher, issue, now
from backend.app.models.tables import accounts, customers, sessions


def register(db, data, settings, response):
    email = str(data.email).lower()
    if db.scalar(select(customers.c.customer_id).where(customers.c.email == email)):
        raise HTTPException(409, "This email cannot be registered. Try logging in.")
    result = db.execute(
        insert(customers).values(
            customer_code="W" + secrets.token_hex(4),
            first_name=data.first_name,
            last_name=data.last_name,
            email=email,
            city=data.city,
            state=data.state,
        )
    )
    uid = result.inserted_primary_key[0]
    db.execute(
        insert(accounts).values(
            customer_id=uid, password_hash=hasher.hash(data.password), role="customer"
        )
    )
    return issue(db, uid, settings, response)


def login(db, data, settings, response):
    row = (
        db.execute(
            select(
                customers.c.customer_id, customers.c.is_active, accounts.c.password_hash
            )
            .join(accounts)
            .where(customers.c.email == str(data.email).lower())
        )
        .mappings()
        .first()
    )
    valid = hasher.verify(data.password, row["password_hash"] if row else dummy)
    if not row or not valid or not row["is_active"]:
        raise HTTPException(401, "Email or password is incorrect.")
    return issue(db, row["customer_id"], settings, response)


def refresh(db, raw, settings, response):
    sid = raw.split(".")[0]
    row = (
        db.execute(select(sessions).where(sessions.c.id == sid).with_for_update())
        .mappings()
        .first()
    )
    if (
        not row
        or row["expires_at"] <= now()
        or not secrets.compare_digest(row["token_hash"], digest(raw))
    ):
        raise HTTPException(401, "Please log in again.")
    return issue(db, row["customer_id"], settings, response, sid)


def logout(db, raw):
    # A stale rotated token cannot revoke a different current session.
    db.execute(delete(sessions).where(sessions.c.token_hash == digest(raw)))
