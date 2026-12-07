"""Intentos, comprobación y envío."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from ..models import AttemptStatus
from .base import ORM, limit_json


class AttemptStart(BaseModel):
    assignment_id: int
    activity_id: int


class AttemptAnswer(BaseModel):
    """Respuesta del estudiante. Lógica: {"expression": "¬P ∨ Q"}. Conjuntos: {"A": "1, 2", "B": "2, 3"}."""
    answer: dict = Field(default_factory=dict)

    _a = field_validator("answer")(limit_json)


class AttemptSubmit(BaseModel):
    # Actividades con calificación automática (lógica, conjuntos): solo `answer`; el servidor califica.
    answer: Optional[dict] = None
    # Actividades sin calificación automática: el cliente reporta `score`, `errors` y `result`.
    score: Optional[float] = Field(default=None, ge=0)
    errors: int = Field(default=0, ge=0)
    result: Optional[dict] = None

    _r = field_validator("result", "answer")(limit_json)


class CheckOut(BaseModel):
    ok: bool
    message: str
    errors: int


class AttemptOut(ORM):
    id: int
    assignment_id: int
    activity_id: int
    student_id: int
    attempt_number: int
    status: AttemptStatus
    started_at: datetime
    finished_at: Optional[datetime]
    score: Optional[float]
    max_score: float
    success: Optional[bool]
    errors: int
    duration_seconds: Optional[int]
    result: Optional[dict]
    task_key: Optional[str]
    task_text: Optional[str]
