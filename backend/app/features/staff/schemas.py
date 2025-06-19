"""نماذج الإدخال والإخراج لميزة الموظف."""

from pydantic import BaseModel, Field

from app.features.queue.schemas import QueueStatus, TicketRead

MAX_DELAY_MINUTES = 120


class CallNextRequest(BaseModel):
    service_type_id: int


class DelayReportRequest(BaseModel):
    """الإبلاغ عن تأخير يمدد زمن الخدمة المتوقع لبقية المنتظرين."""

    service_type_id: int
    delay_minutes: int = Field(ge=1, le=MAX_DELAY_MINUTES)
    reason: str | None = Field(default=None, max_length=200)


class ServedTicketResponse(BaseModel):
    ticket: TicketRead
    citizen_name: str
    queue_status: QueueStatus


class DelayResponse(BaseModel):
    notified_citizens: int
    delay_minutes: int


MAX_ASSIGNED_QUEUES = 30


class StaffAssignmentUpdate(BaseModel):
    service_type_ids: list[int] = Field(max_length=MAX_ASSIGNED_QUEUES)


class StaffAssignmentRead(BaseModel):
    service_type_ids: list[int]
