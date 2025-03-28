"""تهيئة قاعدة البيانات غير المتزامنة وجلسة الطلب."""

from collections.abc import AsyncGenerator
from datetime import datetime, timezone

from sqlalchemy import DateTime, event, text
from sqlalchemy.ext.asyncio import (
    AsyncAttrs,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.core.config import settings


class Base(AsyncAttrs, DeclarativeBase):
    """الصنف الأساسي لكل جداول النظام."""


class TimestampMixin:
    """أعمدة زمنية موحّدة تُضاف لكل جدول يحتاج تتبّع الإنشاء والتعديل."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


engine = create_async_engine(
    settings.database_url,
    echo=False,
    future=True,
    pool_pre_ping=True,
)


@event.listens_for(engine.sync_engine, "connect")
def _configure_sqlite(dbapi_connection, _connection_record) -> None:
    """SQLite يعطّل المفاتيح الأجنبية افتراضياً، لذا نفعّلها لكل اتصال جديد."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


SessionFactory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """اعتمادية FastAPI التي تمنح جلسة قاعدة بيانات لكل طلب."""
    async with SessionFactory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


async def _migrate_schema(connection) -> None:
    """ترقية مخطط SQLite للجداول الموجودة دون فقدان البيانات."""

    def run_migrations(sync_connection) -> None:
        institution_columns = {
            row[1]
            for row in sync_connection.execute(text("PRAGMA table_info(institutions)")).fetchall()
        }
        if "category" not in institution_columns:
            sync_connection.execute(
                text(
                    "ALTER TABLE institutions "
                    "ADD COLUMN category VARCHAR(20) NOT NULL DEFAULT 'government'"
                )
            )
        _add_column(sync_connection, "institutions", "logo_url", "VARCHAR(500)")
        _add_column(sync_connection, "institutions", "accent_color", "VARCHAR(7)")
        _add_column(
            sync_connection,
            "service_types",
            "queue_state",
            "VARCHAR(20) NOT NULL DEFAULT 'open'",
        )
        _add_column(sync_connection, "service_types", "capacity", "INTEGER")
        sync_connection.execute(
            text(
                "UPDATE service_types SET queue_state = 'closed' "
                "WHERE is_active = 0 AND queue_state = 'open'"
            )
        )
        _add_column(sync_connection, "institution_announcements", "starts_at", "DATETIME")
        _add_column(
            sync_connection,
            "institution_announcements",
            "is_pinned",
            "BOOLEAN NOT NULL DEFAULT 0",
        )

    await connection.run_sync(run_migrations)


def _add_column(sync_connection, table: str, name: str, definition: str) -> None:
    columns = {
        row[1]
        for row in sync_connection.execute(text(f"PRAGMA table_info({table})")).fetchall()
    }
    if name in columns:
        return
    sync_connection.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {definition}"))


async def init_database() -> None:
    """إنشاء الجداول عند الإقلاع إن لم تكن موجودة."""
    from app.core import registry  # noqa: F401  تسجيل كل النماذج قبل إنشاء الجداول

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
        await _migrate_schema(connection)
