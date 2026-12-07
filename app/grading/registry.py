"""Registro: qué laboratorio usa qué catálogo y cómo se asigna y califica un reto."""
from __future__ import annotations

from typing import Optional

from ..models import LabKey
from .base import Grader, Task, Verdict
from .labs import boolean, counting, functions, graphs, logic, recurrences, relations, sets, trees

GRADERS: dict[LabKey, Grader] = {
    LabKey.logica: logic.GRADER,
    LabKey.conjuntos: sets.GRADER,
    LabKey.relaciones: relations.GRADER,
    LabKey.funciones: functions.GRADER,
    LabKey.grafos: graphs.GRADER,
    LabKey.arboles: trees.GRADER,
    LabKey.conteo: counting.GRADER,
    LabKey.recurrencias: recurrences.GRADER,
    LabKey.booleana: boolean.GRADER,
}
_BY_KEY = {t.key: (lab, t) for lab, g in GRADERS.items() for t in g.tasks}


CHECKER_VERSION = "server-v1"


def is_graded(lab: LabKey) -> bool:
    return lab in GRADERS


def pick_task(lab: LabKey, activity_id: int, attempt_number: int) -> Optional[Task]:
    """Reto del intento: rota con cada intento (misma regla que usaba el front)."""
    g = GRADERS.get(lab)
    if g is None:
        return None
    return g.tasks[(attempt_number - 1 + activity_id) % len(g.tasks)]


def get_task(key: Optional[str]) -> Optional[Task]:
    return _BY_KEY[key][1] if key in _BY_KEY else None


def grade(task_key: str, answer: dict) -> Verdict:
    lab, task = _BY_KEY[task_key]
    return GRADERS[lab].check(task, answer or {})
