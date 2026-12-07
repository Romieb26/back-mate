"""Eventos de interacción."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from ..models import EventType, LabKey
from .base import ORM, limit_json


class EventIn(BaseModel):
    event_type: EventType
    lab_key: Optional[LabKey] = None
    attempt_id: Optional[int] = None
    payload: dict = Field(default_factory=dict)
    occurred_at: Optional[datetime] = None

    _p = field_validator("payload")(limit_json)


class EventBatchIn(BaseModel):
    events: list[EventIn] = Field(min_length=1, max_length=500)


class EventOut(ORM):
    id: int
    user_id: int
    attempt_id: Optional[int]
    lab_key: Optional[LabKey]
    event_type: EventType
    payload: dict
    occurred_at: Optional[datetime]
    created_at: datetime
