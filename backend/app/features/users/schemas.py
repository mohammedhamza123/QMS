"""نماذج الإدخال والإخراج لميزة المستخدمين."""

import re

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.enums import UserRole

PHONE_PATTERN = re.compile(r"^09\d{8}$")
PHONE_DESCRIPTION = "رقم هاتف ليبي بصيغة 09XXXXXXXX"


def validate_phone(value: str) -> str:
    normalized = value.strip()
    if not PHONE_PATTERN.match(normalized):
        raise ValueError("رقم الهاتف يجب أن يكون بصيغة 09XXXXXXXX")
    return normalized


class UserRead(BaseModel):
    """بيانات المستخدم الظاهرة للعميل، بدون أي حقول حساسة."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    phone: str
    role: UserRole
    institution_id: int | None
    is_active: bool


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=3, max_length=120)
    phone: str | None = Field(default=None, description=PHONE_DESCRIPTION)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str | None) -> str | None:
        return validate_phone(value) if value else value


class PasswordChange(BaseModel):
    current_password: str = Field(min_length=6, max_length=72)
    new_password: str = Field(min_length=6, max_length=72)


class StaffCreate(BaseModel):
    """إنشاء حساب موظف أو مدير مؤسسة داخل مؤسسة محددة."""

    full_name: str = Field(min_length=3, max_length=120)
    phone: str = Field(description=PHONE_DESCRIPTION)
    password: str = Field(min_length=6, max_length=72)
    role: UserRole = UserRole.STAFF

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str) -> str:
        return validate_phone(value)

    @field_validator("role")
    @classmethod
    def check_role(cls, value: UserRole) -> UserRole:
        if value not in (UserRole.STAFF, UserRole.INSTITUTION_ADMIN):
            raise ValueError("الدور يجب أن يكون موظفاً أو مدير مؤسسة")
        return value


class StaffUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=3, max_length=120)
    is_active: bool | None = None
