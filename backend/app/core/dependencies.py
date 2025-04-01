"""اعتماديات المصادقة وحراسة الأدوار."""

from collections.abc import Awaitable, Callable

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.enums import UserRole
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_token
from app.features.users.models import User

bearer_scheme = HTTPBearer(auto_error=False, description="رمز الوصول JWT")


async def get_user_from_access_token(session: AsyncSession, token: str) -> User:
    """جلب المستخدم النشط صاحب رمز الوصول، وترفع خطأ مصادقة عند أي خلل."""
    payload = decode_token(token, expected_type="access")
    user = await session.get(User, int(payload["sub"]))

    if user is None:
        raise UnauthorizedError("المستخدم غير موجود", code="USER_NOT_FOUND")
    if not user.is_active:
        raise UnauthorizedError("الحساب معطّل", code="INACTIVE_ACCOUNT")

    return user


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_db),
) -> User:
    if credentials is None:
        raise UnauthorizedError("رمز الوصول مطلوب", code="MISSING_TOKEN")
    return await get_user_from_access_token(session, credentials.credentials)


def require_roles(*allowed_roles: UserRole) -> Callable[..., Awaitable[User]]:
    """توليد اعتمادية تسمح فقط للأدوار المحددة بالوصول إلى المسار."""

    async def role_guard(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise ForbiddenError()
        return current_user

    return role_guard


def ensure_same_institution(user: User, institution_id: int) -> None:
    """منع الموظف ومدير المؤسسة من الوصول إلى بيانات مؤسسة أخرى."""
    if user.role is UserRole.SYSTEM_ADMIN:
        return
    if user.institution_id != institution_id:
        raise ForbiddenError("لا تملك صلاحية الوصول إلى بيانات هذه المؤسسة")
