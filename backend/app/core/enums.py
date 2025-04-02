"""التعدادات المشتركة بين ميزات النظام."""

from enum import StrEnum


class UserRole(StrEnum):
    """أدوار المستخدمين في النظام."""

    CITIZEN = "citizen"
    STAFF = "staff"
    INSTITUTION_ADMIN = "institution_admin"
    SYSTEM_ADMIN = "system_admin"


class TicketStatus(StrEnum):
    """حالات التذكرة داخل الطابور."""

    WAITING = "waiting"
    CALLED = "called"
    SERVING = "serving"
    DONE = "done"
    SKIPPED = "skipped"
    CANCELLED = "cancelled"


ACTIVE_TICKET_STATUSES: frozenset[TicketStatus] = frozenset(
    {TicketStatus.WAITING, TicketStatus.CALLED, TicketStatus.SERVING}
)


class InstitutionCategory(StrEnum):
    """تصنيف المؤسسة في دليل الخدمات."""

    MUNICIPALITY = "municipality"
    BANK = "bank"
    HOSPITAL = "hospital"
    TELECOM = "telecom"
    GOVERNMENT = "government"


class QueueLoadLevel(StrEnum):
    """مستوى ازدحام الطابور."""

    CALM = "calm"
    MODERATE = "moderate"
    BUSY = "busy"


class ServiceQueueState(StrEnum):
    """قبول الطابور لتذاكر جديدة."""

    OPEN = "open"
    PAUSED = "paused"
    CLOSED = "closed"


class AnnouncementKind(StrEnum):
    """نوع الإعلان أو العرض."""

    OFFER = "offer"
    NOTICE = "notice"
    CLOSURE = "closure"


class DevicePlatform(StrEnum):
    """منصة الجهاز المسجَّل لاستقبال الإشعارات."""

    ANDROID = "android"
    IOS = "ios"
    WEB = "web"
