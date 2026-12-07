"""Piezas comunes de los modelos: tipo de enum, JSON portable y puntajes."""
from sqlalchemy import JSON, Numeric
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import JSONB


def enum_column(e):
    # VARCHAR + CHECK: la BD rechaza valores fuera del enum, y agregar valores nuevos
    # es solo cambiar el CHECK en una migración (sin ALTER TYPE).
    return SAEnum(e, native_enum=False, length=30, create_constraint=True,
                  name=e.__name__.lower(), validate_strings=True)


# JSONB en PostgreSQL (consultable e indexable); JSON en SQLite para las pruebas.
JSONType = JSON().with_variant(JSONB(), "postgresql")

# Puntajes exactos (2 decimales); se exponen como float hacia la API.
Score = Numeric(7, 2, asdecimal=False)
