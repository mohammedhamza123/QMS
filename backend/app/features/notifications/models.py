"""جداول أجهزة الإشعارات وسجل الإرسال."""

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin
from app.core.enums import DevicePlatform

if TYPE_CHECKING:
    from app.features.users.models import User


class Device(Base, TimestampMixin):
    """جهاز مسجَّل لاستقبال إشعارات FCM؛ للمستخدم أن يسجّل أكثر من جهاز."""

    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    fcm_token: Mapped[str] = mapped_column(String(512), unique=True, nullable=False)
    platform: Mapped[DevicePlatform] = mapped_column(String(10), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    user: Mapped["User"] = relationship()


class NotificationLog(Base, TimestampMixin):
    """سجل الإشعارات المرسلة، يستخدم للمتابعة وتشخيص مشاكل التسليم."""

    __tablename__ = "notification_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    body: Mapped[str] = mapped_column(String(400), nullable=False)
    event: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    is_delivered: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
