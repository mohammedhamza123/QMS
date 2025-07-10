"""مدير اشتراكات WebSocket والبث اللحظي لحالة الطوابير."""

import asyncio
from typing import Any

from fastapi import WebSocket

from app.features.realtime.schemas import ConnectionsSummary, RealtimeMessage


class QueueConnectionManager:
    """يحتفظ باتصالات كل خدمة في الذاكرة ليتم البث لها دون استقصاء قاعدة البيانات."""

    def __init__(self) -> None:
        self._connections: dict[int, set[WebSocket]] = {}
        self._lock = asyncio.Lock()

    async def connect(self, service_type_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._connections.setdefault(service_type_id, set()).add(websocket)

    async def disconnect(self, service_type_id: int, websocket: WebSocket) -> None:
        async with self._lock:
            subscribers = self._connections.get(service_type_id)
            if subscribers is None:
                return

            subscribers.discard(websocket)
            if not subscribers:
                del self._connections[service_type_id]

    async def broadcast(self, service_type_id: int, message: RealtimeMessage) -> None:
        async with self._lock:
            subscribers = list(self._connections.get(service_type_id, ()))

        if not subscribers:
            return

        body = message.model_dump()
        results = await asyncio.gather(
            *(subscriber.send_json(body) for subscriber in subscribers),
            return_exceptions=True,
        )

        # الاتصالات التي فشل الإرسال إليها مغلقة فعلياً، فنزيلها حتى لا تتراكم
        broken = [
            subscriber
            for subscriber, result in zip(subscribers, results)
            if isinstance(result, Exception)
        ]
        for subscriber in broken:
            await self.disconnect(service_type_id, subscriber)

    def summary(self) -> ConnectionsSummary:
        return ConnectionsSummary(
            total_connections=sum(len(group) for group in self._connections.values()),
            subscribed_service_types=len(self._connections),
        )


manager = QueueConnectionManager()


async def broadcast_queue_status(
    service_type_id: int, payload: dict[str, Any]
) -> None:
    await manager.broadcast(
        service_type_id, RealtimeMessage(event="queue_status", payload=payload)
    )


async def send_message(websocket: WebSocket, message: RealtimeMessage) -> None:
    await websocket.send_json(message.model_dump())


def get_connections_summary() -> ConnectionsSummary:
    return manager.summary()
