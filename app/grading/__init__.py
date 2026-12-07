"""Calificación en el servidor (protocolo, sección 9: lo verificable queda bajo control del sistema).

El cliente envía la RESPUESTA (una expresión, dos conjuntos) y aquí se decide si es correcta y
cuántos puntos vale. El cliente nunca manda el puntaje de una actividad calificada.

Los 9 laboratorios tienen retos. Cada uno tiene un catálogo de retos (Task) y una función `check`
que recibe la respuesta y devuelve un Verdict. Para agregar retos, añádelos al catálogo del laboratorio.

Organización:
    base.py      Task, Verdict, Grader, GradingError y límites de entrada.
    parsing.py   lectura de entradas comunes (listas, formato de números).
    labs/        un módulo por laboratorio con su catálogo de retos y su función `check`.
    registry.py  qué laboratorio usa qué catálogo; asignación y calificación de retos.
"""
from .base import MAX_EXPRESSION, MAX_SET_INPUT, MAX_VARIABLES, Grader, GradingError, Task, Verdict
from .labs.logic import equivalent, parse_logic
from .registry import CHECKER_VERSION, GRADERS, get_task, grade, is_graded, pick_task

__all__ = [
    "CHECKER_VERSION", "GRADERS", "MAX_EXPRESSION", "MAX_SET_INPUT", "MAX_VARIABLES", "Grader", "GradingError",
    "Task", "Verdict", "equivalent", "get_task", "grade", "is_graded", "parse_logic", "pick_task",
]
