"""جدول المؤسسات."""

from datetime import datetime, time
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin
from app.core.enums import AnnouncementKind, InstitutionCategory

if TYPE_CHECKING:
    from app.features.catalog.models import ServiceType
    from app.features.users.models import User


class Institution(Base, TimestampMixin):
    __tablename__ = "institutions"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150), unique=True, index=True, nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    category: Mapped[InstitutionCategory] = mapped_column(
        String(20),
        default=InstitutionCategory.GOVERNMENT,
        nullable=False,
        index=True,
    )
    opens_at: Mapped[time] = mapped_column(Time, nullable=False)
    closes_at: Mapped[time] = mapped_column(Time, nullable=False)
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False, index=True
    )
    logo_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    accent_color: Mapped[str | None] = mapped_column(String(7), nullable=True)

    members: Mapped[list["User"]] = relationship(
        back_populates="institution", cascade="all, delete-orphan"
    )
    service_types: Mapped[list["ServiceType"]] = relationship(
        back_populates="institution", cascade="all, delete-orphan"
    )
    announcements: Mapped[list["InstitutionAnnouncement"]] = relationship(
        back_populates="institution", cascade="all, delete-orphan"
    )


class InstitutionAnnouncement(Base, TimestampMixin):
    __tablename__ = "institution_announcements"

    id: Mapped[int] = mapped_column(primary_key=True)
    institution_id: Mapped[int] = mapped_column(
        ForeignKey("institutions.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    body: Mapped[str] = mapped_column(String(500), nullable=False)
    kind: Mapped[AnnouncementKind] = mapped_column(String(20), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_pinned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    starts_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    institution: Mapped["Institution"] = relationship(back_populates="announcements")
