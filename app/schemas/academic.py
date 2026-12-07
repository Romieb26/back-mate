"""Asignaturas, periodos y grupos."""
from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, model_validator

from .base import ORM


class SubjectCreate(BaseModel):
    code: str = Field(min_length=1, max_length=30)
    name: str = Field(min_length=2, max_length=200)


class SubjectUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=200)
    is_active: Optional[bool] = None


class SubjectOut(ORM):
    id: int
    code: str
    name: str
    is_active: bool


class PeriodCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    year: int = Field(ge=2000, le=2100)
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def _dates(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date debe ser posterior a start_date")
        return self


class PeriodUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_active: Optional[bool] = None


class PeriodOut(ORM):
    id: int
    name: str
    year: int
    start_date: date
    end_date: date
    is_active: bool


class GroupCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    subject_id: int
    period_id: int
    cuatrimestre: int = Field(ge=1, le=12)
    teacher_id: int


class GroupUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    cuatrimestre: Optional[int] = Field(default=None, ge=1, le=12)
    teacher_id: Optional[int] = None
    is_active: Optional[bool] = None


class GroupOut(ORM):
    id: int
    name: str
    subject_id: int
    period_id: int
    cuatrimestre: int
    teacher_id: int
    is_active: bool


class StudentIds(BaseModel):
    student_ids: list[int] = Field(min_length=1, max_length=500)
