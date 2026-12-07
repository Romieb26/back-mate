"""Configuración general del sistema."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class SettingsOut(BaseModel):
    pass_ratio: float = Field(description="Fracción del puntaje máximo para aprobar (0.6 = 60 %)")
    default_pass_ratio: float = Field(description="Valor por defecto del servidor (PASS_RATIO del .env)")
    updated_at: Optional[datetime] = Field(description="Última modificación; nulo si nunca se ha cambiado")


class SettingsUpdate(BaseModel):
    pass_ratio: float = Field(gt=0, le=1, description="Entre 0 (sin incluir) y 1")
