"""Métricas por estudiante, grupo y periodo."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from ..models import LabKey


class AttemptStats(BaseModel):
    attempts_total: int
    submitted: int
    in_progress: int
    avg_score_pct: Optional[float]
    success_rate_pct: Optional[float]
    total_errors: int
    total_time_seconds: int
    avg_time_seconds: Optional[float]


class LabStats(BaseModel):
    lab_key: LabKey
    attempts: int
    submitted: int
    avg_score_pct: Optional[float]


class StudentMetrics(BaseModel):
    student_id: int
    full_name: str
    stats: AttemptStats
    progress_pct: Optional[float]
    activities_completed: int
    activities_expected: int
    accesos: int
    sessions: int
    session_time_seconds: int
    last_activity_at: Optional[datetime]
    events_by_type: dict[str, int]
    interactions: int  # operaciones, ejecuciones y errores en laboratorios (con o sin práctica)
    by_lab: list[LabStats]


class StudentRow(BaseModel):
    student_id: int
    full_name: str
    stats: AttemptStats
    progress_pct: Optional[float]


class AssignmentRow(BaseModel):
    assignment_id: int
    practice_title: str
    due_date: Optional[datetime]
    completion_pct: Optional[float]
    avg_score_pct: Optional[float]


class GroupMetrics(BaseModel):
    group_id: int
    group_name: str
    students_count: int
    stats: AttemptStats
    avg_attempts_per_student: Optional[float]
    progress_pct: Optional[float]
    students: list[StudentRow]
    by_lab: list[LabStats]
    by_assignment: list[AssignmentRow]


class GroupSummary(BaseModel):
    group_id: int
    group_name: str
    teacher_id: int
    students_count: int
    stats: AttemptStats
    progress_pct: Optional[float]


class PeriodMetrics(BaseModel):
    period_id: int
    period_name: str
    groups_count: int
    students_count: int
    stats: AttemptStats
    progress_pct: Optional[float]
    groups: list[GroupSummary]
    by_lab: list[LabStats]
