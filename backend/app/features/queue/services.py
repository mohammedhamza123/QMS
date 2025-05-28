"""منطق أعمال الطابور: الانضمام، الترتيب، الوقت المتوقع، والإلغاء."""

from datetime import date, datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.core.enums import ACTIVE_TICKET_STATUSES, ServiceQueueState, TicketStatus, UserRole
from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.features.catalog.models import ServiceType
from app.features.institutions.models import Institution
from app.features.queue.models import Ticket
from app.features.queue.schemas import (
    QueueStatus,
    TicketDetail,
    TicketRead,
    WaitingTicketRead,
)
from app.features.realtime import services as realtime_services
from app.features.users.models import User

MAX_TICKET_NUMBER_RETRIES = 5
SECONDS_PER_MINUTE = 60


def current_service_date() -> date:
    """الطوابير تُعاد تصفيرها يومياً، لذا كل تذكرة مرتبطة بتاريخ يومها."""
    return datetime.now(timezone.utc).date()


async def _load_service_type(session: AsyncSession, service_type_id: int) -> ServiceType:
    service_type = await session.get(ServiceType, service_type_id)
    if service_type is None:
        raise NotFoundError("نوع الخدمة غير موجود", code="SERVICE_TYPE_NOT_FOUND")
    return service_type


async def count_waiting_by_service(
    session: AsyncSession, service_type_ids: list[int]
) -> dict[int, int]:
    """عدد المنتظرين لكل خدمة باستعلام تجميعي واحد بدلاً من استعلام لكل خدمة."""
    if not service_type_ids:
        return {}

    result = await session.execute(
        select(Ticket.service_type_id, func.count(Ticket.id))
        .where(
            Ticket.service_type_id.in_(service_type_ids),
            Ticket.service_date == current_service_date(),
            Ticket.status == TicketStatus.WAITING,
        )
        .group_by(Ticket.service_type_id)
    )
    return {service_type_id: count for service_type_id, count in result.all()}


async def count_active_tickets(session: AsyncSession, service_type_id: int) -> int:
    total = await session.scalar(
        select(func.count(Ticket.id)).where(
            Ticket.service_type_id == service_type_id,
            Ticket.status.in_(tuple(ACTIVE_TICKET_STATUSES)),
        )
    )
    return total or 0


async def get_average_service_minutes(
    session: AsyncSession, service_type: ServiceType
) -> int:
    """متوسط متحرك لآخر التذاكر المنتهية، ويرجع للزمن الافتراضي عند نقص البيانات."""
    durations_subquery = (
        select(
            (
                func.julianday(Ticket.finished_at) - func.julianday(Ticket.called_at)
            ).label("duration_days")
        )
        .where(
            Ticket.service_type_id == service_type.id,
            Ticket.status == TicketStatus.DONE,
            Ticket.called_at.is_not(None),
            Ticket.finished_at.is_not(None),
        )
        .order_by(Ticket.finished_at.desc())
        .limit(settings.service_time_sample_size)
        .subquery()
    )

    average_days = await session.scalar(
        select(func.avg(durations_subquery.c.duration_days))
    )
    if not average_days:
        return service_type.default_service_minutes

    average_minutes = round(average_days * 24 * 60)
    return max(1, average_minutes)


async def get_now_serving_number(
    session: AsyncSession, service_type_id: int
) -> int | None:
    """رقم التذكرة التي يجري خدمتها أو نودي عليها حالياً."""
    return await session.scalar(
        select(Ticket.ticket_number)
        .where(
            Ticket.service_type_id == service_type_id,
            Ticket.service_date == current_service_date(),
            Ticket.status.in_((TicketStatus.CALLED, TicketStatus.SERVING)),
        )
        .order_by(Ticket.called_at.desc())
        .limit(1)
    )


async def count_people_ahead(session: AsyncSession, ticket: Ticket) -> int:
    """عدد المنتظرين الذين سبقوا هذه التذكرة في نفس الخدمة واليوم."""
    if ticket.status is not TicketStatus.WAITING:
        return 0

    total = await session.scalar(
        select(func.count(Ticket.id)).where(
            Ticket.service_type_id == ticket.service_type_id,
            Ticket.service_date == ticket.service_date,
            Ticket.status == TicketStatus.WAITING,
            Ticket.id < ticket.id,
        )
    )
    return total or 0


async def get_active_ticket(session: AsyncSession, user_id: int) -> Ticket | None:
    result = await session.execute(
        select(Ticket)
        .where(
            Ticket.user_id == user_id,
            Ticket.status.in_(tuple(ACTIVE_TICKET_STATUSES)),
            Ticket.service_date == current_service_date(),
        )
        .order_by(Ticket.id.desc())
        .limit(1)
    )
    return result.scalar_one_or_none()


async def _next_ticket_number(session: AsyncSession, service_type_id: int) -> int:
    last_number = await session.scalar(
        select(func.max(Ticket.ticket_number)).where(
            Ticket.service_type_id == service_type_id,
            Ticket.service_date == current_service_date(),
        )
    )
    return (last_number or 0) + 1


async def join_queue(session: AsyncSession, user: User, service_type_id: int) -> Ticket:
    """انضمام مواطن إلى طابور خدمة، مع ضمان عدم تكرار رقم التذكرة."""
    service_type = await _load_service_type(session, service_type_id)
    await _ensure_queue_accepts(session, service_type)

    institution = await session.get(Institution, service_type.institution_id)
    if institution is None or not institution.is_active:
        raise ConflictError("المؤسسة غير متاحة حالياً", code="INSTITUTION_INACTIVE")

    if await get_active_ticket(session, user.id) is not None:
        raise ConflictError(
            "لديك دور نشط بالفعل، أنهه أو ألغه قبل الانضمام لطابور آخر",
            code="ACTIVE_TICKET_EXISTS",
        )

    # القيد الفريد على رقم التذكرة هو الضامن النهائي عند تزامن طلبين على نفس الخدمة
    for _ in range(MAX_TICKET_NUMBER_RETRIES):
        ticket = Ticket(
            service_type_id=service_type.id,
            institution_id=service_type.institution_id,
            user_id=user.id,
            ticket_number=await _next_ticket_number(session, service_type.id),
            service_date=current_service_date(),
            status=TicketStatus.WAITING,
        )
        session.add(ticket)
        try:
            await session.commit()
        except IntegrityError:
            await session.rollback()
            continue

        await session.refresh(ticket)
        await broadcast_queue_status(session, service_type)
        return ticket

    raise ConflictError("تعذّر حجز رقم دور، أعد المحاولة", code="TICKET_NUMBER_CONFLICT")


async def _ensure_queue_accepts(session: AsyncSession, service_type: ServiceType) -> None:
    if service_type.queue_state == ServiceQueueState.PAUSED:
        raise ConflictError("الطابور متوقف مؤقتاً", code="QUEUE_PAUSED")
    if service_type.queue_state == ServiceQueueState.CLOSED or not service_type.is_active:
        raise ConflictError("هذه الخدمة غير متاحة حالياً", code="SERVICE_TYPE_INACTIVE")
    if service_type.capacity is None:
        return
    waiting = await count_waiting_by_service(session, [service_type.id])
    if waiting.get(service_type.id, 0) >= service_type.capacity:
        raise ConflictError("الطابور وصل إلى سعته القصوى", code="QUEUE_AT_CAPACITY")


async def get_ticket(session: AsyncSession, ticket_id: int) -> Ticket:
    ticket = await session.get(Ticket, ticket_id)
    if ticket is None:
        raise NotFoundError("التذكرة غير موجودة", code="TICKET_NOT_FOUND")
    return ticket


async def build_ticket_detail(session: AsyncSession, ticket: Ticket) -> TicketDetail:
    """تجميع تفاصيل التذكرة مع ترتيبها ووقتها المتوقع."""
    service_type = await _load_service_type(session, ticket.service_type_id)
    institution = await session.get(Institution, ticket.institution_id)
    people_ahead = await count_people_ahead(session, ticket)
    average_minutes = await get_average_service_minutes(session, service_type)

    return TicketDetail(
        **TicketRead.model_validate(ticket).model_dump(),
        institution_name=institution.name if institution else "",
        service_type_name=service_type.name,
        position=people_ahead + 1 if ticket.status is TicketStatus.WAITING else 0,
        people_ahead=people_ahead,
        estimated_wait_minutes=people_ahead * average_minutes,
        now_serving_number=await get_now_serving_number(session, ticket.service_type_id),
    )


async def get_my_active_ticket(session: AsyncSession, user: User) -> TicketDetail:
    ticket = await get_active_ticket(session, user.id)
    if ticket is None:
        raise NotFoundError("لا يوجد لديك دور نشط", code="NO_ACTIVE_TICKET")
    return await build_ticket_detail(session, ticket)


async def cancel_ticket(session: AsyncSession, user: User, ticket_id: int) -> int:
    """إلغاء المواطن لدوره وخروجه من الطابور."""
    ticket = await get_ticket(session, ticket_id)

    if ticket.user_id != user.id:
        raise ForbiddenError("لا يمكنك إلغاء دور مستخدم آخر")
    if ticket.status not in ACTIVE_TICKET_STATUSES:
        raise ConflictError("لا يمكن إلغاء دور منتهٍ", code="TICKET_NOT_ACTIVE")

    ticket.status = TicketStatus.CANCELLED
    ticket.finished_at = datetime.now(timezone.utc)
    await session.commit()

    service_type = await _load_service_type(session, ticket.service_type_id)
    await broadcast_queue_status(session, service_type)
    return service_type.id


async def build_queue_status(
    session: AsyncSession, service_type: ServiceType
) -> QueueStatus:
    waiting_counts = await count_waiting_by_service(session, [service_type.id])
    waiting_count = waiting_counts.get(service_type.id, 0)
    average_minutes = await get_average_service_minutes(session, service_type)

    return QueueStatus(
        service_type_id=service_type.id,
        service_type_name=service_type.name,
        institution_id=service_type.institution_id,
        waiting_count=waiting_count,
        now_serving_number=await get_now_serving_number(session, service_type.id),
        average_service_minutes=average_minutes,
        estimated_wait_minutes=waiting_count * average_minutes,
    )


async def get_queue_status(session: AsyncSession, service_type_id: int) -> QueueStatus:
    service_type = await _load_service_type(session, service_type_id)
    return await build_queue_status(session, service_type)


async def broadcast_queue_status(
    session: AsyncSession, service_type: ServiceType
) -> None:
    """بث حالة الطابور المحدّثة لكل المشتركين عبر WebSocket."""
    status_snapshot = await build_queue_status(session, service_type)
    await realtime_services.broadcast_queue_status(
        service_type.id, status_snapshot.model_dump(mode="json")
    )


async def list_waiting_tickets(
    session: AsyncSession, service_type_id: int, limit: int
) -> list[WaitingTicketRead]:
    """قائمة المنتظرين لشاشة الموظف، بتحميل مسبق للمستخدم لتفادي N+1."""
    result = await session.execute(
        select(Ticket)
        .options(selectinload(Ticket.user))
        .where(
            Ticket.service_type_id == service_type_id,
            Ticket.service_date == current_service_date(),
            Ticket.status == TicketStatus.WAITING,
        )
        .order_by(Ticket.id)
        .limit(limit)
    )

    return [
        WaitingTicketRead(
            id=ticket.id,
            ticket_number=ticket.ticket_number,
            status=ticket.status,
            citizen_name=ticket.user.full_name,
            position=index,
            created_at=ticket.created_at,
        )
        for index, ticket in enumerate(result.scalars(), start=1)
    ]
