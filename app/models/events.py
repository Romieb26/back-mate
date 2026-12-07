"""Eventos de interacción y asistencias del modelo ONNX local."""
from datetime import datetime
from typing import Optional

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from ..core.database import Base
from ..core.timeutil import utcnow
from .base import JSONType, enum_column
from .enums import AssistFeature, EventType, LabKey


class Event(Base):
    __tablename__ = "events"
    __table_args__ = (
        Index("ix_events_user_type", "user_id", "event_type"),  # conteo de accesos por usuario
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    attempt_id: Mapped[Optional[int]] = mapped_column(ForeignKey("attempts.id"), nullable=True, index=True)
    lab_key: Mapped[Optional[LabKey]] = mapped_column(enum_column(LabKey), nullable=True)
    event_type: Mapped[EventType] = mapped_column(enum_column(EventType), index=True)
    payload: Mapped[dict] = mapped_column(JSONType, default=dict)
    occurred_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


class Assistance(Base):
    """Respuesta del modelo ONNX local (RF-11, ONNX-04/05).

    `context` guarda los datos matemáticos verificables que produjo el motor (operación, resultado
    esperado/obtenido, concepto); `generated_text` guarda SOLO lo que redactó el modelo. Nunca se mezclan.
    """
    __tablename__ = "assistances"
    __table_args__ = (
        CheckConstraint("latency_ms IS NULL OR latency_ms >= 0", name="latency"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    attempt_id: Mapped[Optional[int]] = mapped_column(ForeignKey("attempts.id"), nullable=True, index=True)
    source_event_id: Mapped[Optional[int]] = mapped_column(ForeignKey("events.id"), nullable=True, index=True)
    lab_key: Mapped[Optional[LabKey]] = mapped_column(enum_column(LabKey), nullable=True)
    feature: Mapped[AssistFeature] = mapped_column(enum_column(AssistFeature), index=True)
    context: Mapped[dict] = mapped_column(JSONType, default=dict)
    prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    generated_text: Mapped[str] = mapped_column(Text)
    model_name: Mapped[str] = mapped_column(String(120))
    model_version: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    latency_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    occurred_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
