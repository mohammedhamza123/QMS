"""بيانات تجريبية لكل أدوار النظام."""

import asyncio
from datetime import datetime, time, timezone

from app.core.database import SessionFactory, init_database
from app.core.enums import AnnouncementKind, InstitutionCategory, UserRole
from app.core.security import hash_password
from app.features.catalog.models import ServiceType
from app.features.institutions.models import Institution, InstitutionAnnouncement
from app.features.users.models import User

DEMO_PASSWORD = "123456"


async def seed() -> None:
    await init_database()

    async with SessionFactory() as session:
        existing_admin = await session.get(User, 1)
        if existing_admin is not None:
            print("Demo data already exists.")
            return

        system_admin = User(
            full_name="مدير النظام",
            phone="0900000001",
            password_hash=hash_password(DEMO_PASSWORD),
            role=UserRole.SYSTEM_ADMIN,
        )
        session.add(system_admin)

        institutions_data = [
            {
                "name": "مركز الخدمات الحكومية — طرابلس",
                "address": "شارع الجمهورية، طرابلس",
                "description": "خدمات مواطنين ووثائق رسمية",
                "category": InstitutionCategory.GOVERNMENT,
                "opens_at": time(8, 0),
                "closes_at": time(16, 0),
                "services": [
                    ("إصدار وثائق", "إصدار شهادات ومستندات رسمية", 10),
                    ("استفسارات عامة", "استقبال استفسارات المواطنين", 5),
                    ("دفع رسوم", "سداد الرسوم والمستحقات", 8),
                ],
                "announcements": [
                    (
                        "انتظار أقل بعد الظهر",
                        "الطابور أهدأ عادةً بين 13:00 و15:00",
                        AnnouncementKind.OFFER,
                    ),
                ],
            },
            {
                "name": "بلدية طرابلس المركزية",
                "address": "ميدان الشهداء، طرابلس",
                "description": "خدمات بلدية وتراخيص",
                "category": InstitutionCategory.MUNICIPALITY,
                "opens_at": time(8, 30),
                "closes_at": time(14, 30),
                "services": [
                    ("تراخيص البناء", "إصدار وتجديد تراخيص البناء", 15),
                    ("شكاوى بلدية", "تسجيل ومتابعة الشكاوى", 7),
                ],
                "announcements": [
                    (
                        "خدمة جديدة",
                        "أُضيفت خدمة تجديد رخصة محل تجاري",
                        AnnouncementKind.NOTICE,
                    ),
                ],
            },
            {
                "name": "مصرف ليبيا المركزي — فرع طرابلس",
                "address": "شارع عمر المختار، طرابلس",
                "description": "خدمات مصرفية للمواطنين",
                "category": InstitutionCategory.BANK,
                "opens_at": time(9, 0),
                "closes_at": time(15, 0),
                "services": [
                    ("فتح حساب", "فتح حسابات جديدة للمواطنين", 20),
                    ("استبدال بطاقة", "استبدال البطاقات المصرفية", 12),
                ],
                "announcements": [],
            },
            {
                "name": "مستشفى طرابلس الطبي",
                "address": "حي الأندلس، طرابلس",
                "description": "استقبال مراجعي العيادات الخارجية",
                "category": InstitutionCategory.HOSPITAL,
                "opens_at": time(7, 0),
                "closes_at": time(19, 0),
                "services": [
                    ("عيادة عامة", "استقبال الحالات العامة", 12),
                    ("مختبر", "سحب عينات وتحاليل", 8),
                ],
                "announcements": [
                    (
                        "إغلاق مؤقت",
                        "عيادة الأسنان مغلقة اليوم للصيانة",
                        AnnouncementKind.CLOSURE,
                    ),
                ],
            },
            {
                "name": "مركز خدمة ليبيانا — طرابلس",
                "address": "شارع فشلوم، طرابلس",
                "description": "خدمات اتصالات وفواتير",
                "category": InstitutionCategory.TELECOM,
                "opens_at": time(9, 0),
                "closes_at": time(17, 0),
                "services": [
                    ("دفع فواتير", "سداد فواتير الهاتف والإنترنت", 6),
                    ("استبدال شريحة", "استبدال وإصدار شرائح جديدة", 10),
                    ("استعلامات", "استفسارات عن الباقات والخدمات", 5),
                ],
                "announcements": [
                    (
                        "عرض نهاية الأسبوع",
                        "تجديد الباقة بدون رسوم إدارية يوم الخميس",
                        AnnouncementKind.OFFER,
                    ),
                ],
            },
        ]

        primary_institution: Institution | None = None

        for index, data in enumerate(institutions_data):
            institution = Institution(
                name=data["name"],
                address=data["address"],
                description=data["description"],
                category=data["category"],
                opens_at=data["opens_at"],
                closes_at=data["closes_at"],
            )
            session.add(institution)
            await session.flush()

            if index == 0:
                primary_institution = institution

            for service_name, service_description, service_minutes in data["services"]:
                session.add(
                    ServiceType(
                        institution_id=institution.id,
                        name=service_name,
                        description=service_description,
                        default_service_minutes=service_minutes,
                    )
                )

            for title, body, kind in data["announcements"]:
                session.add(
                    InstitutionAnnouncement(
                        institution_id=institution.id,
                        title=title,
                        body=body,
                        kind=kind,
                        expires_at=datetime(2026, 12, 31, tzinfo=timezone.utc),
                    )
                )

        assert primary_institution is not None

        institution_admin = User(
            full_name="مدير المركز",
            phone="0900000002",
            password_hash=hash_password(DEMO_PASSWORD),
            role=UserRole.INSTITUTION_ADMIN,
            institution_id=primary_institution.id,
        )
        staff_member = User(
            full_name="موظف الاستقبال",
            phone="0900000003",
            password_hash=hash_password(DEMO_PASSWORD),
            role=UserRole.STAFF,
            institution_id=primary_institution.id,
        )
        citizen = User(
            full_name="مواطن تجريبي",
            phone="0900000004",
            password_hash=hash_password(DEMO_PASSWORD),
            role=UserRole.CITIZEN,
        )
        session.add_all([institution_admin, staff_member, citizen])
        await session.commit()

        print("Demo data seeded successfully.")
        print("  system_admin: 0900000001 / 123456")
        print("  institution_admin: 0900000002 / 123456")
        print("  staff: 0900000003 / 123456")
        print("  citizen: 0900000004 / 123456")


if __name__ == "__main__":
    asyncio.run(seed())
