"""نماذج الإدخال والإخراج لميزة الطابور."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict

from app.core.enums import TicketStatus


class JoinQueueRequest(BaseModel):
    service_type_id: int


class TicketRead(BaseModel):
    """التذكرة كما تظهر لصاحبها أو للموظف."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_number: int
    service_date: date
    status: TicketStatus
    institution_id: int
    service_type_id: int
    user_id: int
    created_at: datetime
    called_at: datetime | None
    finished_at: datetime | None


class TicketDetail(TicketRead):
    """التذكرة مضافاً إليها موقعها الحالي في الطابور والبيانات الوصفية."""

    institution_name: str
    service_type_name: str
    position: int
    people_ahead: int
    estimated_wait_minutes: int
    now_serving_number: int | None


class QueueStatus(BaseModel):
    """حالة طابور خدمة واحدة، وتُبَث أيضاً عبر WebSocket."""

    service_type_id: int
    service_type_name: str
    institution_id: int
    waiting_count: int
    now_serving_number: int | None
    average_service_minutes: int
    estimated_wait_minutes: int


class WaitingTicketRead(BaseModel):
    """صف في قائمة انتظار الموظف."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_number: int
    status: TicketStatus
    citizen_name: str
    position: int
    created_at: datetime
