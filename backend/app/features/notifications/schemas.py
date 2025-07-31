"""نماذج الإدخال والإخراج لميزة الإشعارات."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import DevicePlatform


class DeviceRegister(BaseModel):
    fcm_token: str = Field(min_length=10, max_length=512)
    platform: DevicePlatform


class DeviceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    platform: DevicePlatform
    is_active: bool
    created_at: datetime


class NotificationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    body: str
    event: str
    is_delivered: bool
    created_at: datetime
