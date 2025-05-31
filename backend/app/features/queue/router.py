"""مسارات المواطن داخل الطابور."""

from fastapi import APIRouter, BackgroundTasks, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_roles
from app.core.enums import UserRole
from app.features.notifications import services as notifications_services
from app.features.queue import services as queue_services
from app.features.queue.schemas import (
    JoinQueueRequest,
    QueueStatus,
    TicketDetail,
    WaitingTicketRead,
)
from app.features.users.models import User

router = APIRouter(prefix="/queue", tags=["الطابور"])

citizen_only = require_roles(UserRole.CITIZEN)


@router.post(
    "/join",
    response_model=TicketDetail,
    status_code=status.HTTP_201_CREATED,
    summary="الانضمام إلى طابور إلكتروني",
)
async def join_queue(
    payload: JoinQueueRequest,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(citizen_only),
) -> TicketDetail:
    ticket = await queue_services.join_queue(session, current_user, payload.service_type_id)
    detail = await queue_services.build_ticket_detail(session, ticket)

    background_tasks.add_task(
        notifications_services.notify_ticket_created,
        current_user.id,
        detail.ticket_number,
        detail.service_type_name,
        detail.estimated_wait_minutes,
    )
    background_tasks.add_task(
        notifications_services.notify_upcoming_citizens,
        payload.service_type_id,
    )
    return detail


@router.get("/my-ticket", response_model=TicketDetail, summary="دوري الحالي")
async def get_my_ticket(
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(citizen_only),
) -> TicketDetail:
    return await queue_services.get_my_active_ticket(session, current_user)


@router.delete(
    "/tickets/{ticket_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="إلغاء الانتظار والخروج من الطابور",
)
async def cancel_ticket(
    ticket_id: int,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(citizen_only),
) -> None:
    service_type_id = await queue_services.cancel_ticket(session, current_user, ticket_id)
    background_tasks.add_task(
        notifications_services.notify_upcoming_citizens,
        service_type_id,
    )


@router.get(
    "/service-types/{service_type_id}/status",
    response_model=QueueStatus,
    summary="حالة طابور خدمة معينة",
)
async def get_queue_status(
    service_type_id: int,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> QueueStatus:
    return await queue_services.get_queue_status(session, service_type_id)


@router.get(
    "/service-types/{service_type_id}/waiting",
    response_model=list[WaitingTicketRead],
    summary="قائمة المنتظرين في الخدمة",
    dependencies=[
        Depends(
            require_roles(
                UserRole.STAFF, UserRole.INSTITUTION_ADMIN, UserRole.SYSTEM_ADMIN
            )
        )
    ],
)
async def list_waiting(
    service_type_id: int,
    limit: int = Query(default=50, ge=1, le=200, description="حد عدد المنتظرين المعروضين"),
    session: AsyncSession = Depends(get_db),
) -> list[WaitingTicketRead]:
    return await queue_services.list_waiting_tickets(session, service_type_id, limit)
