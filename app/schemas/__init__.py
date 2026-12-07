"""Esquemas Pydantic (entrada y salida de la API), organizados por dominio y reexportados aquí."""
from .academic import (
    GroupCreate,
    GroupOut,
    GroupUpdate,
    PeriodCreate,
    PeriodOut,
    PeriodUpdate,
    StudentIds,
    SubjectCreate,
    SubjectOut,
    SubjectUpdate,
)
from .assistances import AssistanceIn, AssistanceOut
from .attempts import AttemptAnswer, AttemptOut, AttemptStart, AttemptSubmit, CheckOut
from .auth import LoginIn, TokenOut
from .base import ORM
from .events import EventBatchIn, EventIn, EventOut
from .metrics import (
    AssignmentRow,
    AttemptStats,
    GroupMetrics,
    GroupSummary,
    LabStats,
    PeriodMetrics,
    StudentMetrics,
    StudentRow,
)
from .practices import (
    ActivityIn,
    ActivityOut,
    AssignmentCreate,
    AssignmentOut,
    PracticeCreate,
    PracticeOut,
    PracticeUpdate,
)
from .settings import SettingsOut, SettingsUpdate
from .users import UserCreate, UserOut, UserUpdate

__all__ = [
    "ActivityIn",
    "ActivityOut",
    "AssignmentCreate",
    "AssignmentOut",
    "AssignmentRow",
    "AssistanceIn",
    "AssistanceOut",
    "AttemptAnswer",
    "AttemptOut",
    "AttemptStart",
    "AttemptStats",
    "AttemptSubmit",
    "CheckOut",
    "EventBatchIn",
    "EventIn",
    "EventOut",
    "GroupCreate",
    "GroupMetrics",
    "GroupOut",
    "GroupSummary",
    "GroupUpdate",
    "LabStats",
    "LoginIn",
    "ORM",
    "PeriodCreate",
    "PeriodMetrics",
    "PeriodOut",
    "PeriodUpdate",
    "PracticeCreate",
    "PracticeOut",
    "PracticeUpdate",
    "SettingsOut",
    "SettingsUpdate",
    "StudentIds",
    "StudentMetrics",
    "StudentRow",
    "SubjectCreate",
    "SubjectOut",
    "SubjectUpdate",
    "TokenOut",
    "UserCreate",
    "UserOut",
    "UserUpdate",
]
