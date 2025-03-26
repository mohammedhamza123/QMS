"""تجميع كل راوترات الميزات تحت البادئة الموحّدة."""

from fastapi import APIRouter

from app.core.config import settings
from app.features.audit.router import router as audit_router
from app.features.auth.router import router as auth_router
from app.features.catalog.router import router as catalog_router
from app.features.institutions.router import router as institutions_router
from app.features.notifications.router import router as notifications_router
from app.features.queue.router import router as queue_router
from app.features.realtime.router import router as realtime_router
from app.features.reports.router import router as reports_router
from app.features.staff.router import router as staff_router
from app.features.users.router import router as users_router

api_router = APIRouter(prefix=settings.api_prefix)

api_router.include_router(auth_router)
api_router.include_router(audit_router)
api_router.include_router(users_router)
api_router.include_router(institutions_router)
api_router.include_router(catalog_router)
api_router.include_router(queue_router)
api_router.include_router(staff_router)
api_router.include_router(notifications_router)
api_router.include_router(reports_router)
api_router.include_router(realtime_router)
