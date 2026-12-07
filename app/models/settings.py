"""Configuración general del sistema que el administrador puede cambiar sin tocar el .env."""
from datetime import datetime
from typing import Optional

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column

from ..core.database import Base
from ..core.timeutil import utcnow


class SystemSettings(Base):
    """Una sola fila (id = 1). Si no existe, se usan los valores por defecto del .env."""

    __tablename__ = "system_settings"
    __table_args__ = (
        CheckConstraint("id = 1", name="single_row"),
        CheckConstraint("pass_ratio > 0 AND pass_ratio <= 1", name="pass_ratio"),
    )
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    # fracción del puntaje máximo para considerar un intento exitoso (0.6 = 60 %)
    pass_ratio: Mapped[float] = mapped_column(Numeric(4, 3, asdecimal=False))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_by: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)
