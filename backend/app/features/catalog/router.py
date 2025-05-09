"""مسارات أنواع الخدمات داخل المؤسسة."""

from fastapi import APIRouter, BackgroundTasks, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import (
    ensure_same_institution,
    get_current_user,
    require_roles,
)
from app.core.enums import UserRole
from app.features.catalog import services as catalog_services
from app.features.notifications import services as notifications_services
from app.features.catalog.schemas import (
    ServiceTypeCreate,
    ServiceTypeRead,
    ServiceTypeUpdate,
    ServiceTypeWithLoad,
)
from app.features.institutions import services as institutions_services
from app.features.users.models import User

router = APIRouter(prefix="/institutions/{institution_id}/service-types", tags=["الخدمات"])

manage_service_types = require_roles(UserRole.SYSTEM_ADMIN, UserRole.INSTITUTION_ADMIN)


@router.get(
    "",
    response_model=list[ServiceTypeWithLoad],
    summary="خدمات المؤسسة مع حجم الطابور والوقت المتوقع",
)
async def list_service_types(
    institution_id: int,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[ServiceTypeWithLoad]:
    await institutions_services.get_by_id(session, institution_id)
    show_inactive = current_user.role in (UserRole.SYSTEM_ADMIN, UserRole.INSTITUTION_ADMIN)
    return await catalog_services.list_with_load(
        session, institution_id, active_only=not show_inactive
    )


@router.post(
    "",
    response_model=ServiceTypeRead,
    status_code=status.HTTP_201_CREATED,
    summary="إضافة نوع خدمة",
)
async def create_service_type(
    institution_id: int,
    payload: ServiceTypeCreate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_service_types),
) -> ServiceTypeRead:
    ensure_same_institution(current_user, institution_id)
    await institutions_services.get_by_id(session, institution_id)
    service_type = await catalog_services.create_service_type(
        session, institution_id, payload
    )
    return ServiceTypeRead.model_validate(service_type)


@router.patch(
    "/{service_type_id}",
    response_model=ServiceTypeRead,
    summary="تعديل نوع خدمة أو زمنها",
)
async def update_service_type(
    institution_id: int,
    service_type_id: int,
    payload: ServiceTypeUpdate,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_service_types),
) -> ServiceTypeRead:
    ensure_same_institution(current_user, institution_id)
    current = await catalog_services.get_in_institution(
        session, institution_id, service_type_id
    )
    previous_state = current.queue_state
    service_type = await catalog_services.update_service_type(
        session, institution_id, service_type_id, payload
    )
    if service_type.queue_state != previous_state:
        background_tasks.add_task(
            notifications_services.notify_queue_state_changed,
            service_type.id,
            service_type.name,
            str(service_type.queue_state),
        )
    return ServiceTypeRead.model_validate(service_type)


@router.delete(
    "/{service_type_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="حذف نوع خدمة",
)
async def delete_service_type(
    institution_id: int,
    service_type_id: int,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_service_types),
) -> None:
    ensure_same_institution(current_user, institution_id)
    await catalog_services.delete_service_type(session, institution_id, service_type_id)
