"""Prácticas, actividades y asignaciones."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from ..models import LabKey
from .base import ORM


class ActivityIn(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    lab_key: LabKey
    max_score: float = Field(default=10.0, gt=0, le=1000)


class ActivityOut(ORM):
    id: int
    title: str
    lab_key: LabKey
    max_score: float
    position: int


class PracticeCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: Optional[str] = Field(default=None, max_length=5000)
    activities: list[ActivityIn] = Field(min_length=1, max_length=50)


class PracticeUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=200)
    description: Optional[str] = Field(default=None, max_length=5000)
    is_active: Optional[bool] = None


class PracticeOut(ORM):
    id: int
    title: str
    description: Optional[str]
    created_by: int
    is_active: bool
    created_at: datetime
    activities: list[ActivityOut]


class AssignmentCreate(BaseModel):
    group_id: int
    due_date: Optional[datetime] = None
    max_attempts: int = Field(default=3, ge=1, le=20)


class AssignmentOut(ORM):
    id: int
    practice_id: int
    group_id: int
    period_id: int
    due_date: Optional[datetime]
    max_attempts: int
    practice: PracticeOut
