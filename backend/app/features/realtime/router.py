"""مسار WebSocket لمتابعة حالة الطابور لحظياً."""

from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect

from app.core.database import SessionFactory
from app.core.dependencies import get_user_from_access_token, require_roles
from app.core.enums import UserRole
from app.core.exceptions import AppException
from app.features.queue import services as queue_services
from app.features.realtime import services as realtime_services
from app.features.realtime.schemas import ConnectionsSummary, RealtimeMessage

router = APIRouter(tags=["التحديث اللحظي"])

WS_POLICY_VIOLATION = 1008


@router.websocket("/ws/queue/{service_type_id}")
async def queue_updates(
    websocket: WebSocket,
    service_type_id: int,
    token: str = Query(description="رمز الوصول JWT"),
) -> None:
    """يرسل لقطة فورية لحالة الطابور ثم كل تحديث يطرأ عليه."""
    try:
        # جلسة قصيرة للتحقق واللقطة الأولى فقط، ولا تبقى مفتوحة طوال الاتصال
        async with SessionFactory() as session:
            await get_user_from_access_token(session, token)
            initial_status = await queue_services.get_queue_status(session, service_type_id)
    except AppException as error:
        await websocket.close(code=WS_POLICY_VIOLATION, reason=error.message)
        return

    await realtime_services.manager.connect(service_type_id, websocket)
    try:
        await realtime_services.send_message(
            websocket,
            RealtimeMessage(
                event="queue_status", payload=initial_status.model_dump(mode="json")
            ),
        )
        while True:
            # ننتظر رسائل العميل (نبضات الإبقاء على الاتصال) حتى يُغلق الاتصال
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        await realtime_services.manager.disconnect(service_type_id, websocket)


@router.get(
    "/realtime/connections",
    response_model=ConnectionsSummary,
    tags=["التحديث اللحظي"],
    summary="عدد الاتصالات اللحظية المفتوحة",
    dependencies=[Depends(require_roles(UserRole.SYSTEM_ADMIN))],
)
async def get_connections() -> ConnectionsSummary:
    return realtime_services.get_connections_summary()
