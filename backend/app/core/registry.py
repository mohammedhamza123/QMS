"""استيراد كل نماذج الجداول في مكان واحد ليعرفها SQLAlchemy قبل إنشاء المخطط."""

from app.features.audit.models import AuditLog
from app.features.catalog.models import ServiceType
from app.features.institutions.models import Institution, InstitutionAnnouncement
from app.features.notifications.models import Device, NotificationLog
from app.features.queue.models import Ticket
from app.features.staff.models import StaffAssignment
from app.features.users.models import User

__all__ = [
    "AuditLog",
    "Device",
    "Institution",
    "InstitutionAnnouncement",
    "NotificationLog",
    "ServiceType",
    "StaffAssignment",
    "Ticket",
    "User",
]
