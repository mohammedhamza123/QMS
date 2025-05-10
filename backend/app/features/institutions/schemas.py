"""نماذج الإدخال والإخراج لميزة المؤسسات."""

import re
from datetime import datetime, time, timezone

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from pydantic_core import PydanticCustomError

from app.core.enums import AnnouncementKind, InstitutionCategory, QueueLoadLevel
from app.features.catalog.schemas import ServiceTypeWithLoad
from app.features.users.schemas import PHONE_DESCRIPTION, UserRead, validate_phone

HEX_COLOR_PATTERN = re.compile(r"^#[0-9A-Fa-f]{6}$")
STORED_LOGO_PATTERN = re.compile(r"^/media/logos/[0-9a-f]{32}\.(jpg|png|webp)$")
LOGO_URL_MAX_LENGTH = 500
MIN_ANNOUNCEMENT_TEXT = 3


def normalize_logo_url(value: str | None) -> str | None:
    if value is None or value.strip() == "":
        return None
    cleaned = value.strip()
    if len(cleaned) > LOGO_URL_MAX_LENGTH:
        raise ValueError("رابط الشعار طويل جداً")
    if STORED_LOGO_PATTERN.match(cleaned):
        return cleaned
    if cleaned.startswith(("http://", "https://")):
        return cleaned
    raise ValueError("الشعار يجب أن يكون صورة مرفوعة أو رابطاً يبدأ بـ http:// أو https://")


def normalize_accent_color(value: str | None) -> str | None:
    if value is None or value.strip() == "":
        return None
    if not HEX_COLOR_PATTERN.match(value.strip()):
        raise ValueError("لون التمييز يجب أن يكون بصيغة #RRGGBB")
    return value.strip().upper()


class InstitutionBase(BaseModel):
    name: str = Field(min_length=3, max_length=150)
    address: str = Field(min_length=3, max_length=255)
    description: str | None = Field(default=None, max_length=500)
    category: InstitutionCategory = InstitutionCategory.GOVERNMENT
    opens_at: time
    closes_at: time
    logo_url: str | None = Field(default=None, max_length=LOGO_URL_MAX_LENGTH)
    accent_color: str | None = Field(default=None, max_length=7)

    @field_validator("logo_url")
    @classmethod
    def check_logo(cls, value: str | None) -> str | None:
        return normalize_logo_url(value)

    @field_validator("accent_color")
    @classmethod
    def check_accent(cls, value: str | None) -> str | None:
        return normalize_accent_color(value)

    @model_validator(mode="after")
    def check_working_hours(self) -> "InstitutionBase":
        if self.opens_at >= self.closes_at:
            raise ValueError("وقت الفتح يجب أن يسبق وقت الإغلاق")
        return self


class InstitutionCreate(InstitutionBase):
    """إنشاء مؤسسة مع حساب مديرها في عملية واحدة."""

    admin_full_name: str = Field(min_length=3, max_length=120)
    admin_phone: str = Field(description=PHONE_DESCRIPTION)
    admin_password: str | None = Field(default=None, min_length=6, max_length=72)

    @model_validator(mode="after")
    def check_admin_phone(self) -> "InstitutionCreate":
        self.admin_phone = validate_phone(self.admin_phone)
        return self


class WorkingHoursUpdate(BaseModel):
    opens_at: time
    closes_at: time

    @model_validator(mode="after")
    def check_working_hours(self) -> "WorkingHoursUpdate":
        if self.opens_at >= self.closes_at:
            raise PydanticCustomError(
                "working_hours", "وقت الفتح يجب أن يسبق وقت الإغلاق"
            )
        return self


class InstitutionUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=3, max_length=150)
    address: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = Field(default=None, max_length=500)
    category: InstitutionCategory | None = None
    opens_at: time | None = None
    closes_at: time | None = None
    is_active: bool | None = None
    logo_url: str | None = Field(default=None, max_length=LOGO_URL_MAX_LENGTH)
    accent_color: str | None = Field(default=None, max_length=7)

    @field_validator("logo_url")
    @classmethod
    def check_logo(cls, value: str | None) -> str | None:
        return normalize_logo_url(value)

    @field_validator("accent_color")
    @classmethod
    def check_accent(cls, value: str | None) -> str | None:
        return normalize_accent_color(value)


class InstitutionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    address: str
    description: str | None
    category: InstitutionCategory
    opens_at: time
    closes_at: time
    is_active: bool
    logo_url: str | None = None
    accent_color: str | None = None


class InstitutionAnnouncementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    institution_id: int
    title: str
    body: str
    kind: AnnouncementKind
    is_active: bool
    is_pinned: bool = False
    starts_at: datetime | None = None
    expires_at: datetime | None = None


class InstitutionDirectoryItem(BaseModel):
    """مؤسسة في دليل الاكتشاف مع حالة الطابور الحية."""

    id: int
    name: str
    address: str
    description: str | None
    category: InstitutionCategory
    opens_at: time
    closes_at: time
    is_active: bool
    logo_url: str | None = None
    accent_color: str | None = None
    total_waiting: int
    estimated_wait_minutes: int
    queue_load: QueueLoadLevel
    active_service_count: int
    announcements: list[InstitutionAnnouncementRead] = Field(default_factory=list)
    queues: list[ServiceTypeWithLoad] = Field(default_factory=list)


def _require_announcement_text(value: object, message: str) -> object:
    if not isinstance(value, str):
        return value
    cleaned = value.strip()
    if len(cleaned) < MIN_ANNOUNCEMENT_TEXT:
        raise PydanticCustomError("announcement_text", message)
    return cleaned


def _as_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    # وقت بلا منطقة يُكتب من هاتف المدير بالساعة المحلية، لا بالتوقيت العالمي
    if value.tzinfo is None:
        value = value.replace(tzinfo=datetime.now().astimezone().tzinfo)
    return value.astimezone(timezone.utc)


class AnnouncementCreate(BaseModel):
    title: str = Field(max_length=120)
    body: str = Field(max_length=500)
    kind: AnnouncementKind
    is_active: bool = True
    is_pinned: bool = False
    starts_at: datetime | None = None
    expires_at: datetime | None = None

    @field_validator("title", mode="before")
    @classmethod
    def check_title(cls, value: object) -> object:
        return _require_announcement_text(value, "العنوان يجب أن يكون 3 أحرف على الأقل")

    @field_validator("body", mode="before")
    @classmethod
    def check_body(cls, value: object) -> object:
        return _require_announcement_text(value, "النص يجب أن يكون 3 أحرف على الأقل")

    @field_validator("starts_at", "expires_at")
    @classmethod
    def normalize_window(cls, value: datetime | None) -> datetime | None:
        return _as_utc(value)


class AnnouncementUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=120)
    body: str | None = Field(default=None, max_length=500)
    kind: AnnouncementKind | None = None
    is_active: bool | None = None
    is_pinned: bool | None = None
    starts_at: datetime | None = None
    expires_at: datetime | None = None

    @field_validator("title", mode="before")
    @classmethod
    def check_title(cls, value: object) -> object:
        return _require_announcement_text(value, "العنوان يجب أن يكون 3 أحرف على الأقل")

    @field_validator("body", mode="before")
    @classmethod
    def check_body(cls, value: object) -> object:
        return _require_announcement_text(value, "النص يجب أن يكون 3 أحرف على الأقل")

    @field_validator("starts_at", "expires_at")
    @classmethod
    def normalize_window(cls, value: datetime | None) -> datetime | None:
        return _as_utc(value)


class InstitutionDetailRead(BaseModel):
    """تفاصيل المؤسسة مع إعلاناتها النشطة."""

    institution: InstitutionRead
    announcements: list[InstitutionAnnouncementRead]
    total_waiting: int
    estimated_wait_minutes: int
    queue_load: QueueLoadLevel


class InstitutionWithAdmin(BaseModel):
    institution: InstitutionRead
    admin: UserRead
    generated_password: str | None = None


class LogoUploadRead(BaseModel):
    logo_url: str
