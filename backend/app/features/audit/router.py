"""قراءة سجل التدقيق للإدارة المركزية."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.core.enums import UserRole
from app.core.pagination import Page, PaginationParams, pagination_params
from app.features.audit import services as audit_services
from app.features.audit.schemas import AuditLogRead

router = APIRouter(prefix="/audit", tags=["سجل التدقيق"])


@router.get(
    "",
    response_model=Page[AuditLogRead],
    summary="سجل عمليات الإدارة",
    dependencies=[Depends(require_roles(UserRole.SYSTEM_ADMIN))],
)
async def list_audit_logs(
    action: str | None = Query(default=None, max_length=40, description="تصفية بنوع العملية"),
    params: PaginationParams = Depends(pagination_params),
    session: AsyncSession = Depends(get_db),
) -> Page[AuditLogRead]:
    entries, total = await audit_services.list_logs(session, params, action=action)
    return Page.create(
        [AuditLogRead.model_validate(item) for item in entries], total, params
    )
