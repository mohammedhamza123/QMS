"""تشفير كلمات المرور وإصدار رموز JWT والتحقق منها."""

from datetime import datetime, timedelta, timezone
from typing import Any, Literal

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings
from app.core.exceptions import UnauthorizedError

TokenType = Literal["access", "refresh"]

_password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain_password: str) -> str:
    return _password_context.hash(plain_password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    return _password_context.verify(plain_password, password_hash)


def _create_token(
    subject: int, role: str, token_type: TokenType, expires_delta: timedelta
) -> str:
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": str(subject),
        "role": role,
        "type": token_type,
        "iat": int(now.timestamp()),
        "exp": int((now + expires_delta).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_access_token(user_id: int, role: str) -> str:
    return _create_token(
        user_id, role, "access", timedelta(minutes=settings.access_token_expire_minutes)
    )


def create_refresh_token(user_id: int, role: str) -> str:
    return _create_token(
        user_id, role, "refresh", timedelta(days=settings.refresh_token_expire_days)
    )


def decode_token(token: str, expected_type: TokenType) -> dict[str, Any]:
    """فك الرمز والتحقق من نوعه، ورفع خطأ مصادقة عند أي خلل."""
    try:
        payload = jwt.decode(
            token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm]
        )
    except JWTError as error:
        raise UnauthorizedError(
            "الرمز غير صالح أو منتهي الصلاحية", code="INVALID_TOKEN"
        ) from error

    if payload.get("type") != expected_type:
        raise UnauthorizedError("نوع الرمز غير مناسب لهذه العملية", code="INVALID_TOKEN_TYPE")

    if not str(payload.get("sub", "")).isdigit():
        raise UnauthorizedError("محتوى الرمز غير صالح", code="INVALID_TOKEN")

    return payload
