"""مسارات المصادقة."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.features.auth import services as auth_services
from app.features.auth.schemas import (
    AuthResponse,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenPair,
)

router = APIRouter(prefix="/auth", tags=["المصادقة"])


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="إنشاء حساب مواطن جديد",
)
async def register(
    payload: RegisterRequest, session: AsyncSession = Depends(get_db)
) -> AuthResponse:
    return await auth_services.register_citizen(session, payload)


@router.post("/login", response_model=AuthResponse, summary="تسجيل الدخول")
async def login(
    payload: LoginRequest, session: AsyncSession = Depends(get_db)
) -> AuthResponse:
    return await auth_services.login(session, payload)


@router.post("/refresh", response_model=TokenPair, summary="تحديث رمز الوصول")
async def refresh(
    payload: RefreshRequest, session: AsyncSession = Depends(get_db)
) -> TokenPair:
    return await auth_services.refresh_tokens(session, payload.refresh_token)
