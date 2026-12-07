"""Intentos del estudiante sobre una actividad."""
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Index, Integer, String, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..core.database import Base
from ..core.timeutil import utcnow
from .base import JSONType, Score, enum_column
from .enums import AttemptStatus
from .practices import Activity, PracticeAssignment


class Attempt(Base):
    __tablename__ = "attempts"
    __table_args__ = (
        UniqueConstraint("assignment_id", "activity_id", "student_id", "attempt_number"),
        Index("ix_attempts_student_assignment", "student_id", "assignment_id"),
        Index("ix_attempts_activity_id", "activity_id"),
        # a lo más un intento "en_progreso" por estudiante y actividad, aun con peticiones simultáneas
        Index("uq_attempts_one_open", "assignment_id", "activity_id", "student_id", unique=True,
              postgresql_where=text("status = 'en_progreso'"),
              sqlite_where=text("status = 'en_progreso'")),
        CheckConstraint("attempt_number >= 1", name="number"),
        CheckConstraint("max_score > 0", name="max_score"),
        CheckConstraint("score IS NULL OR (score >= 0 AND score <= max_score)", name="score"),
        CheckConstraint("errors >= 0", name="errors"),
        CheckConstraint("duration_seconds IS NULL OR duration_seconds >= 0", name="duration"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    assignment_id: Mapped[int] = mapped_column(ForeignKey("practice_assignments.id"))
    activity_id: Mapped[int] = mapped_column(ForeignKey("activities.id"))
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    attempt_number: Mapped[int] = mapped_column(Integer)
    status: Mapped[AttemptStatus] = mapped_column(enum_column(AttemptStatus), default=AttemptStatus.en_progreso)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    score: Mapped[Optional[float]] = mapped_column(Score, nullable=True)
    max_score: Mapped[float] = mapped_column(Score)
    success: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    errors: Mapped[int] = mapped_column(Integer, default=0)
    duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    result: Mapped[Optional[dict]] = mapped_column(JSONType, nullable=True)
    # reto asignado por el servidor (app/grading/); nulo en laboratorios sin calificación automática
    task_key: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)

    @property
    def task_text(self) -> Optional[str]:
        from ..grading import get_task  # import local: grading importa models
        task = get_task(self.task_key)
        return task.text if task else None

    assignment: Mapped[PracticeAssignment] = relationship()
    activity: Mapped[Activity] = relationship()
