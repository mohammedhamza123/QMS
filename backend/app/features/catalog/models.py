"""جدول أنواع الخدمات التي تقدمها المؤسسات."""

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin
from app.core.enums import ServiceQueueState

if TYPE_CHECKING:
    from app.features.institutions.models import Institution
    from app.features.queue.models import Ticket


class ServiceType(Base, TimestampMixin):
    __tablename__ = "service_types"
    __table_args__ = (
        UniqueConstraint("institution_id", "name", name="uq_service_type_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    institution_id: Mapped[int] = mapped_column(
        ForeignKey("institutions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(String(400), nullable=True)
    default_service_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    queue_state: Mapped[ServiceQueueState] = mapped_column(
        String(20), default=ServiceQueueState.OPEN, nullable=False
    )
    capacity: Mapped[int | None] = mapped_column(Integer, nullable=True)

    institution: Mapped["Institution"] = relationship(back_populates="service_types")
    tickets: Mapped[list["Ticket"]] = relationship(
        back_populates="service_type", cascade="all, delete-orphan"
    )
