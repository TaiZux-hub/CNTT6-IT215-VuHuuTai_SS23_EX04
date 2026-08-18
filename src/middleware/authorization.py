import re

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from src.database import SessionLocal
from src.models import User
from src.security import decode_access_token


PUBLIC_ROUTES = [
    ("GET", r"^/health$"),
    ("POST", r"^/auth/register$"),
    ("POST", r"^/auth/login$"),
    ("GET", r"^/$"),
    ("GET", r"^/docs$"),
    ("GET", r"^/openapi\.json$"),
    ("GET", r"^/redoc$")
]


PROTECTED_ROUTES = [
    ("GET", r"^/exams$"),
    ("GET", r"^/users/me/results$")
]


ADMIN_ROUTES = [
    ("POST", r"^/admin/exams$"),
    ("PATCH", r"^/admin/exams/[0-9]+/lock$"),
    ("GET", r"^/admin/results$"),
    ("ANY", r"^/admin(?:/|$)")
]


def route_matches(method: str, path: str, routes):
    for route_method, pattern in routes:
        if route_method == "ANY" or route_method == method:
            if re.fullmatch(pattern, path):
                return True

    return False


class AuthorizationMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):

        if request.method == "OPTIONS":
            return await call_next(request)

        method = request.method
        path = request.url.path

        if route_matches(method, path, PUBLIC_ROUTES):
            return await call_next(request)

        is_protected = route_matches(
            method,
            path,
            PROTECTED_ROUTES
        )

        is_admin = route_matches(
            method,
            path,
            ADMIN_ROUTES
        )

        if not is_protected and not is_admin:
            return await call_next(request)

        authorization = request.headers.get("Authorization")

        if not authorization:
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Missing Authorization header"
                }
            )

        if not authorization.startswith("Bearer "):
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Invalid Authorization header"
                }
            )

        token = authorization.split(" ", 1)[1]

        payload = decode_access_token(token)

        if not payload:
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Invalid or expired token"
                }
            )

        username = payload.get("sub")

        if not username:
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Invalid token"
                }
            )

        db = SessionLocal()

        try:
            user = db.query(User).filter(
                User.username == username
            ).first()

            if not user:
                return JSONResponse(
                    status_code=401,
                    content={
                        "detail": "User not found"
                    }
                )

            if not user.is_active:
                return JSONResponse(
                    status_code=401,
                    content={
                        "detail": "User is inactive"
                    }
                )

            if is_admin and user.role != "admin":
                return JSONResponse(
                    status_code=403,
                    content={
                        "detail": "Admin permission required"
                    }
                )

            if is_protected and user.role not in ["user", "admin"]:
                return JSONResponse(
                    status_code=403,
                    content={
                        "detail": "Permission denied"
                    }
                )

            request.state.username = user.username
            request.state.role = user.role

            return await call_next(request)

        finally:
            db.close()