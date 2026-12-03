from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from backend.app.core.security import read

bearer = HTTPBearer(auto_error=False)


def db(request: Request):
    with request.app.state.engine.begin() as conn:
        yield conn


def current(
    request: Request,
    conn=Depends(db, scope="function"),
    token: HTTPAuthorizationCredentials | None = Depends(bearer),
):
    if not token:
        raise HTTPException(401, "Please log in to continue.")
    return read(conn, token.credentials, request.app.state.settings)


def admin(user=Depends(current)):
    if user["role"] != "admin":
        raise HTTPException(403, "Admin access required.")
    return user
