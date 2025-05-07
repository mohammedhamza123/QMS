"""مسارات المؤسسات وحسابات منتسبيها."""

from fastapi import APIRouter, BackgroundTasks, Depends, File, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import (
    ensure_same_institution,
    get_current_user,
    require_roles,
)
from app.core.enums import InstitutionCategory, UserRole
from app.core.pagination import Page, PaginationParams, pagination_params
from app.features.audit import services as audit_services
from app.features.notifications import services as notifications_services
from app.features.institutions import services as institutions_services
from app.features.institutions.schemas import (
    AnnouncementCreate,
    AnnouncementUpdate,
    InstitutionAnnouncementRead,
    InstitutionCreate,
    InstitutionDetailRead,
    InstitutionDirectoryItem,
    InstitutionRead,
    InstitutionUpdate,
    InstitutionWithAdmin,
    LogoUploadRead,
    WorkingHoursUpdate,
)
from app.features.staff import services as staff_services
from app.features.staff.schemas import StaffAssignmentRead, StaffAssignmentUpdate
from app.features.users import services as users_services
from app.features.users.models import User
from app.features.users.schemas import StaffCreate, StaffUpdate, UserRead

router = APIRouter(prefix="/institutions", tags=["المؤسسات"])

manage_institutions = require_roles(UserRole.SYSTEM_ADMIN)
manage_members = require_roles(UserRole.SYSTEM_ADMIN, UserRole.INSTITUTION_ADMIN)
manage_hours = require_roles(UserRole.SYSTEM_ADMIN, UserRole.INSTITUTION_ADMIN)


@router.get(
    "/directory",
    response_model=Page[InstitutionDirectoryItem],
    summary="دليل المؤسسات مع حالة الطابور",
)
async def list_directory(
    search: str | None = Query(default=None, description="بحث باسم المؤسسة"),
    category: InstitutionCategory | None = Query(default=None, description="تصفية حسب التصنيف"),
    params: PaginationParams = Depends(pagination_params),
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Page[InstitutionDirectoryItem]:
    items, total = await institutions_services.list_directory(
        session,
        params,
        search=search,
        category=category,
        active_only=current_user.role is not UserRole.SYSTEM_ADMIN,
    )
    return Page.create(items, total, params)


@router.get("", response_model=Page[InstitutionRead], summary="قائمة المؤسسات المتاحة")
async def list_institutions(
    search: str | None = Query(default=None, description="بحث باسم المؤسسة"),
    params: PaginationParams = Depends(pagination_params),
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Page[InstitutionRead]:
    institutions, total = await institutions_services.list_institutions(
        session, params, search=search, active_only=current_user.role is not UserRole.SYSTEM_ADMIN
    )
    return Page.create(
        [InstitutionRead.model_validate(item) for item in institutions], total, params
    )


@router.post(
    "/logos",
    response_model=LogoUploadRead,
    status_code=status.HTTP_201_CREATED,
    summary="رفع شعار مؤسسة",
    dependencies=[Depends(manage_institutions)],
)
async def upload_institution_logo(
    file: UploadFile = File(...),
    _: User = Depends(manage_institutions),
) -> LogoUploadRead:
    content = await file.read()
    logo_url = await institutions_services.save_institution_logo(
        content, file.content_type
    )
    return LogoUploadRead(logo_url=logo_url)


@router.get(
    "/{institution_id}/detail",
    response_model=InstitutionDetailRead,
    summary="تفاصيل المؤسسة مع الإعلانات",
)
async def get_institution_detail(
    institution_id: int,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> InstitutionDetailRead:
    return await institutions_services.get_institution_detail(session, institution_id)


@router.get("/{institution_id}", response_model=InstitutionRead, summary="تفاصيل مؤسسة")
async def get_institution(
    institution_id: int,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> InstitutionRead:
    institution = await institutions_services.get_by_id(session, institution_id)
    return InstitutionRead.model_validate(institution)


@router.post(
    "",
    response_model=InstitutionWithAdmin,
    status_code=status.HTTP_201_CREATED,
    summary="إنشاء مؤسسة وحساب مديرها",
    dependencies=[Depends(manage_institutions)],
)
async def create_institution(
    payload: InstitutionCreate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_institutions),
) -> InstitutionWithAdmin:
    institution, admin, generated_password = await institutions_services.create_institution(
        session, payload
    )
    await audit_services.record(
        session,
        actor=current_user,
        action=audit_services.ACTION_INSTITUTION_CREATED,
        summary=audit_services.created_summary(institution.name, admin.full_name),
        institution_id=institution.id,
    )
    return InstitutionWithAdmin(
        institution=InstitutionRead.model_validate(institution),
        admin=UserRead.model_validate(admin),
        generated_password=generated_password,
    )


@router.patch(
    "/{institution_id}/hours",
    response_model=InstitutionRead,
    summary="تحديد وقت عمل المؤسسة",
)
async def update_working_hours(
    institution_id: int,
    payload: WorkingHoursUpdate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_hours),
) -> InstitutionRead:
    ensure_same_institution(current_user, institution_id)
    institution = await institutions_services.update_working_hours(
        session, institution_id, payload
    )
    await audit_services.record(
        session,
        actor=current_user,
        action=audit_services.ACTION_INSTITUTION_UPDATED,
        summary=f"عُدّل وقت عمل مؤسسة {institution.name}",
        institution_id=institution.id,
    )
    return InstitutionRead.model_validate(institution)


@router.patch(
    "/{institution_id}",
    response_model=InstitutionRead,
    summary="تعديل بيانات مؤسسة",
    dependencies=[Depends(manage_institutions)],
)
async def update_institution(
    institution_id: int,
    payload: InstitutionUpdate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_institutions),
) -> InstitutionRead:
    current = await institutions_services.get_by_id(session, institution_id)
    was_active = current.is_active
    institution = await institutions_services.update_institution(
        session, institution_id, payload
    )
    action, summary = audit_services.updated_summary(
        institution.name, was_active, institution.is_active
    )
    await audit_services.record(
        session,
        actor=current_user,
        action=action,
        summary=summary,
        institution_id=institution.id,
    )
    return InstitutionRead.model_validate(institution)


@router.delete(
    "/{institution_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="حذف مؤسسة",
    dependencies=[Depends(manage_institutions)],
)
async def delete_institution(
    institution_id: int,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_institutions),
) -> None:
    institution = await institutions_services.get_by_id(session, institution_id)
    institution_name = institution.name
    await institutions_services.delete_institution(session, institution_id)
    await audit_services.record(
        session,
        actor=current_user,
        action=audit_services.ACTION_INSTITUTION_DELETED,
        summary=audit_services.deleted_summary(institution_name),
        institution_id=institution_id,
    )


@router.get(
    "/{institution_id}/members",
    response_model=Page[UserRead],
    summary="قائمة موظفي المؤسسة",
)
async def list_members(
    institution_id: int,
    params: PaginationParams = Depends(pagination_params),
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_members),
) -> Page[UserRead]:
    ensure_same_institution(current_user, institution_id)
    members, total = await users_services.list_institution_members(
        session, institution_id, params
    )
    return Page.create([UserRead.model_validate(item) for item in members], total, params)


@router.post(
    "/{institution_id}/members",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="إنشاء حساب موظف",
)
async def create_member(
    institution_id: int,
    payload: StaffCreate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_members),
) -> UserRead:
    ensure_same_institution(current_user, institution_id)
    await institutions_services.get_by_id(session, institution_id)
    member = await users_services.create_institution_member(
        session, institution_id, payload
    )
    return UserRead.model_validate(member)


@router.patch(
    "/{institution_id}/members/{member_id}",
    response_model=UserRead,
    summary="تعديل حساب موظف",
)
async def update_member(
    institution_id: int,
    member_id: int,
    payload: StaffUpdate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_members),
) -> UserRead:
    ensure_same_institution(current_user, institution_id)
    member = await users_services.update_institution_member(
        session, institution_id, member_id, payload
    )
    return UserRead.model_validate(member)


@router.delete(
    "/{institution_id}/members/{member_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="حذف حساب موظف",
)
async def delete_member(
    institution_id: int,
    member_id: int,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_members),
) -> None:
    ensure_same_institution(current_user, institution_id)
    await users_services.delete_institution_member(session, institution_id, member_id)


@router.get(
    "/{institution_id}/members/{member_id}/assignments",
    response_model=StaffAssignmentRead,
    summary="الطوابير المعيّنة لموظف",
)
async def list_member_assignments(
    institution_id: int,
    member_id: int,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_members),
) -> StaffAssignmentRead:
    ensure_same_institution(current_user, institution_id)
    service_type_ids = await staff_services.list_assigned_service_ids(
        session, institution_id, member_id
    )
    return StaffAssignmentRead(service_type_ids=service_type_ids)


@router.put(
    "/{institution_id}/members/{member_id}/assignments",
    response_model=StaffAssignmentRead,
    summary="تعيين طوابير الموظف",
)
async def replace_member_assignments(
    institution_id: int,
    member_id: int,
    payload: StaffAssignmentUpdate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_members),
) -> StaffAssignmentRead:
    ensure_same_institution(current_user, institution_id)
    service_type_ids = await staff_services.replace_assignments(
        session, institution_id, member_id, payload.service_type_ids
    )
    return StaffAssignmentRead(service_type_ids=service_type_ids)


@router.get(
    "/{institution_id}/announcements",
    response_model=list[InstitutionAnnouncementRead],
    summary="كل إعلانات المؤسسة",
)
async def list_announcements(
    institution_id: int,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_members),
) -> list[InstitutionAnnouncementRead]:
    ensure_same_institution(current_user, institution_id)
    announcements = await institutions_services.list_announcements(session, institution_id)
    return [InstitutionAnnouncementRead.model_validate(item) for item in announcements]


@router.post(
    "/{institution_id}/announcements",
    response_model=InstitutionAnnouncementRead,
    status_code=status.HTTP_201_CREATED,
    summary="إنشاء إعلان",
)
async def create_announcement(
    institution_id: int,
    payload: AnnouncementCreate,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_members),
) -> InstitutionAnnouncementRead:
    ensure_same_institution(current_user, institution_id)
    announcement = await institutions_services.create_announcement(
        session, institution_id, payload
    )
    background_tasks.add_task(
        notifications_services.notify_institution_announcement,
        institution_id,
        announcement.title,
        announcement.body,
        str(announcement.kind),
        announcement.is_active,
        announcement.starts_at,
    )
    return InstitutionAnnouncementRead.model_validate(announcement)


@router.patch(
    "/{institution_id}/announcements/{announcement_id}",
    response_model=InstitutionAnnouncementRead,
    summary="تعديل إعلان",
)
async def update_announcement(
    institution_id: int,
    announcement_id: int,
    payload: AnnouncementUpdate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_members),
) -> InstitutionAnnouncementRead:
    ensure_same_institution(current_user, institution_id)
    announcement = await institutions_services.update_announcement(
        session, institution_id, announcement_id, payload
    )
    return InstitutionAnnouncementRead.model_validate(announcement)


@router.delete(
    "/{institution_id}/announcements/{announcement_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="حذف إعلان",
)
async def delete_announcement(
    institution_id: int,
    announcement_id: int,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(manage_members),
) -> None:
    ensure_same_institution(current_user, institution_id)
    await institutions_services.delete_announcement(
        session, institution_id, announcement_id
    )
