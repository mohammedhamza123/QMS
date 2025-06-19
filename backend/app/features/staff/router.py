"""مسارات إدارة الطابور من قبل الموظف."""

from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.core.enums import UserRole
from app.features.notifications import services as notifications_services
from app.features.staff import services as staff_services
from app.features.staff.schemas import (
    CallNextRequest,
    DelayReportRequest,
    DelayResponse,
    ServedTicketResponse,
)
from app.features.users.models import User

router = APIRouter(prefix="/staff", tags=["الموظف"])

staff_only = require_roles(UserRole.STAFF, UserRole.INSTITUTION_ADMIN)


@router.post("/call-next", response_model=ServedTicketResponse, summary="استدعاء العميل التالي")
async def call_next(
    payload: CallNextRequest,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(staff_only),
) -> ServedTicketResponse:
    response = await staff_services.call_next_citizen(
        session, current_user, payload.service_type_id
    )

    background_tasks.add_task(
        notifications_services.notify_turn_arrived,
        response.ticket.user_id,
        response.ticket.ticket_number,
        response.queue_status.service_type_name,
    )
    background_tasks.add_task(
        notifications_services.notify_upcoming_citizens, payload.service_type_id
    )
    return response


@router.post(
    "/tickets/{ticket_id}/complete",
    response_model=ServedTicketResponse,
    summary="إنهاء خدمة العميل",
)
async def complete_service(
    ticket_id: int,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(staff_only),
) -> ServedTicketResponse:
    return await staff_services.complete_service(session, current_user, ticket_id)


@router.post(
    "/tickets/{ticket_id}/skip",
    response_model=ServedTicketResponse,
    summary="تخطي العميل الحالي",
)
async def skip_citizen(
    ticket_id: int,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(staff_only),
) -> ServedTicketResponse:
    response = await staff_services.skip_citizen(session, current_user, ticket_id)

    background_tasks.add_task(
        notifications_services.notify_ticket_skipped,
        response.ticket.user_id,
        response.ticket.ticket_number,
    )
    background_tasks.add_task(
        notifications_services.notify_upcoming_citizens,
        response.ticket.service_type_id,
    )
    return response


@router.post("/delays", response_model=DelayResponse, summary="الإبلاغ عن تأخير في الخدمة")
async def report_delay(
    payload: DelayReportRequest,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(staff_only),
) -> DelayResponse:
    response = await staff_services.report_delay(
        session, current_user, payload.service_type_id, payload.delay_minutes
    )

    background_tasks.add_task(
        notifications_services.notify_service_delayed,
        payload.service_type_id,
        payload.delay_minutes,
        payload.reason,
    )
    return response
