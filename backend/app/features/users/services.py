"""منطق أعمال المستخدمين: الملف الشخصي وحسابات الموظفين."""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import UserRole
from app.core.exceptions import ConflictError, NotFoundError, UnauthorizedError
from app.core.pagination import PaginationParams
from app.core.security import hash_password, verify_password
from app.features.users.models import User
from app.features.users.schemas import PasswordChange, StaffCreate, StaffUpdate, UserUpdate


async def get_by_phone(session: AsyncSession, phone: str) -> User | None:
    result = await session.execute(select(User).where(User.phone == phone))
    return result.scalar_one_or_none()


async def get_by_id(session: AsyncSession, user_id: int) -> User:
    user = await session.get(User, user_id)
    if user is None:
        raise NotFoundError("المستخدم غير موجود", code="USER_NOT_FOUND")
    return user


async def create_user(
    session: AsyncSession,
    *,
    full_name: str,
    phone: str,
    password: str,
    role: UserRole,
    institution_id: int | None = None,
) -> User:
    if await get_by_phone(session, phone) is not None:
        raise ConflictError("رقم الهاتف مسجّل مسبقاً", code="PHONE_ALREADY_USED")

    user = User(
        full_name=full_name,
        phone=phone,
        password_hash=hash_password(password),
        role=role,
        institution_id=institution_id,
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def update_profile(session: AsyncSession, user: User, payload: UserUpdate) -> User:
    if payload.phone and payload.phone != user.phone:
        if await get_by_phone(session, payload.phone) is not None:
            raise ConflictError("رقم الهاتف مسجّل مسبقاً", code="PHONE_ALREADY_USED")
        user.phone = payload.phone

    if payload.full_name:
        user.full_name = payload.full_name

    await session.commit()
    await session.refresh(user)
    return user


async def change_password(
    session: AsyncSession, user: User, payload: PasswordChange
) -> None:
    if not verify_password(payload.current_password, user.password_hash):
        raise UnauthorizedError("كلمة المرور الحالية غير صحيحة", code="WRONG_PASSWORD")

    user.password_hash = hash_password(payload.new_password)
    await session.commit()


async def list_institution_members(
    session: AsyncSession, institution_id: int, params: PaginationParams
) -> tuple[list[User], int]:
    """قائمة موظفي ومديري مؤسسة واحدة مع العدد الكلي."""
    base_filter = (
        User.institution_id == institution_id,
        User.role.in_([UserRole.STAFF, UserRole.INSTITUTION_ADMIN]),
    )

    total = await session.scalar(select(func.count(User.id)).where(*base_filter)) or 0
    result = await session.execute(
        select(User)
        .where(*base_filter)
        .order_by(User.full_name)
        .offset(params.offset)
        .limit(params.page_size)
    )
    return list(result.scalars()), total


async def create_institution_member(
    session: AsyncSession, institution_id: int, payload: StaffCreate
) -> User:
    return await create_user(
        session,
        full_name=payload.full_name,
        phone=payload.phone,
        password=payload.password,
        role=payload.role,
        institution_id=institution_id,
    )


async def get_institution_member(
    session: AsyncSession, institution_id: int, member_id: int
) -> User:
    member = await get_by_id(session, member_id)
    if member.institution_id != institution_id:
        raise NotFoundError("الموظف غير موجود في هذه المؤسسة", code="MEMBER_NOT_FOUND")
    return member


async def update_institution_member(
    session: AsyncSession, institution_id: int, member_id: int, payload: StaffUpdate
) -> User:
    member = await get_institution_member(session, institution_id, member_id)

    if payload.full_name is not None:
        member.full_name = payload.full_name
    if payload.is_active is not None:
        member.is_active = payload.is_active

    await session.commit()
    await session.refresh(member)
    return member


async def delete_institution_member(
    session: AsyncSession, institution_id: int, member_id: int
) -> None:
    member = await get_institution_member(session, institution_id, member_id)
    await session.delete(member)
    await session.commit()
