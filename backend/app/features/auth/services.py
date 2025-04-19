"""منطق أعمال المصادقة."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import UserRole
from app.core.exceptions import UnauthorizedError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
)
from app.features.auth.schemas import (
    AuthResponse,
    LoginRequest,
    RegisterRequest,
    TokenPair,
)
from app.features.users import services as users_services
from app.features.users.models import User
from app.features.users.schemas import UserRead

INVALID_CREDENTIALS_MESSAGE = "رقم الهاتف أو كلمة المرور غير صحيحة"


def _issue_tokens(user: User) -> TokenPair:
    return TokenPair(
        access_token=create_access_token(user.id, user.role),
        refresh_token=create_refresh_token(user.id, user.role),
    )


def _build_response(user: User) -> AuthResponse:
    return AuthResponse(user=UserRead.model_validate(user), tokens=_issue_tokens(user))


async def register_citizen(session: AsyncSession, payload: RegisterRequest) -> AuthResponse:
    user = await users_services.create_user(
        session,
        full_name=payload.full_name,
        phone=payload.phone,
        password=payload.password,
        role=UserRole.CITIZEN,
    )
    return _build_response(user)


async def login(session: AsyncSession, payload: LoginRequest) -> AuthResponse:
    user = await users_services.get_by_phone(session, payload.phone.strip())

    # نفس الرسالة في الحالتين حتى لا نكشف أي أرقام مسجّلة في النظام
    if user is None or not verify_password(payload.password, user.password_hash):
        raise UnauthorizedError(INVALID_CREDENTIALS_MESSAGE, code="INVALID_CREDENTIALS")
    if not user.is_active:
        raise UnauthorizedError("الحساب معطّل", code="INACTIVE_ACCOUNT")

    return _build_response(user)


async def refresh_tokens(session: AsyncSession, refresh_token: str) -> TokenPair:
    payload = decode_token(refresh_token, expected_type="refresh")
    user = await users_services.get_by_id(session, int(payload["sub"]))

    if not user.is_active:
        raise UnauthorizedError("الحساب معطّل", code="INACTIVE_ACCOUNT")

    return _issue_tokens(user)
