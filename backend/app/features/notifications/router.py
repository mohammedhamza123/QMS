"""مسارات تسجيل الأجهزة وسجل الإشعارات."""

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.features.notifications import services as notifications_services
from app.features.notifications.schemas import DeviceRead, DeviceRegister, NotificationRead
from app.features.users.models import User

router = APIRouter(prefix="/notifications", tags=["الإشعارات"])


@router.post(
    "/devices",
    response_model=DeviceRead,
    status_code=status.HTTP_201_CREATED,
    summary="تسجيل جهاز لاستقبال الإشعارات",
)
async def register_device(
    payload: DeviceRegister,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DeviceRead:
    device = await notifications_services.register_device(session, current_user, payload)
    return DeviceRead.model_validate(device)


@router.delete(
    "/devices",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="إيقاف إشعارات هذا الجهاز",
)
async def unregister_device(
    fcm_token: str = Query(min_length=10, max_length=512),
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    await notifications_services.unregister_device(session, current_user, fcm_token)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("", response_model=list[NotificationRead], summary="سجل إشعاراتي")
async def list_my_notifications(
    limit: int = Query(default=20, ge=1, le=100),
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[NotificationRead]:
    logs = await notifications_services.list_user_notifications(
        session, current_user.id, limit
    )
    return [NotificationRead.model_validate(item) for item in logs]
