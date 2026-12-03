from fastapi import APIRouter, Depends, HTTPException, Request, Response

from backend.app.core.security import throttle
from backend.app.routes.deps import db
from backend.app.schemas.data import Login, Message, Register, Token
from backend.app.services import auth

router = APIRouter(prefix="/auth", tags=["Authentication"])


def guard(request):
    origin = request.headers.get("origin")
    if origin and origin not in request.app.state.settings.origins:
        raise HTTPException(403, "Origin is not allowed.")
    host = request.client.host if request.client else "unknown"
    throttle(request.app.state.engine, "auth:" + host)


@router.post("/register", response_model=Token, status_code=201)
def register(
    data: Register,
    request: Request,
    response: Response,
    conn=Depends(db, scope="function"),
):
    guard(request)
    return auth.register(conn, data, request.app.state.settings, response)


@router.post("/login", response_model=Token)
def login(
    data: Login,
    request: Request,
    response: Response,
    conn=Depends(db, scope="function"),
):
    guard(request)
    return auth.login(conn, data, request.app.state.settings, response)


@router.post("/refresh", response_model=Token)
def refresh(request: Request, response: Response, conn=Depends(db, scope="function")):
    guard(request)
    return auth.refresh(
        conn, request.cookies.get("refresh", ""), request.app.state.settings, response
    )


@router.post("/logout", response_model=Message)
def logout(request: Request, response: Response, conn=Depends(db, scope="function")):
    guard(request)
    auth.logout(conn, request.cookies.get("refresh", ""))
    response.delete_cookie("refresh", path="/api/v1/auth")
    return {"message": "Logged out."}
