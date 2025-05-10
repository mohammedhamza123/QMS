"""منطق أعمال أنواع الخدمات."""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import ServiceQueueState
from app.core.exceptions import ConflictError, NotFoundError
from app.features.catalog.models import ServiceType
from app.features.catalog.schemas import (
    ServiceTypeCreate,
    ServiceTypeRead,
    ServiceTypeUpdate,
    ServiceTypeWithLoad,
)
from app.features.queue import services as queue_services


async def get_by_id(session: AsyncSession, service_type_id: int) -> ServiceType:
    service_type = await session.get(ServiceType, service_type_id)
    if service_type is None:
        raise NotFoundError("نوع الخدمة غير موجود", code="SERVICE_TYPE_NOT_FOUND")
    return service_type


async def get_in_institution(
    session: AsyncSession, institution_id: int, service_type_id: int
) -> ServiceType:
    service_type = await get_by_id(session, service_type_id)
    if service_type.institution_id != institution_id:
        raise NotFoundError("نوع الخدمة غير موجود في هذه المؤسسة", code="SERVICE_TYPE_NOT_FOUND")
    return service_type


async def list_by_institution(
    session: AsyncSession, institution_id: int, *, active_only: bool
) -> list[ServiceType]:
    filters = [ServiceType.institution_id == institution_id]
    if active_only:
        filters.append(ServiceType.is_active.is_(True))

    result = await session.execute(
        select(ServiceType).where(*filters).order_by(ServiceType.name)
    )
    return list(result.scalars())


async def list_with_load(
    session: AsyncSession, institution_id: int, *, active_only: bool
) -> list[ServiceTypeWithLoad]:
    """قائمة الخدمات مع حجم الطابور والوقت المتوقع، باستعلام عدّ واحد لكل الخدمات."""
    service_types = await list_by_institution(
        session, institution_id, active_only=active_only
    )
    if not service_types:
        return []

    waiting_counts = await queue_services.count_waiting_by_service(
        session, [item.id for item in service_types]
    )

    services_with_load: list[ServiceTypeWithLoad] = []
    for service_type in service_types:
        waiting_count = waiting_counts.get(service_type.id, 0)
        average_minutes = await queue_services.get_average_service_minutes(
            session, service_type
        )
        services_with_load.append(
            ServiceTypeWithLoad(
                **ServiceTypeRead.model_validate(service_type).model_dump(),
                waiting_count=waiting_count,
                estimated_wait_minutes=waiting_count * average_minutes,
            )
        )
    return services_with_load


async def create_service_type(
    session: AsyncSession, institution_id: int, payload: ServiceTypeCreate
) -> ServiceType:
    duplicate = await session.scalar(
        select(func.count(ServiceType.id)).where(
            ServiceType.institution_id == institution_id, ServiceType.name == payload.name
        )
    )
    if duplicate:
        raise ConflictError("اسم الخدمة مستخدم في هذه المؤسسة", code="SERVICE_TYPE_NAME_USED")

    service_type = ServiceType(institution_id=institution_id, **payload.model_dump())
    _sync_queue_activity(service_type)
    session.add(service_type)
    await session.commit()
    await session.refresh(service_type)
    return service_type


async def update_service_type(
    session: AsyncSession,
    institution_id: int,
    service_type_id: int,
    payload: ServiceTypeUpdate,
) -> ServiceType:
    service_type = await get_in_institution(session, institution_id, service_type_id)

    changes = payload.model_dump(exclude_unset=True)
    for field, value in changes.items():
        setattr(service_type, field, value)
    _sync_queue_activity(service_type, changes)

    await session.commit()
    await session.refresh(service_type)
    return service_type


async def delete_service_type(
    session: AsyncSession, institution_id: int, service_type_id: int
) -> None:
    service_type = await get_in_institution(session, institution_id, service_type_id)

    active_tickets = await queue_services.count_active_tickets(session, service_type_id)
    if active_tickets:
        raise ConflictError(
            "لا يمكن حذف خدمة بها طابور نشط", code="SERVICE_TYPE_HAS_ACTIVE_TICKETS"
        )

    await session.delete(service_type)
    await session.commit()


def _sync_queue_activity(
    service_type: ServiceType, changes: dict | None = None
) -> None:
    """الإغلاق يخفي الخدمة عن المواطن، والإيقاف المؤقت يبقيها ظاهرة دون قبول."""
    if changes is not None and "queue_state" not in changes and "is_active" in changes:
        service_type.queue_state = (
            ServiceQueueState.OPEN if changes["is_active"] else ServiceQueueState.CLOSED
        )
    service_type.is_active = service_type.queue_state != ServiceQueueState.CLOSED
