"""نماذج الإخراج لميزة التقارير."""

from datetime import date

from pydantic import BaseModel


class ServiceTypeStats(BaseModel):
    service_type_id: int
    service_type_name: str
    total_tickets: int
    completed_tickets: int
    skipped_tickets: int
    cancelled_tickets: int
    average_wait_minutes: float
    skip_rate_percent: float


class InstitutionReport(BaseModel):
    institution_id: int
    institution_name: str
    report_date: date
    total_tickets: int
    completed_tickets: int
    skipped_tickets: int
    average_wait_minutes: float
    skip_rate_percent: float
    waiting_tickets: int = 0
    serving_tickets: int = 0
    service_types: list[ServiceTypeStats]


class InstitutionSummary(BaseModel):
    institution_id: int
    institution_name: str
    total_tickets: int
    completed_tickets: int
    average_wait_minutes: float
    skip_rate_percent: float


class SystemReport(BaseModel):
    report_date: date
    total_institutions: int
    active_institutions: int
    total_tickets: int
    completed_tickets: int
    skipped_tickets: int
    average_wait_minutes: float
    skip_rate_percent: float
    institutions: list[InstitutionSummary]
