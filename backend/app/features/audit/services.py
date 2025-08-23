"""تسجيل وقراءة أثر عمليات الإدارة."""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.pagination import PaginationParams
from app.features.audit.models import AuditLog
from app.features.users.models import User

ACTION_INSTITUTION_CREATED = "institution_created"
ACTION_INSTITUTION_UPDATED = "institution_updated"
ACTION_INSTITUTION_SUSPENDED = "institution_suspended"
ACTION_INSTITUTION_ACTIVATED = "institution_activated"
ACTION_INSTITUTION_DELETED = "institution_deleted"


async def record(
    session: AsyncSession,
    *,
    actor: User,
    action: str,
    summary: str,
    institution_id: int | None = None,
) -> AuditLog:
    entry = AuditLog(
        actor_id=actor.id,
        actor_name=actor.full_name,
        action=action,
        institution_id=institution_id,
        summary=summary,
    )
    session.add(entry)
    await session.commit()
    await session.refresh(entry)
    return entry


async def list_logs(
    session: AsyncSession,
    params: PaginationParams,
    *,
    action: str | None = None,
) -> tuple[list[AuditLog], int]:
    filters = []
    if action:
        filters.append(AuditLog.action == action)
    total = await session.scalar(select(func.count(AuditLog.id)).where(*filters)) or 0
    result = await session.execute(
        select(AuditLog)
        .where(*filters)
        .order_by(AuditLog.id.desc())
        .offset(params.offset)
        .limit(params.page_size)
    )
    return list(result.scalars()), total


def created_summary(institution_name: str, admin_name: str) -> str:
    return f"أُنشئت مؤسسة {institution_name} مع حساب مديرها {admin_name}"


def updated_summary(institution_name: str, was_active: bool, is_active: bool) -> tuple[str, str]:
    if was_active and not is_active:
        return ACTION_INSTITUTION_SUSPENDED, f"أُوقفت مؤسسة {institution_name}"
    if not was_active and is_active:
        return ACTION_INSTITUTION_ACTIVATED, f"فُعّلت مؤسسة {institution_name}"
    return ACTION_INSTITUTION_UPDATED, f"عُدّلت بيانات مؤسسة {institution_name}"


def deleted_summary(institution_name: str) -> str:
    return f"حُذفت مؤسسة {institution_name}"
