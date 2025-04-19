"""مسارات الملف الشخصي للمستخدم الحالي."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.features.users import services as users_services
from app.features.users.models import User
from app.features.users.schemas import PasswordChange, UserRead, UserUpdate

router = APIRouter(prefix="/users", tags=["المستخدمون"])


@router.get("/me", response_model=UserRead, summary="بيانات المستخدم الحالي")
async def read_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.patch("/me", response_model=UserRead, summary="تعديل الملف الشخصي")
async def update_me(
    payload: UserUpdate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> User:
    return await users_services.update_profile(session, current_user, payload)


@router.post(
    "/me/password",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="تغيير كلمة المرور",
)
async def change_my_password(
    payload: PasswordChange,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    await users_services.change_password(session, current_user, payload)
