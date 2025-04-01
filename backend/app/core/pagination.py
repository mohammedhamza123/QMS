"""ترقيم صفحات موحّد لكل المسارات التي ترجع قوائم."""

from dataclasses import dataclass
from math import ceil
from typing import Generic, Sequence, TypeVar

from fastapi import Query
from pydantic import BaseModel

from app.core.config import settings

ItemType = TypeVar("ItemType")


@dataclass(frozen=True)
class PaginationParams:
    page: int
    page_size: int

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


def pagination_params(
    page: int = Query(1, ge=1, description="رقم الصفحة"),
    page_size: int = Query(
        settings.default_page_size,
        ge=1,
        le=settings.max_page_size,
        description="عدد العناصر في الصفحة",
    ),
) -> PaginationParams:
    return PaginationParams(page=page, page_size=page_size)


class Page(BaseModel, Generic[ItemType]):
    items: list[ItemType]
    total: int
    page: int
    page_size: int
    pages: int

    @classmethod
    def create(
        cls, items: Sequence[ItemType], total: int, params: PaginationParams
    ) -> "Page[ItemType]":
        return cls(
            items=list(items),
            total=total,
            page=params.page,
            page_size=params.page_size,
            pages=ceil(total / params.page_size) if params.page_size else 0,
        )
