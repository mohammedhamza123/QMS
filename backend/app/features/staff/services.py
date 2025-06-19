"""منطق أعمال الموظف: استدعاء الأدوار وتحديث حالة الخدمة."""

from datetime import datetime, timezone

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.dependencies import ensure_same_institution
from app.core.enums import TicketStatus, UserRole
from app.core.exceptions import ConflictError, NotFoundError
from app.features.catalog.models import ServiceType
from app.features.queue import services as queue_services
from app.features.queue.models import Ticket
from app.features.queue.schemas import TicketRead
from app.features.staff.models import StaffAssignment
from app.features.staff.schemas import DelayResponse, ServedTicketResponse
from app.features.users.models import User

IN_PROGRESS_STATUSES = (TicketStatus.CALLED, TicketStatus.SERVING)


async def _get_authorized_service_type(
    session: AsyncSession, staff_member: User, service_type_id: int
) -> ServiceType:
    service_type = await session.get(ServiceType, service_type_id)
    if service_type is None:
        raise NotFoundError("نوع الخدمة غير موجود", code="SERVICE_TYPE_NOT_FOUND")

    ensure_same_institution(staff_member, service_type.institution_id)
    return service_type


async def _get_authorized_ticket(
    session: AsyncSession, staff_member: User, ticket_id: int
) -> Ticket:
    result = await session.execute(
        select(Ticket).options(selectinload(Ticket.user)).where(Ticket.id == ticket_id)
    )
    ticket = result.scalar_one_or_none()
    if ticket is None:
        raise NotFoundError("التذكرة غير موجودة", code="TICKET_NOT_FOUND")

    ensure_same_institution(staff_member, ticket.institution_id)
    return ticket


async def _build_response(
    session: AsyncSession, ticket: Ticket, service_type: ServiceType, citizen_name: str
) -> ServedTicketResponse:
    return ServedTicketResponse(
        ticket=TicketRead.model_validate(ticket),
        citizen_name=citizen_name,
        queue_status=await queue_services.build_queue_status(session, service_type),
    )


async def call_next_citizen(
    session: AsyncSession, staff_member: User, service_type_id: int
) -> ServedTicketResponse:
    """استدعاء أقدم منتظر في الخدمة، بشرط إنهاء الدور الحالي أولاً."""
    service_type = await _get_authorized_service_type(
        session, staff_member, service_type_id
    )

    in_progress = await session.scalar(
        select(Ticket.ticket_number).where(
            Ticket.service_type_id == service_type_id,
            Ticket.service_date == queue_services.current_service_date(),
            Ticket.status.in_(IN_PROGRESS_STATUSES),
        )
    )
    if in_progress is not None:
        raise ConflictError(
            f"أنهِ أو تخطَّ الدور رقم {in_progress} قبل استدعاء التالي",
            code="TICKET_IN_PROGRESS",
        )

    result = await session.execute(
        select(Ticket)
        .options(selectinload(Ticket.user))
        .where(
            Ticket.service_type_id == service_type_id,
            Ticket.service_date == queue_services.current_service_date(),
            Ticket.status == TicketStatus.WAITING,
        )
        .order_by(Ticket.id)
        .limit(1)
    )
    ticket = result.scalar_one_or_none()
    if ticket is None:
        raise NotFoundError("لا يوجد منتظرون في هذه الخدمة", code="QUEUE_EMPTY")

    citizen_name = ticket.user.full_name
    ticket.status = TicketStatus.CALLED
    ticket.called_at = datetime.now(timezone.utc)
    ticket.served_by_id = staff_member.id
    await session.commit()
    await session.refresh(ticket)

    await queue_services.broadcast_queue_status(session, service_type)
    return await _build_response(session, ticket, service_type, citizen_name)


async def _finish_ticket(
    session: AsyncSession, staff_member: User, ticket_id: int, final_status: TicketStatus
) -> ServedTicketResponse:
    ticket = await _get_authorized_ticket(session, staff_member, ticket_id)

    if ticket.status not in IN_PROGRESS_STATUSES:
        raise ConflictError("هذا الدور غير قيد الخدمة", code="TICKET_NOT_IN_PROGRESS")

    citizen_name = ticket.user.full_name
    ticket.status = final_status
    ticket.finished_at = datetime.now(timezone.utc)
    ticket.served_by_id = staff_member.id
    await session.commit()
    await session.refresh(ticket)

    service_type = await _get_authorized_service_type(
        session, staff_member, ticket.service_type_id
    )
    await queue_services.broadcast_queue_status(session, service_type)
    return await _build_response(session, ticket, service_type, citizen_name)


async def complete_service(
    session: AsyncSession, staff_member: User, ticket_id: int
) -> ServedTicketResponse:
    return await _finish_ticket(session, staff_member, ticket_id, TicketStatus.DONE)


async def skip_citizen(
    session: AsyncSession, staff_member: User, ticket_id: int
) -> ServedTicketResponse:
    return await _finish_ticket(session, staff_member, ticket_id, TicketStatus.SKIPPED)


async def get_waiting_user_ids(session: AsyncSession, service_type_id: int) -> list[int]:
    """معرّفات المنتظرين حالياً، لإرسال إشعار جماعي عند الإبلاغ عن تأخير."""
    result = await session.execute(
        select(Ticket.user_id).where(
            Ticket.service_type_id == service_type_id,
            Ticket.service_date == queue_services.current_service_date(),
            Ticket.status == TicketStatus.WAITING,
        )
    )
    return list(result.scalars())


async def report_delay(
    session: AsyncSession, staff_member: User, service_type_id: int, delay_minutes: int
) -> DelayResponse:
    """إبلاغ المنتظرين بتأخير في سير الخدمة دون تغيير ترتيبهم."""
    service_type = await _get_authorized_service_type(
        session, staff_member, service_type_id
    )
    waiting_user_ids = await get_waiting_user_ids(session, service_type_id)

    await queue_services.broadcast_queue_status(session, service_type)
    return DelayResponse(
        notified_citizens=len(waiting_user_ids), delay_minutes=delay_minutes
    )


async def list_assigned_service_ids(
    session: AsyncSession, institution_id: int, member_id: int
) -> list[int]:
    await _require_staff(session, institution_id, member_id)
    result = await session.execute(
        select(StaffAssignment.service_type_id).where(StaffAssignment.user_id == member_id)
    )
    return list(result.scalars())


async def replace_assignments(
    session: AsyncSession,
    institution_id: int,
    member_id: int,
    service_type_ids: list[int],
) -> list[int]:
    """استبدال تعيينات الموظف. قائمة فارغة تعني أنه لم يُربَط بطابور بعد."""
    await _require_staff(session, institution_id, member_id)
    unique_ids = list(dict.fromkeys(service_type_ids))
    await _ensure_services_belong(session, institution_id, unique_ids)
    await session.execute(delete(StaffAssignment).where(StaffAssignment.user_id == member_id))
    for service_type_id in unique_ids:
        session.add(StaffAssignment(user_id=member_id, service_type_id=service_type_id))
    await session.commit()
    return unique_ids


async def _require_staff(
    session: AsyncSession, institution_id: int, member_id: int
) -> User:
    member = await session.get(User, member_id)
    if (
        member is None
        or member.institution_id != institution_id
        or member.role != UserRole.STAFF
    ):
        raise NotFoundError("الموظف غير موجود في هذه المؤسسة", code="STAFF_NOT_FOUND")
    return member


async def _ensure_services_belong(
    session: AsyncSession, institution_id: int, service_type_ids: list[int]
) -> None:
    if not service_type_ids:
        return
    count = await session.scalar(
        select(func.count(ServiceType.id)).where(
            ServiceType.institution_id == institution_id,
            ServiceType.id.in_(service_type_ids),
        )
    )
    if count != len(service_type_ids):
        raise NotFoundError("إحدى الخدمات لا تتبع هذه المؤسسة", code="SERVICE_TYPE_NOT_FOUND")
