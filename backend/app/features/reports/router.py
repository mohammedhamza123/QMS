"""مسارات التقارير والإحصائيات."""

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_roles
from app.core.enums import UserRole
from app.features.reports import services as reports_services
from app.features.reports.schemas import InstitutionReport, SystemReport
from app.features.users.models import User

router = APIRouter(prefix="/reports", tags=["التقارير"])

institution_roles = require_roles(UserRole.INSTITUTION_ADMIN, UserRole.SYSTEM_ADMIN)


@router.get(
    "/institutions/{institution_id}",
    response_model=InstitutionReport,
    summary="تقرير أداء مؤسسة",
)
async def institution_report(
    institution_id: int,
    report_date: date | None = Query(default=None, description="تاريخ التقرير (اليوم افتراضياً)"),
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(institution_roles),
) -> InstitutionReport:
    return await reports_services.get_institution_report_for_user(
        session, current_user, institution_id, report_date
    )


@router.get(
    "/system",
    response_model=SystemReport,
    summary="تقرير النظام الشامل",
    dependencies=[Depends(require_roles(UserRole.SYSTEM_ADMIN))],
)
async def system_report(
    report_date: date | None = Query(default=None, description="تاريخ التقرير (اليوم افتراضياً)"),
    session: AsyncSession = Depends(get_db),
) -> SystemReport:
    return await reports_services.get_system_report(session, report_date)
