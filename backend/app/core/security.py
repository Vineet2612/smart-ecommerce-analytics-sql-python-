import hashlib
import secrets
import uuid
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import HTTPException
from pwdlib import PasswordHash
from sqlalchemy import delete, insert, select, update

from backend.app.models.tables import accounts, customers, limits, sessions

hasher = PasswordHash.recommended()
dummy = hasher.hash("A dummy password for timing 123")


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def throttle(engine, key, cap=10):
    key = digest(key)
    blocked = False
    with engine.begin() as db:
        db.execute(delete(limits).where(limits.c.expires_at < now()))
        # Insert-or-ignore is atomic across API workers.
        if db.dialect.name == "mysql":
            from sqlalchemy.dialects.mysql import insert as put

            stmt = (
                put(limits)
                .values(key=key, count=0, expires_at=now() + timedelta(minutes=1))
                .prefix_with("IGNORE")
            )
        else:
            from sqlalchemy.dialects.sqlite import insert as put

            stmt = (
                put(limits)
                .values(key=key, count=0, expires_at=now() + timedelta(minutes=1))
                .on_conflict_do_nothing()
            )
        db.execute(stmt)
        row = (
            db.execute(select(limits).where(limits.c.key == key).with_for_update())
            .mappings()
            .one()
        )
        blocked = row["count"] >= cap
        if not blocked:
            db.execute(
                update(limits)
                .where(limits.c.key == key)
                .values(count=limits.c.count + 1)
            )
    if blocked:
        raise HTTPException(
            429,
            "Too many requests. Try again in a minute.",
            headers={"Retry-After": "60"},
        )


def user(db, uid):
    row = (
        db.execute(
            select(customers, accounts.c.role)
            .join(accounts)
            .where(customers.c.customer_id == uid, customers.c.is_active.is_(True))
        )
        .mappings()
        .first()
    )
    if not row:
        raise HTTPException(401, "Please log in again.")
    return dict(row)


def issue(db, uid, settings, response, sid=None):
    sid = sid or str(uuid.uuid4())
    raw = sid + "." + secrets.token_urlsafe(48)
    expiry = now() + timedelta(days=7)
    values = dict(customer_id=uid, token_hash=digest(raw), expires_at=expiry)
    exists = db.scalar(select(sessions.c.id).where(sessions.c.id == sid))
    if exists:
        db.execute(update(sessions).where(sessions.c.id == sid).values(**values))
    else:
        db.execute(insert(sessions).values(id=sid, **values))
    token = jwt.encode(
        {
            "sub": str(uid),
            "sid": sid,
            "type": "access",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=15),
            "iss": "smart-ecommerce",
            "aud": "storefront",
        },
        settings.key,
        algorithm="HS256",
    )
    response.set_cookie(
        "refresh",
        raw,
        httponly=True,
        secure=settings.secure,
        samesite="strict",
        max_age=604800,
        path="/api/v1/auth",
    )
    return {"access_token": token, "user": user(db, uid)}


def read(db, token, settings):
    try:
        data = jwt.decode(
            token,
            settings.key,
            algorithms=["HS256"],
            issuer="smart-ecommerce",
            audience="storefront",
            options={"require": ["exp", "sub", "sid", "type"]},
        )
        if data["type"] != "access":
            raise ValueError()
        uid = int(data["sub"])
        session = db.scalar(
            select(sessions.c.id).where(
                sessions.c.id == data["sid"],
                sessions.c.customer_id == uid,
                sessions.c.expires_at > now(),
            )
        )
        if not session:
            raise ValueError()
        return user(db, uid)
    except (jwt.PyJWTError, ValueError, TypeError):
        raise HTTPException(401, "Your session expired. Please log in.") from None
