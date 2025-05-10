"""نماذج الإدخال والإخراج لأنواع الخدمات."""

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import ServiceQueueState

MIN_SERVICE_MINUTES = 1
MAX_SERVICE_MINUTES = 240
MAX_QUEUE_CAPACITY = 500


class ServiceTypeCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=400)
    default_service_minutes: int = Field(
        ge=MIN_SERVICE_MINUTES,
        le=MAX_SERVICE_MINUTES,
        description="الزمن التقديري لخدمة عميل واحد بالدقائق",
    )
    queue_state: ServiceQueueState = ServiceQueueState.OPEN
    capacity: int | None = Field(default=None, ge=1, le=MAX_QUEUE_CAPACITY)


class ServiceTypeUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=400)
    default_service_minutes: int | None = Field(
        default=None, ge=MIN_SERVICE_MINUTES, le=MAX_SERVICE_MINUTES
    )
    is_active: bool | None = None
    queue_state: ServiceQueueState | None = None
    capacity: int | None = Field(default=None, ge=1, le=MAX_QUEUE_CAPACITY)


class ServiceTypeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    institution_id: int
    name: str
    description: str | None
    default_service_minutes: int
    is_active: bool
    queue_state: ServiceQueueState = ServiceQueueState.OPEN
    capacity: int | None = None


class ServiceTypeWithLoad(ServiceTypeRead):
    """نوع الخدمة مع حالة طابوره الحالية، لتظهر للمواطن قبل الانضمام."""

    waiting_count: int
    estimated_wait_minutes: int
