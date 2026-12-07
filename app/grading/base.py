"""Tipos y límites comunes del módulo de calificación."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

MAX_EXPRESSION = 300     # caracteres de una expresión lógica
MAX_VARIABLES = 8        # 2^8 = 256 filas de la tabla de verdad
MAX_SET_INPUT = 1000     # caracteres de cada conjunto


class GradingError(ValueError):
    """La respuesta no se puede interpretar (sintaxis inválida, demasiado larga…)."""


@dataclass(frozen=True)
class Task:
    key: str
    text: str
    spec: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Verdict:
    ok: bool
    ratio: float          # fracción de max_score que vale la respuesta (0 a 1)
    message: str
    detail: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Grader:
    """Catálogo de retos de un laboratorio y la función que revisa sus respuestas."""

    tasks: list[Task]
    check: Callable[[Task, dict], Verdict]
