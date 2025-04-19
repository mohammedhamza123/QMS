"""نماذج الإدخال والإخراج لميزة المصادقة."""

from pydantic import BaseModel, Field, field_validator

from app.features.users.schemas import PHONE_DESCRIPTION, UserRead, validate_phone


class RegisterRequest(BaseModel):
    """تسجيل مواطن جديد؛ باقي الأدوار تُنشأ من لوحات الإدارة."""

    full_name: str = Field(min_length=3, max_length=120)
    phone: str = Field(description=PHONE_DESCRIPTION)
    password: str = Field(min_length=6, max_length=72)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str) -> str:
        return validate_phone(value)


class LoginRequest(BaseModel):
    phone: str = Field(description=PHONE_DESCRIPTION)
    password: str = Field(min_length=6, max_length=72)


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class AuthResponse(BaseModel):
    user: UserRead
    tokens: TokenPair
