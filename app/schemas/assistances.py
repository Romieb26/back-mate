"""Asistencias del modelo ONNX local."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from ..models import AssistFeature, LabKey
from .base import ORM, limit_json


class AssistanceIn(BaseModel):
    feature: AssistFeature
    lab_key: Optional[LabKey] = None
    attempt_id: Optional[int] = None
    source_event_id: Optional[int] = Field(default=None, description="Evento que originó la consulta (ONNX-04)")
    context: dict = Field(default_factory=dict,
                          description="Datos matemáticos verificables del motor (no texto del modelo)")
    prompt: Optional[str] = Field(default=None, max_length=4000)
    generated_text: str = Field(min_length=1, max_length=8000, description="Texto producido por el modelo")
    model_name: str = Field(min_length=1, max_length=120)
    model_version: Optional[str] = Field(default=None, max_length=60)
    latency_ms: Optional[int] = Field(default=None, ge=0)
    occurred_at: Optional[datetime] = None

    _c = field_validator("context")(limit_json)


class AssistanceOut(ORM):
    id: int
    user_id: int
    attempt_id: Optional[int]
    source_event_id: Optional[int]
    lab_key: Optional[LabKey]
    feature: AssistFeature
    context: dict
    prompt: Optional[str]
    generated_text: str
    model_name: str
    model_version: Optional[str]
    latency_ms: Optional[int]
    occurred_at: Optional[datetime]
    created_at: datetime
