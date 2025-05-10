"""منطق أعمال المؤسسات."""

import asyncio
import secrets
import string
from datetime import datetime, time, timezone
from uuid import uuid4

from sqlalchemy import func, or_, select
from sqlalchemy.sql.elements import ColumnElement
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import BASE_DIR
from app.core.enums import InstitutionCategory, QueueLoadLevel, UserRole
from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.core.pagination import PaginationParams
from app.features.catalog.models import ServiceType
from app.features.catalog.schemas import ServiceTypeWithLoad
from app.features.institutions.models import Institution, InstitutionAnnouncement
from app.features.institutions.schemas import (
    AnnouncementCreate,
    AnnouncementUpdate,
    InstitutionAnnouncementRead,
    InstitutionCreate,
    InstitutionDetailRead,
    InstitutionDirectoryItem,
    InstitutionRead,
    InstitutionUpdate,
    WorkingHoursUpdate,
)
from app.features.queue import services as queue_services
from app.features.users import services as users_services
from app.features.users.models import User

MAX_LOGO_BYTES = 2 * 1024 * 1024
LOGO_MEDIA_PREFIX = "/media/logos"
_LOGO_TYPES = {
    "image/jpeg": "jpg",
    "image/jpg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
}

CALM_QUEUE_THRESHOLD = 5
BUSY_QUEUE_THRESHOLD = 15
DIRECTORY_ANNOUNCEMENT_LIMIT = 5
GENERATED_PASSWORD_LENGTH = 10
_PASSWORD_ALPHABET = string.ascii_letters + string.digits


def generate_temporary_password() -> str:
    return "".join(
        secrets.choice(_PASSWORD_ALPHABET) for _ in range(GENERATED_PASSWORD_LENGTH)
    )


def resolve_queue_load(total_waiting: int) -> QueueLoadLevel:
    if total_waiting < CALM_QUEUE_THRESHOLD:
        return QueueLoadLevel.CALM
    if total_waiting <= BUSY_QUEUE_THRESHOLD:
        return QueueLoadLevel.MODERATE
    return QueueLoadLevel.BUSY


async def _aggregate_queue_stats(
    session: AsyncSession, institution_ids: list[int]
) -> dict[int, tuple[int, int, int]]:
    """إرجاع (total_waiting, estimated_wait_minutes, active_service_count) لكل مؤسسة."""
    if not institution_ids:
        return {}

    service_types_result = await session.execute(
        select(ServiceType).where(
            ServiceType.institution_id.in_(institution_ids),
            ServiceType.is_active.is_(True),
        )
    )
    service_types = list(service_types_result.scalars())
    if not service_types:
        return {institution_id: (0, 0, 0) for institution_id in institution_ids}

    waiting_counts = await queue_services.count_waiting_by_service(
        session, [item.id for item in service_types]
    )

    stats: dict[int, tuple[int, int, int]] = {
        institution_id: (0, 0, 0) for institution_id in institution_ids
    }
    service_counts: dict[int, int] = {institution_id: 0 for institution_id in institution_ids}

    for service_type in service_types:
        waiting_count = waiting_counts.get(service_type.id, 0)
        average_minutes = await queue_services.get_average_service_minutes(
            session, service_type
        )
        total_waiting, total_wait_minutes, _ = stats[service_type.institution_id]
        stats[service_type.institution_id] = (
            total_waiting + waiting_count,
            total_wait_minutes + waiting_count * average_minutes,
            service_counts[service_type.institution_id],
        )
        service_counts[service_type.institution_id] += 1

    return {
        institution_id: (
            waiting_total,
            wait_minutes,
            service_counts[institution_id],
        )
        for institution_id, (waiting_total, wait_minutes, _) in stats.items()
    }


async def get_by_id(session: AsyncSession, institution_id: int) -> Institution:
    institution = await session.get(Institution, institution_id)
    if institution is None:
        raise NotFoundError("المؤسسة غير موجودة", code="INSTITUTION_NOT_FOUND")
    return institution


async def list_institutions(
    session: AsyncSession,
    params: PaginationParams,
    *,
    search: str | None = None,
    active_only: bool = True,
) -> tuple[list[Institution], int]:
    filters = []
    if active_only:
        filters.append(Institution.is_active.is_(True))
    if search:
        filters.append(Institution.name.ilike(f"%{search.strip()}%"))

    total = await session.scalar(select(func.count(Institution.id)).where(*filters)) or 0
    result = await session.execute(
        select(Institution)
        .where(*filters)
        .order_by(Institution.name)
        .offset(params.offset)
        .limit(params.page_size)
    )
    return list(result.scalars()), total


def _directory_filters(
    *,
    search: str | None,
    category: InstitutionCategory | None,
    active_only: bool,
) -> list[ColumnElement[bool]]:
    filters = []
    if active_only:
        filters.append(Institution.is_active.is_(True))
    if search:
        filters.append(Institution.name.ilike(f"%{search.strip()}%"))
    if category is not None:
        filters.append(Institution.category == category)
    return filters


async def _active_service_types(
    session: AsyncSession, institution_ids: list[int]
) -> list[ServiceType]:
    if not institution_ids:
        return []
    result = await session.execute(
        select(ServiceType).where(
            ServiceType.institution_id.in_(institution_ids),
            ServiceType.is_active.is_(True),
        )
    )
    return list(result.scalars())


async def _current_announcements(
    session: AsyncSession, institution_ids: list[int]
) -> dict[int, list[InstitutionAnnouncement]]:
    if not institution_ids:
        return {}
    now = datetime.now(timezone.utc)
    result = await session.execute(
        select(InstitutionAnnouncement)
        .where(
            InstitutionAnnouncement.institution_id.in_(institution_ids),
            *_current_announcement_filters(now),
        )
        .order_by(
            InstitutionAnnouncement.is_pinned.desc(),
            InstitutionAnnouncement.created_at.desc(),
        )
    )
    grouped: dict[int, list[InstitutionAnnouncement]] = {}
    for item in result.scalars():
        bucket = grouped.setdefault(item.institution_id, [])
        if len(bucket) < DIRECTORY_ANNOUNCEMENT_LIMIT:
            bucket.append(item)
    return grouped


async def _queue_previews(
    session: AsyncSession, service_types: list[ServiceType]
) -> dict[int, list[ServiceTypeWithLoad]]:
    if not service_types:
        return {}
    waiting_counts = await queue_services.count_waiting_by_service(
        session, [item.id for item in service_types]
    )
    grouped: dict[int, list[ServiceTypeWithLoad]] = {}
    for service_type in service_types:
        waiting_count = waiting_counts.get(service_type.id, 0)
        average_minutes = await queue_services.get_average_service_minutes(
            session, service_type
        )
        grouped.setdefault(service_type.institution_id, []).append(
            _service_preview(service_type, waiting_count, average_minutes)
        )
    for bucket in grouped.values():
        bucket.sort(key=lambda item: item.name)
    return grouped


def _service_preview(
    service_type: ServiceType, waiting_count: int, average_minutes: int
) -> ServiceTypeWithLoad:
    return ServiceTypeWithLoad(
        id=service_type.id,
        institution_id=service_type.institution_id,
        name=service_type.name,
        description=service_type.description,
        default_service_minutes=service_type.default_service_minutes,
        is_active=service_type.is_active,
        queue_state=service_type.queue_state,
        capacity=service_type.capacity,
        waiting_count=waiting_count,
        estimated_wait_minutes=waiting_count * average_minutes,
    )


def _to_directory_item(
    institution: Institution,
    queues: list[ServiceTypeWithLoad],
    announcements: list[InstitutionAnnouncement],
) -> InstitutionDirectoryItem:
    total_waiting = sum(item.waiting_count for item in queues)
    estimated_wait_minutes = sum(item.estimated_wait_minutes for item in queues)
    return InstitutionDirectoryItem(
        id=institution.id,
        name=institution.name,
        address=institution.address,
        description=institution.description,
        category=institution.category,
        opens_at=institution.opens_at,
        closes_at=institution.closes_at,
        is_active=institution.is_active,
        logo_url=institution.logo_url,
        accent_color=institution.accent_color,
        total_waiting=total_waiting,
        estimated_wait_minutes=estimated_wait_minutes,
        queue_load=resolve_queue_load(total_waiting),
        active_service_count=len(queues),
        announcements=[
            InstitutionAnnouncementRead.model_validate(item) for item in announcements
        ],
        queues=queues,
    )


async def _directory_items(
    session: AsyncSession, institutions: list[Institution]
) -> list[InstitutionDirectoryItem]:
    institution_ids = [item.id for item in institutions]
    service_types = await _active_service_types(session, institution_ids)
    previews = await _queue_previews(session, service_types)
    announcements = await _current_announcements(session, institution_ids)
    return [
        _to_directory_item(
            institution,
            previews.get(institution.id, []),
            announcements.get(institution.id, []),
        )
        for institution in institutions
    ]


async def list_directory(
    session: AsyncSession,
    params: PaginationParams,
    *,
    search: str | None = None,
    category: InstitutionCategory | None = None,
    active_only: bool = True,
) -> tuple[list[InstitutionDirectoryItem], int]:
    filters = _directory_filters(
        search=search, category=category, active_only=active_only
    )
    total = await session.scalar(select(func.count(Institution.id)).where(*filters)) or 0
    result = await session.execute(
        select(Institution)
        .where(*filters)
        .order_by(Institution.name)
        .offset(params.offset)
        .limit(params.page_size)
    )
    institutions = list(result.scalars())
    return await _directory_items(session, institutions), total


async def get_institution_detail(
    session: AsyncSession, institution_id: int
) -> InstitutionDetailRead:
    institution = await get_by_id(session, institution_id)
    stats = await _aggregate_queue_stats(session, [institution.id])
    total_waiting, estimated_wait_minutes, _ = stats.get(institution.id, (0, 0, 0))

    now = datetime.now(timezone.utc)
    announcements_result = await session.execute(
        select(InstitutionAnnouncement)
        .where(
            InstitutionAnnouncement.institution_id == institution_id,
            *_current_announcement_filters(now),
        )
        .order_by(
            InstitutionAnnouncement.is_pinned.desc(),
            InstitutionAnnouncement.created_at.desc(),
        )
    )
    announcements = list(announcements_result.scalars())

    return InstitutionDetailRead(
        institution=InstitutionRead.model_validate(institution),
        announcements=[
            InstitutionAnnouncementRead.model_validate(item) for item in announcements
        ],
        total_waiting=total_waiting,
        estimated_wait_minutes=estimated_wait_minutes,
        queue_load=resolve_queue_load(total_waiting),
    )


async def create_institution(
    session: AsyncSession, payload: InstitutionCreate
) -> tuple[Institution, User, str | None]:
    """إنشاء المؤسسة وحساب مديرها. تُعاد كلمة المرور مرة واحدة إذا وُلّدت هنا."""
    existing_name = await session.scalar(
        select(Institution.id).where(Institution.name == payload.name)
    )
    if existing_name is not None:
        raise ConflictError("اسم المؤسسة مستخدم مسبقاً", code="INSTITUTION_NAME_USED")

    if await users_services.get_by_phone(session, payload.admin_phone) is not None:
        raise ConflictError("رقم هاتف المدير مسجّل مسبقاً", code="PHONE_ALREADY_USED")

    plain_password = payload.admin_password or generate_temporary_password()
    institution = _new_institution(payload)
    session.add(institution)
    await session.flush()
    admin = await users_services.create_user(
        session,
        full_name=payload.admin_full_name,
        phone=payload.admin_phone,
        password=plain_password,
        role=UserRole.INSTITUTION_ADMIN,
        institution_id=institution.id,
    )
    await session.refresh(institution)
    generated = None if payload.admin_password else plain_password
    return institution, admin, generated


def _new_institution(payload: InstitutionCreate) -> Institution:
    return Institution(
        name=payload.name,
        address=payload.address,
        description=payload.description,
        category=payload.category,
        opens_at=payload.opens_at,
        closes_at=payload.closes_at,
        logo_url=payload.logo_url,
        accent_color=payload.accent_color,
    )


async def update_institution(
    session: AsyncSession, institution_id: int, payload: InstitutionUpdate
) -> Institution:
    institution = await get_by_id(session, institution_id)
    changes = payload.model_dump(exclude_unset=True)

    opens_at = changes.get("opens_at", institution.opens_at)
    closes_at = changes.get("closes_at", institution.closes_at)
    _ensure_working_hours(opens_at, closes_at)

    for field, value in changes.items():
        setattr(institution, field, value)

    await session.commit()
    await session.refresh(institution)
    return institution


async def update_working_hours(
    session: AsyncSession, institution_id: int, payload: WorkingHoursUpdate
) -> Institution:
    institution = await get_by_id(session, institution_id)
    _ensure_working_hours(payload.opens_at, payload.closes_at)
    institution.opens_at = payload.opens_at
    institution.closes_at = payload.closes_at
    await session.commit()
    await session.refresh(institution)
    return institution


def _ensure_working_hours(opens_at: time, closes_at: time) -> None:
    if opens_at >= closes_at:
        raise ConflictError(
            "وقت الفتح يجب أن يسبق وقت الإغلاق", code="INVALID_HOURS"
        )


async def delete_institution(session: AsyncSession, institution_id: int) -> None:
    institution = await get_by_id(session, institution_id)
    await session.delete(institution)
    await session.commit()


def _current_announcement_filters(now: datetime) -> list[ColumnElement[bool]]:
    return [
        InstitutionAnnouncement.is_active.is_(True),
        or_(
            InstitutionAnnouncement.expires_at.is_(None),
            InstitutionAnnouncement.expires_at > now,
        ),
        or_(
            InstitutionAnnouncement.starts_at.is_(None),
            InstitutionAnnouncement.starts_at <= now,
        ),
    ]


def _ensure_announcement_window(
    starts_at: datetime | None, expires_at: datetime | None
) -> None:
    if starts_at is not None and expires_at is not None and starts_at >= expires_at:
        raise ConflictError(
            "بداية الإعلان يجب أن تسبق نهايته", code="INVALID_ANNOUNCEMENT_WINDOW"
        )


async def list_announcements(
    session: AsyncSession, institution_id: int
) -> list[InstitutionAnnouncement]:
    await get_by_id(session, institution_id)
    result = await session.execute(
        select(InstitutionAnnouncement)
        .where(InstitutionAnnouncement.institution_id == institution_id)
        .order_by(
            InstitutionAnnouncement.is_pinned.desc(),
            InstitutionAnnouncement.created_at.desc(),
        )
    )
    return list(result.scalars())


async def create_announcement(
    session: AsyncSession, institution_id: int, payload: AnnouncementCreate
) -> InstitutionAnnouncement:
    await get_by_id(session, institution_id)
    _ensure_announcement_window(payload.starts_at, payload.expires_at)
    announcement = InstitutionAnnouncement(
        institution_id=institution_id, **payload.model_dump()
    )
    session.add(announcement)
    await session.commit()
    await session.refresh(announcement)
    return announcement


async def update_announcement(
    session: AsyncSession,
    institution_id: int,
    announcement_id: int,
    payload: AnnouncementUpdate,
) -> InstitutionAnnouncement:
    announcement = await _announcement_in_institution(
        session, institution_id, announcement_id
    )
    changes = payload.model_dump(exclude_unset=True)
    starts_at = changes.get("starts_at", announcement.starts_at)
    expires_at = changes.get("expires_at", announcement.expires_at)
    _ensure_announcement_window(starts_at, expires_at)
    for field, value in changes.items():
        setattr(announcement, field, value)
    await session.commit()
    await session.refresh(announcement)
    return announcement


async def delete_announcement(
    session: AsyncSession, institution_id: int, announcement_id: int
) -> None:
    announcement = await _announcement_in_institution(
        session, institution_id, announcement_id
    )
    await session.delete(announcement)
    await session.commit()


async def save_institution_logo(content: bytes, content_type: str | None) -> str:
    extension = _logo_extension(content, content_type)
    if extension is None:
        raise ValidationError(
            "صيغة الشعار يجب أن تكون JPG أو PNG أو WEBP",
            code="INVALID_LOGO_TYPE",
        )
    if len(content) > MAX_LOGO_BYTES:
        raise ValidationError("حجم الشعار يجب ألا يتجاوز 2 ميغابايت", code="INVALID_LOGO_SIZE")
    filename = f"{uuid4().hex}.{extension}"
    await asyncio.to_thread(_write_logo, filename, content)
    return f"{LOGO_MEDIA_PREFIX}/{filename}"


def _logo_extension(content: bytes, content_type: str | None) -> str | None:
    # نوع الملف القادم من الهاتف غير موثوق، لذا نطابق التوقيع مع التصريح.
    sniffed = _sniff_logo(content)
    declared = _LOGO_TYPES.get(_media_type(content_type))
    if sniffed is None or (declared is not None and declared != sniffed):
        return None
    return sniffed


def _sniff_logo(content: bytes) -> str | None:
    if content.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if len(content) >= 12 and content.startswith(b"RIFF") and content[8:12] == b"WEBP":
        return "webp"
    return None


def _media_type(content_type: str | None) -> str:
    if not content_type:
        return ""
    return content_type.split(";", maxsplit=1)[0].strip().lower()


def _write_logo(filename: str, content: bytes) -> None:
    directory = BASE_DIR / "media" / "logos"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / filename).write_bytes(content)


async def _announcement_in_institution(
    session: AsyncSession, institution_id: int, announcement_id: int
) -> InstitutionAnnouncement:
    announcement = await session.get(InstitutionAnnouncement, announcement_id)
    if announcement is None or announcement.institution_id != institution_id:
        raise NotFoundError("الإعلان غير موجود", code="ANNOUNCEMENT_NOT_FOUND")
    return announcement
