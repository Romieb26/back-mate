"""Teoría de conjuntos: retos de cardinalidades, intersección y unión."""
from __future__ import annotations

from ..base import Grader, GradingError, Task, Verdict
from ..parsing import parse_set

SET_TASKS = [
    Task("conjuntos.interseccion_2", "Define A con 4 elementos y B con 3 elementos tales que A ∩ B tenga exactamente 2 elementos.",
         {"a": 4, "b": 3, "i": 2}),
    Task("conjuntos.disjuntos", "Define dos conjuntos A y B con 3 elementos cada uno que sean disjuntos (A ∩ B = ∅).",
         {"a": 3, "b": 3, "i": 0}),
    Task("conjuntos.subconjunto", "Define A con 5 elementos y B con 2 elementos tales que B ⊆ A.",
         {"a": 5, "b": 2, "i": 2}),
    Task("conjuntos.union_7", "Define A y B con 4 elementos cada uno tales que A ∪ B tenga exactamente 7 elementos.",
         {"a": 4, "b": 4, "u": 7}),
]


def check_sets(task: Task, answer: dict) -> Verdict:
    try:
        A, B = parse_set(answer.get("A")), parse_set(answer.get("B"))
    except GradingError as e:
        return Verdict(False, 0, str(e))
    inter = [x for x in A if x in B]
    got = {"a": len(A), "b": len(B), "i": len(inter), "u": len(set(A) | set(B))}
    if any(got[k] != v for k, v in task.spec.items()):
        return Verdict(False, 0, f"Aún no cumple: |A|={got['a']}, |B|={got['b']}, "
                                 f"|A∩B|={got['i']}, |A∪B|={got['u']}.", {"got": got})
    return Verdict(True, 1, "¡Correcto! Los conjuntos cumplen las condiciones.", {"got": got})


GRADER = Grader(SET_TASKS, check_sets)
