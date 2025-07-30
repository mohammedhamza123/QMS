"""منطق أعمال الإشعارات: تسجيل الأجهزة وإرسال FCM."""

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import SessionFactory
from app.core.enums import TicketStatus
from app.core.fcm import FcmResult, send_message
from app.features.catalog.models import ServiceType
from app.features.institutions.models import Institution
from app.features.notifications.models import Device, NotificationLog
from app.features.notifications.schemas import DeviceRegister
from app.features.queue import services as queue_services
from app.features.queue.models import Ticket
from app.features.users.models import User

_TITLE_LIMIT = 120
_BODY_LIMIT = 400
TURN_NEXT_EVENT = "turn_next"
TURN_APPROACHING_EVENT = "turn_approaching"
_ACTIVE_QUEUE_STATUSES = (
    TicketStatus.WAITING,
    TicketStatus.CALLED,
    TicketStatus.SERVING,
)
_QUEUE_STATE_MESSAGES = {
    "paused": (
        "توقفت الخدمة مؤقتاً",
        "طابور {name} متوقف الآن. احتفظ بتذكرتك إلى أن يُستأنف النداء.",
        "queue_paused",
    ),
    "closed": (
        "أُغلقت الخدمة",
        "طابور {name} أُغلق. راجع المؤسسة إذا كان دورك ما يزال منتظراً.",
        "queue_closed",
    ),
    "open": (
        "عادت الخدمة للعمل",
        "طابور {name} يستقبل الأدوار من جديد.",
        "queue_opened",
    ),
}
_ANNOUNCEMENT_LABELS = {
    "offer": "عرض",
    "notice": "تنبيه",
    "closure": "إغلاق",
}


async def register_device(
    session: AsyncSession, user: User, payload: DeviceRegister
) -> Device:
    """تسجيل جهاز أو تحديث رمز FCM إن كان مسجّلاً مسبقاً."""
    existing = await session.scalar(
        select(Device).where(Device.fcm_token == payload.fcm_token)
    )
    if existing is not None:
        existing.user_id = user.id
        existing.platform = payload.platform
        existing.is_active = True
        await session.commit()
        await session.refresh(existing)
        return existing

    device = Device(
        user_id=user.id,
        fcm_token=payload.fcm_token,
        platform=payload.platform,
    )
    session.add(device)
    await session.commit()
    await session.refresh(device)
    return device


async def unregister_device(session: AsyncSession, user: User, fcm_token: str) -> None:
    """إيقاف جهاز عند تسجيل الخروج حتى لا تصله إشعارات الحساب السابق."""
    device = await session.scalar(select(Device).where(Device.fcm_token == fcm_token))
    if device is None or device.user_id != user.id:
        return

    device.is_active = False
    await session.commit()


async def list_user_notifications(
    session: AsyncSession, user_id: int, limit: int = 20
) -> list[NotificationLog]:
    result = await session.execute(
        select(NotificationLog)
        .where(NotificationLog.user_id == user_id)
        .order_by(NotificationLog.created_at.desc())
        .limit(limit)
    )
    return list(result.scalars())


async def _get_active_tokens(session: AsyncSession, user_id: int) -> list[str]:
    result = await session.execute(
        select(Device.fcm_token).where(
            Device.user_id == user_id, Device.is_active.is_(True)
        )
    )
    return list(result.scalars())


async def _log_notification(
    session: AsyncSession,
    user_id: int,
    title: str,
    body: str,
    event: str,
    is_delivered: bool,
) -> None:
    session.add(
        NotificationLog(
            user_id=user_id,
            title=title,
            body=body,
            event=event,
            is_delivered=is_delivered,
        )
    )
    await session.commit()


def _clip(value: str, limit: int) -> str:
    if len(value) <= limit:
        return value
    return f"{value[: limit - 1]}…"


async def _deactivate_token(session: AsyncSession, token: str) -> None:
    device = await session.scalar(select(Device).where(Device.fcm_token == token))
    if device is None:
        return
    device.is_active = False
    await session.commit()


async def send_to_user(
    session: AsyncSession,
    user_id: int,
    title: str,
    body: str,
    event: str,
    data: dict[str, str] | None = None,
    urgent: bool = False,
) -> bool:
    title = _clip(title, _TITLE_LIMIT)
    body = _clip(body, _BODY_LIMIT)
    tokens = await _get_active_tokens(session, user_id)
    if not tokens:
        await _log_notification(session, user_id, title, body, event, is_delivered=False)
        return False

    payload_data = {"event": event, "urgent": "1" if urgent else "0"}
    payload_data.update(data or {})
    delivered = False
    for token in tokens:
        result = await send_message(token, title, body, payload_data, event, urgent)
        if result is FcmResult.INVALID_TOKEN:
            await _deactivate_token(session, token)
            continue
        if result is FcmResult.SENT:
            delivered = True

    await _log_notification(session, user_id, title, body, event, is_delivered=delivered)
    return delivered


async def notify_ticket_created(
    user_id: int,
    ticket_number: int,
    service_type_name: str,
    estimated_wait_minutes: int,
) -> None:
    async with SessionFactory() as session:
        if estimated_wait_minutes <= 0:
            body = f"رقمك {ticket_number} في {service_type_name}. أنت أول المنتظرين."
        else:
            body = (
                f"رقمك {ticket_number} في {service_type_name}. "
                f"الوقت المتوقع للانتظار: {estimated_wait_minutes} دقيقة."
            )
        await send_to_user(
            session,
            user_id,
            title="تم حجز دورك",
            body=body,
            event="ticket_created",
            data={"ticket_number": str(ticket_number)},
        )


async def notify_turn_arrived(
    user_id: int, ticket_number: int, service_type_name: str
) -> None:
    async with SessionFactory() as session:
        await send_to_user(
            session,
            user_id,
            title="حان دورك",
            body=f"رقم {ticket_number} — {service_type_name}. توجّه الآن إلى شباك الخدمة.",
            event="turn_arrived",
            data={"ticket_number": str(ticket_number)},
            urgent=True,
        )


async def notify_ticket_skipped(user_id: int, ticket_number: int) -> None:
    async with SessionFactory() as session:
        await send_to_user(
            session,
            user_id,
            title="تم تخطي دورك",
            body=f"رقم {ticket_number} تُخطي. راجع الموظف إن كنت ما زلت في المؤسسة.",
            event="ticket_skipped",
            data={"ticket_number": str(ticket_number)},
            urgent=True,
        )


def _people_ahead_phrase(people_ahead: int) -> str:
    if people_ahead == 1:
        return "شخص واحد"
    if people_ahead == 2:
        return "شخصان"
    return f"{people_ahead} أشخاص"


def _approaching_body(ticket_number: int, service_name: str, people_ahead: int) -> str:
    people = _people_ahead_phrase(people_ahead)
    return f"بقي {people} أمامك في {service_name}. دورك رقم {ticket_number}."


async def _ticket_with_people_ahead(
    session: AsyncSession, service_type_id: int, people_ahead: int
) -> Ticket | None:
    """التذكرة التي يسبقها هذا العدد تماماً، لأن الترتيب هو ترتيب الإنشاء."""
    return await session.scalar(
        select(Ticket)
        .where(
            Ticket.service_type_id == service_type_id,
            Ticket.service_date == queue_services.current_service_date(),
            Ticket.status == TicketStatus.WAITING,
        )
        .order_by(Ticket.id)
        .offset(people_ahead)
        .limit(1)
    )


async def _same_notice_already_sent(
    session: AsyncSession, user_id: int, event: str, body: str
) -> bool:
    existing = await session.scalar(
        select(NotificationLog.id).where(
            NotificationLog.user_id == user_id,
            NotificationLog.event == event,
            NotificationLog.body == body,
        )
    )
    return existing is not None


async def _notify_waiting_slot(
    session: AsyncSession,
    service_type_id: int,
    people_ahead: int,
    title: str,
    event: str,
    urgent: bool,
) -> None:
    ticket = await _ticket_with_people_ahead(session, service_type_id, people_ahead)
    if ticket is None:
        return

    service_type = await session.get(ServiceType, service_type_id)
    service_name = service_type.name if service_type is not None else "الخدمة"
    if people_ahead == 0:
        body = (
            f"أنت التالي في {service_name}. "
            f"تذكرتك رقم {ticket.ticket_number}. استعد للتوجه إلى الشباك."
        )
    else:
        body = _approaching_body(ticket.ticket_number, service_name, people_ahead)
    if await _same_notice_already_sent(session, ticket.user_id, event, body):
        return

    await send_to_user(
        session,
        ticket.user_id,
        title=title,
        body=body,
        event=event,
        data={
            "ticket_number": str(ticket.ticket_number),
            "people_ahead": str(people_ahead),
        },
        urgent=urgent,
    )


async def notify_upcoming_citizens(service_type_id: int) -> None:
    """إشعار التالي مرة واحدة، ومن صار أمامه العدد المحدد من الأشخاص."""
    async with SessionFactory() as session:
        await _notify_waiting_slot(
            session,
            service_type_id,
            people_ahead=0,
            title="أنت التالي",
            event=TURN_NEXT_EVENT,
            urgent=True,
        )
        await _notify_waiting_slot(
            session,
            service_type_id,
            people_ahead=settings.notify_before_positions,
            title="اقترب دورك",
            event=TURN_APPROACHING_EVENT,
            urgent=False,
        )


async def notify_service_delayed(
    service_type_id: int, delay_minutes: int, reason: str | None
) -> None:
    async with SessionFactory() as session:
        result = await session.execute(
            select(Ticket.user_id).where(
                Ticket.service_type_id == service_type_id,
                Ticket.service_date == queue_services.current_service_date(),
                Ticket.status == TicketStatus.WAITING,
            )
        )
        user_ids = list(result.scalars())

        reason_text = f". السبب: {reason}" if reason else "."
        for user_id in user_ids:
            await send_to_user(
                session,
                user_id,
                title="تأخير في الخدمة",
                body=f"الانتظار سيزيد نحو {delay_minutes} دقيقة{reason_text}",
                event="service_delayed",
                data={"delay_minutes": str(delay_minutes)},
            )


async def _waiting_user_ids(session: AsyncSession, service_type_id: int) -> list[int]:
    result = await session.execute(
        select(Ticket.user_id)
        .where(
            Ticket.service_type_id == service_type_id,
            Ticket.service_date == queue_services.current_service_date(),
            Ticket.status == TicketStatus.WAITING,
        )
        .distinct()
    )
    return list(result.scalars())


async def notify_queue_state_changed(
    service_type_id: int, service_type_name: str, queue_state: str
) -> None:
    """تنبيه المنتظرين عند إيقاف الطابور أو إغلاقه أو إعادته."""
    message = _QUEUE_STATE_MESSAGES.get(queue_state)
    if message is None:
        return

    title, template, event = message
    async with SessionFactory() as session:
        for user_id in await _waiting_user_ids(session, service_type_id):
            await send_to_user(
                session,
                user_id,
                title=title,
                body=template.format(name=service_type_name),
                event=event,
                urgent=queue_state != "open",
            )


def _is_scheduled_later(starts_at: datetime | None) -> bool:
    if starts_at is None:
        return False
    moment = starts_at if starts_at.tzinfo else starts_at.replace(tzinfo=timezone.utc)
    return moment > datetime.now(timezone.utc)


async def _announcement_audience(session: AsyncSession, institution_id: int) -> list[int]:
    result = await session.execute(
        select(Ticket.user_id)
        .where(
            Ticket.institution_id == institution_id,
            Ticket.service_date == queue_services.current_service_date(),
            Ticket.status.in_(_ACTIVE_QUEUE_STATUSES),
        )
        .distinct()
    )
    return list(result.scalars())


async def notify_institution_announcement(
    institution_id: int,
    title: str,
    body: str,
    kind: str,
    is_active: bool,
    starts_at: datetime | None,
) -> None:
    """إشعار من لديهم دور اليوم عند نشر إعلان فعّال."""
    if not is_active or _is_scheduled_later(starts_at):
        return

    label = _ANNOUNCEMENT_LABELS.get(kind, "إعلان")
    async with SessionFactory() as session:
        institution = await session.get(Institution, institution_id)
        institution_name = institution.name if institution is not None else "المؤسسة"
        user_ids = await _announcement_audience(session, institution_id)
        for user_id in user_ids:
            await send_to_user(
                session,
                user_id,
                title=f"{label} — {title}",
                body=f"{institution_name}: {body}",
                event="announcement",
                urgent=kind == "closure",
            )
