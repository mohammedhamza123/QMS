"""منطق أعمال التقارير والإحصائيات."""

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import ensure_same_institution
from app.core.enums import TicketStatus
from app.core.exceptions import NotFoundError
from app.features.catalog.models import ServiceType
from app.features.institutions.models import Institution
from app.features.queue import services as queue_services
from app.features.queue.models import Ticket
from app.features.reports.schemas import (
    InstitutionReport,
    InstitutionSummary,
    ServiceTypeStats,
    SystemReport,
)
from app.features.users.models import User

SECONDS_PER_MINUTE = 60


def _skip_rate(completed: int, skipped: int) -> float:
    total = completed + skipped
    if total == 0:
        return 0.0
    return round((skipped / total) * 100, 1)


async def _average_wait_minutes(
    session: AsyncSession, *, institution_id: int | None, service_type_id: int | None, report_date: date
) -> float:
    filters = [
        Ticket.service_date == report_date,
        Ticket.status == TicketStatus.DONE,
        Ticket.called_at.is_not(None),
    ]
    if institution_id is not None:
        filters.append(Ticket.institution_id == institution_id)
    if service_type_id is not None:
        filters.append(Ticket.service_type_id == service_type_id)

    average_days = await session.scalar(
        select(
            func.avg(func.julianday(Ticket.called_at) - func.julianday(Ticket.created_at))
        ).where(*filters)
    )
    if not average_days:
        return 0.0
    return round(average_days * 24 * 60, 1)


async def _ticket_counts(
    session: AsyncSession, *, institution_id: int | None, service_type_id: int | None, report_date: date
) -> tuple[int, int, int, int]:
    filters = [Ticket.service_date == report_date]
    if institution_id is not None:
        filters.append(Ticket.institution_id == institution_id)
    if service_type_id is not None:
        filters.append(Ticket.service_type_id == service_type_id)

    total = await session.scalar(
        select(func.count(Ticket.id)).where(*filters)
    ) or 0
    completed = await session.scalar(
        select(func.count(Ticket.id)).where(*filters, Ticket.status == TicketStatus.DONE)
    ) or 0
    skipped = await session.scalar(
        select(func.count(Ticket.id)).where(*filters, Ticket.status == TicketStatus.SKIPPED)
    ) or 0
    cancelled = await session.scalar(
        select(func.count(Ticket.id)).where(*filters, Ticket.status == TicketStatus.CANCELLED)
    ) or 0
    return total, completed, skipped, cancelled


async def _service_type_stats(
    session: AsyncSession, service_type: ServiceType, report_date: date
) -> ServiceTypeStats:
    total, completed, skipped, cancelled = await _ticket_counts(
        session, institution_id=None, service_type_id=service_type.id, report_date=report_date
    )
    return ServiceTypeStats(
        service_type_id=service_type.id,
        service_type_name=service_type.name,
        total_tickets=total,
        completed_tickets=completed,
        skipped_tickets=skipped,
        cancelled_tickets=cancelled,
        average_wait_minutes=await _average_wait_minutes(
            session, institution_id=None, service_type_id=service_type.id, report_date=report_date
        ),
        skip_rate_percent=_skip_rate(completed, skipped),
    )


async def get_institution_report(
    session: AsyncSession, institution_id: int, report_date: date | None = None
) -> InstitutionReport:
    institution = await session.get(Institution, institution_id)
    if institution is None:
        raise NotFoundError("المؤسسة غير موجودة", code="INSTITUTION_NOT_FOUND")

    target_date = report_date or queue_services.current_service_date()
    total, completed, skipped, _ = await _ticket_counts(
        session, institution_id=institution_id, service_type_id=None, report_date=target_date
    )
    waiting_tickets, serving_tickets = await _occupancy_counts(
        session, institution_id, target_date
    )

    service_types_result = await session.execute(
        select(ServiceType)
        .where(ServiceType.institution_id == institution_id)
        .order_by(ServiceType.name)
    )
    service_types = [
        await _service_type_stats(session, item, target_date)
        for item in service_types_result.scalars()
    ]

    return InstitutionReport(
        institution_id=institution.id,
        institution_name=institution.name,
        report_date=target_date,
        total_tickets=total,
        completed_tickets=completed,
        skipped_tickets=skipped,
        average_wait_minutes=await _average_wait_minutes(
            session, institution_id=institution_id, service_type_id=None, report_date=target_date
        ),
        skip_rate_percent=_skip_rate(completed, skipped),
        waiting_tickets=waiting_tickets,
        serving_tickets=serving_tickets,
        service_types=service_types,
    )


async def _occupancy_counts(
    session: AsyncSession, institution_id: int, report_date: date
) -> tuple[int, int]:
    waiting = await _count_statuses(
        session, institution_id, report_date, (TicketStatus.WAITING,)
    )
    serving = await _count_statuses(
        session,
        institution_id,
        report_date,
        (TicketStatus.CALLED, TicketStatus.SERVING),
    )
    return waiting, serving


async def _count_statuses(
    session: AsyncSession,
    institution_id: int,
    report_date: date,
    statuses: tuple[TicketStatus, ...],
) -> int:
    return await session.scalar(
        select(func.count(Ticket.id)).where(
            Ticket.institution_id == institution_id,
            Ticket.service_date == report_date,
            Ticket.status.in_(statuses),
        )
    ) or 0


async def get_institution_report_for_user(
    session: AsyncSession, user: User, institution_id: int, report_date: date | None = None
) -> InstitutionReport:
    ensure_same_institution(user, institution_id)
    return await get_institution_report(session, institution_id, report_date)


async def get_system_report(
    session: AsyncSession, report_date: date | None = None
) -> SystemReport:
    target_date = report_date or queue_services.current_service_date()

    institutions_result = await session.execute(
        select(Institution).order_by(Institution.name)
    )
    institutions = list(institutions_result.scalars())

    summaries: list[InstitutionSummary] = []
    system_total = system_completed = system_skipped = 0

    for institution in institutions:
        total, completed, skipped, _ = await _ticket_counts(
            session,
            institution_id=institution.id,
            service_type_id=None,
            report_date=target_date,
        )
        system_total += total
        system_completed += completed
        system_skipped += skipped

        summaries.append(
            InstitutionSummary(
                institution_id=institution.id,
                institution_name=institution.name,
                total_tickets=total,
                completed_tickets=completed,
                average_wait_minutes=await _average_wait_minutes(
                    session,
                    institution_id=institution.id,
                    service_type_id=None,
                    report_date=target_date,
                ),
                skip_rate_percent=_skip_rate(completed, skipped),
            )
        )

    active_count = sum(1 for item in institutions if item.is_active)
    return SystemReport(
        report_date=target_date,
        total_institutions=len(institutions),
        active_institutions=active_count,
        total_tickets=system_total,
        completed_tickets=system_completed,
        skipped_tickets=system_skipped,
        average_wait_minutes=await _average_wait_minutes(
            session, institution_id=None, service_type_id=None, report_date=target_date
        ),
        skip_rate_percent=_skip_rate(system_completed, system_skipped),
        institutions=summaries,
    )
