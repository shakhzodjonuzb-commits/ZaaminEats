from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import httpx

from app.core.config import settings


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64url_decode(encoded: str) -> bytes:
    padding = "=" * ((4 - len(encoded) % 4) % 4)
    return base64.urlsafe_b64decode(encoded + padding)


def hash_password(password: str) -> str:
    """Hash password using Argon2id when installed, otherwise PBKDF2-HMAC-SHA256."""
    try:
        from argon2 import PasswordHasher  # type: ignore

        return PasswordHasher().hash(password)
    except ImportError:
        salt = secrets.token_bytes(16)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 260_000)
        return f"pbkdf2_sha256$260000${_b64url_encode(salt)}${_b64url_encode(dk)}"


def verify_password(password: str, stored_hash: str) -> bool:
    if stored_hash.startswith("$argon2"):
        try:
            from argon2 import PasswordHasher  # type: ignore
            from argon2.exceptions import VerifyMismatchError  # type: ignore

            try:
                return PasswordHasher().verify(stored_hash, password)
            except VerifyMismatchError:
                return False
        except ImportError:
            return False

    if stored_hash.startswith("pbkdf2_sha256$"):
        parts = stored_hash.split("$")
        if len(parts) != 4:
            return False
        _, iterations_s, salt_b64, dk_b64 = parts
        iterations = int(iterations_s)
        salt = _b64url_decode(salt_b64)
        expected = _b64url_decode(dk_b64)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
        return hmac.compare_digest(actual, expected)

    return False


def create_hs256_jwt(payload: Dict[str, Any], secret: str) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    h_b64 = _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    p_b64 = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{h_b64}.{p_b64}".encode("ascii")
    sig = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    return f"{h_b64}.{p_b64}.{_b64url_encode(sig)}"


def verify_hs256_jwt(token: str, secret: str, expected_aud: str = "") -> Dict[str, Any]:
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Noto'g'ri JWT formati.")
    h_b64, p_b64, sig_b64 = parts

    header = json.loads(_b64url_decode(h_b64).decode("utf-8"))
    if header.get("alg") != "HS256":
        raise ValueError("Faqat HS256 JWT algoritmi qo'llab-quvvatlanadi.")

    signing_input = f"{h_b64}.{p_b64}".encode("ascii")
    expected_sig = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    actual_sig = _b64url_decode(sig_b64)
    if not hmac.compare_digest(expected_sig, actual_sig):
        raise ValueError("JWT imzosi tasdiqlanmadi.")

    payload = json.loads(_b64url_decode(p_b64).decode("utf-8"))
    now = int(time.time())
    exp = payload.get("exp")
    if exp is not None and int(exp) < now:
        raise ValueError("Token muddati tugagan.")

    nbf = payload.get("nbf")
    if nbf is not None and int(nbf) > now:
        raise ValueError("Token hali faol emas.")

    if expected_aud:
        aud = payload.get("aud")
        if isinstance(aud, list):
            if expected_aud not in aud:
                raise ValueError("Token audience mos kelmadi.")
        elif aud != expected_aud:
            raise ValueError("Token audience mos kelmadi.")

    return payload


@dataclass
class VerifiedIdentity:
    subject: str
    email: str
    full_name: str
    provider: str  # "netlify_identity" | "local_jwt"
    roles: List[str] = field(default_factory=list)
    raw_claims: Dict[str, Any] = field(default_factory=dict)


def create_local_access_token(user_id: str, email: str, full_name: str, roles: List[str]) -> str:
    now = int(time.time())
    payload = {
        "sub": user_id,
        "email": email,
        "user_metadata": {"full_name": full_name},
        "app_metadata": {"roles": roles},
        "iss": "zaamineats-local",
        "iat": now,
        "exp": now + settings.jwt_access_expires_minutes * 60,
    }
    return create_hs256_jwt(payload, settings.jwt_secret)


async def verify_bearer_token(token: str) -> VerifiedIdentity:
    """
    Verify incoming Bearer token server-side:
    1) If NETLIFY_IDENTITY_JWT_SECRET is configured, verify HS256 signature locally.
    2) Otherwise, if NETLIFY_IDENTITY_SITE_URL is configured, verify via GoTrue /user endpoint.
    3) Also allow local ZaaminEats JWTs signed with JWT_SECRET (for demo/local auth).
    """
    errors: List[str] = []

    if settings.netlify_identity_jwt_secret:
        try:
            claims = verify_hs256_jwt(
                token,
                settings.netlify_identity_jwt_secret,
                expected_aud=settings.netlify_identity_jwt_aud,
            )
            app_meta = claims.get("app_metadata") or {}
            user_meta = claims.get("user_metadata") or {}
            return VerifiedIdentity(
                subject=str(claims.get("sub") or ""),
                email=str(claims.get("email") or "").lower(),
                full_name=str(user_meta.get("full_name") or user_meta.get("name") or claims.get("email") or ""),
                provider="netlify_identity",
                roles=[str(r).upper() for r in (app_meta.get("roles") or [])],
                raw_claims=claims,
            )
        except Exception as exc:
            errors.append(f"netlify_hs256:{exc}")

    # Local backend JWT (demo / fallback sign-in)
    try:
        claims = verify_hs256_jwt(token, settings.jwt_secret)
        if claims.get("iss") == "zaamineats-local":
            app_meta = claims.get("app_metadata") or {}
            user_meta = claims.get("user_metadata") or {}
            return VerifiedIdentity(
                subject=str(claims.get("sub") or ""),
                email=str(claims.get("email") or "").lower(),
                full_name=str(user_meta.get("full_name") or claims.get("email") or ""),
                provider="local_jwt",
                roles=[str(r).upper() for r in (app_meta.get("roles") or [])],
                raw_claims=claims,
            )
    except Exception as exc:
        errors.append(f"local_jwt:{exc}")

    # Remote Netlify Identity verification fallback when shared secret isn't set
    if settings.netlify_identity_site_url:
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get(
                    f"{settings.netlify_identity_site_url}/user",
                    headers={"Authorization": f"Bearer {token}"},
                )
            if resp.status_code == 200:
                data = resp.json()
                app_meta = data.get("app_metadata") or {}
                user_meta = data.get("user_metadata") or {}
                return VerifiedIdentity(
                    subject=str(data.get("id") or ""),
                    email=str(data.get("email") or "").lower(),
                    full_name=str(user_meta.get("full_name") or user_meta.get("name") or data.get("email") or ""),
                    provider="netlify_identity",
                    roles=[str(r).upper() for r in (app_meta.get("roles") or [])],
                    raw_claims=data,
                )
            errors.append(f"netlify_user_http:{resp.status_code}")
        except Exception as exc:
            errors.append(f"netlify_user_err:{exc}")

    raise ValueError("Token tasdiqlanmadi: " + "; ".join(errors or ["noma'lum xato"]))
