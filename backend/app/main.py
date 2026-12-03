import json
import logging
import time
import uuid

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException as StarletteHTTPException

from backend.app.core.config import Settings
from backend.app.core.db import connect
from backend.app.routes import auth, shop

log = logging.getLogger("shop")
logging.basicConfig(level=logging.INFO, format="%(message)s")


def create_app(settings=None):
    settings = settings or Settings.read()
    app = FastAPI(
        title="Smart E-Commerce API",
        version="1.0.0",
        description="Extension of the MySQL analytics project. Log in and use the access token with Authorize. Checkout uses an Idempotency-Key header and demo cash on delivery.",
    )
    app.state.settings = settings
    app.state.engine = connect(settings.url)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE"],
        allow_headers=["Authorization", "Content-Type", "Idempotency-Key"],
        expose_headers=["X-Request-ID"],
    )

    def error(request, status, message, details=None, headers=None):
        return JSONResponse(
            status_code=status,
            content={
                "error": {
                    "message": message,
                    "details": details,
                    "request_id": getattr(request.state, "rid", ""),
                }
            },
            headers=headers,
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request, exc):
        return error(request, exc.status_code, str(exc.detail), headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        details = [
            {"field": ".".join(map(str, e["loc"])), "message": e["msg"]}
            for e in exc.errors()
        ]
        return error(request, 422, "Check the highlighted request fields.", details)

    @app.exception_handler(IntegrityError)
    async def conflict(request, exc):
        return error(
            request,
            409,
            "This change conflicts with an existing record. Refresh and try again.",
        )

    @app.middleware("http")
    async def observe(request: Request, call_next):
        request.state.rid = str(uuid.uuid4())
        start = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception as exc:
            # SQL exception strings can contain query parameters: log type only.
            log.error(
                json.dumps(
                    {
                        "event": "error",
                        "id": request.state.rid,
                        "type": type(exc).__name__,
                    }
                )
            )
            response = error(
                request,
                500,
                "Something went wrong. Use the request ID when reporting this problem.",
            )
        route = request.scope.get("route")
        log.info(
            json.dumps(
                {
                    "event": "request",
                    "id": request.state.rid,
                    "route": getattr(route, "path", "unmatched"),
                    "status": response.status_code,
                    "ms": round((time.perf_counter() - start) * 1000, 2),
                }
            )
        )
        response.headers["X-Request-ID"] = request.state.rid
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/health", tags=["Operations"])
    def health():
        return {"status": "ok"}

    @app.get("/ready", tags=["Operations"])
    def ready():
        try:
            with app.state.engine.connect() as db:
                db.execute(text("SELECT 1 FROM web_accounts LIMIT 1"))
            return {"status": "ready"}
        except Exception:
            raise HTTPException(503, "Database is not ready. Run migrations.") from None

    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(shop.router, prefix="/api/v1")
    return app
