import hashlib
import secrets
import time
from collections import defaultdict, deque

from argon2 import PasswordHasher
from fastapi import Request, Response

from app.core.config import settings

SESSION_COOKIE = "ze_session"
CSRF_HEADER = "X-ZaaminEats-Client"
CSRF_VALUE = "zaamineats-web"
_hasher = PasswordHasher()
_rate_buckets: dict[str, deque[float]] = defaultdict(deque)


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except Exception:
        return False


def generate_session_token() -> str:
    return secrets.token_urlsafe(36)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=True,
        samesite="lax",
        secure=settings.app_env == "production",
        max_age=settings.token_ttl_hours * 3600,
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(key=SESSION_COOKIE, path="/")


def check_rate_limit(key: str, limit: int = 10, window_seconds: int = 60) -> bool:
    now = time.monotonic()
    bucket = _rate_buckets[key]
    while bucket and bucket[0] < now - window_seconds:
        bucket.popleft()
    if len(bucket) >= limit:
        return False
    bucket.append(now)
    return True


def client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"
