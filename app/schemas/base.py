"""Piezas comunes de los esquemas."""
import json

from pydantic import BaseModel, ConfigDict


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


def check_password(v: str) -> str:
    if len(v.encode()) > 72:
        raise ValueError("La contraseña no puede exceder 72 bytes")
    return v


def limit_json(v):
    if v is not None and len(json.dumps(v)) > 10_000:
        raise ValueError("El contenido JSON excede 10 KB")
    return v
