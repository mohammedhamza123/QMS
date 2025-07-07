"""شكل الرسائل المتبادلة عبر WebSocket."""

from typing import Any, Literal

from pydantic import BaseModel

EventName = Literal["queue_status", "ticket_update", "error"]


class RealtimeMessage(BaseModel):
    """كل رسالة تُرسل للعميل تحمل اسم حدث وحمولة، ليسهل توجيهها في التطبيق."""

    event: EventName
    payload: dict[str, Any]


class ConnectionsSummary(BaseModel):
    """ملخص الاتصالات المفتوحة، يستخدمه مسار مراقبة النظام."""

    total_connections: int
    subscribed_service_types: int
