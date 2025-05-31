"""جدول تذاكر الطابور."""

from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import Date, DateTime, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin
from app.core.enums import TicketStatus

if TYPE_CHECKING:
    from app.features.catalog.models import ServiceType
    from app.features.users.models import User


class Ticket(Base, TimestampMixin):
    __tablename__ = "tickets"
    __table_args__ = (
        # يمنع تكرار رقم التذكرة داخل نفس الخدمة في نفس اليوم حتى مع الطلبات المتزامنة
        UniqueConstraint(
            "service_type_id", "service_date", "ticket_number", name="uq_ticket_number"
        ),
        Index("ix_tickets_queue_order", "service_type_id", "service_date", "status", "id"),
        Index("ix_tickets_user_status", "user_id", "status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    service_type_id: Mapped[int] = mapped_column(
        ForeignKey("service_types.id", ondelete="CASCADE"), nullable=False
    )
    institution_id: Mapped[int] = mapped_column(
        ForeignKey("institutions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    served_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    ticket_number: Mapped[int] = mapped_column(Integer, nullable=False)
    service_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[TicketStatus] = mapped_column(
        String(12), default=TicketStatus.WAITING, nullable=False
    )

    called_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    service_type: Mapped["ServiceType"] = relationship(back_populates="tickets")
    user: Mapped["User"] = relationship(foreign_keys=[user_id])
