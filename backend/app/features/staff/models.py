"""تعيين الموظف على طوابير مؤسسته، مع إعادة تصدير الجداول التي يعمل عليها."""

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, TimestampMixin
from app.features.queue.models import Ticket
from app.features.users.models import User

__all__ = ["StaffAssignment", "Ticket", "User"]


class StaffAssignment(Base, TimestampMixin):
    __tablename__ = "staff_assignments"
    __table_args__ = (
        UniqueConstraint("user_id", "service_type_id", name="uq_staff_assignment"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    service_type_id: Mapped[int] = mapped_column(
        ForeignKey("service_types.id", ondelete="CASCADE"), nullable=False, index=True
    )
