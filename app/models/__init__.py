"""Modelos SQLAlchemy, organizados por dominio. Se reexportan aquí para poder usar `from app import models`
y para que Alembic registre todas las tablas en `Base.metadata`."""
from ..core.timeutil import as_utc, utcnow
from .academic import Group, Period, Subject, group_students
from .attempts import Attempt
from .base import JSONType, Score, enum_column
from .enums import AssistFeature, AttemptStatus, EventType, LabKey, Role
from .events import Assistance, Event
from .practices import Activity, Practice, PracticeAssignment
from .settings import SystemSettings
from .users import User

__all__ = [
    "Activity", "AssistFeature", "Assistance", "Attempt", "AttemptStatus", "Event", "EventType", "Group", "JSONType",
    "LabKey", "Period", "Practice", "PracticeAssignment", "Role", "Score", "Subject", "SystemSettings", "User", "as_utc",
    "enum_column", "group_students", "utcnow",
]
