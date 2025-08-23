"""نماذج قراءة سجل التدقيق."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AuditLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    actor_id: int | None
    actor_name: str
    action: str
    institution_id: int | None
    summary: str
    created_at: datetime
