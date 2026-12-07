"""Relaciones: propiedades (reflexiva, simétrica, antisimétrica, transitiva) y retos."""
from __future__ import annotations

import re

from ..base import MAX_SET_INPUT, Grader, GradingError, Task, Verdict
from ..parsing import parse_set

_PAIR_RE = re.compile(r"\(\s*([^,()]+?)\s*,\s*([^,()]+?)\s*\)")


def parse_pairs(text) -> list[tuple[str, str]]:
    text = str(text or "")
    if len(text) > MAX_SET_INPUT:
        raise GradingError(f"La relación admite hasta {MAX_SET_INPUT} caracteres.")
    if re.sub(r"[\s,;]", "", _PAIR_RE.sub("", text)):
        raise GradingError("Usa pares ordenados con el formato (a,b), separados por comas.")
    out = []
    for a, b in _PAIR_RE.findall(text):
        pair = (a.strip(), b.strip())
        if pair not in out:
            out.append(pair)
    return out


def relation_props(A: list[str], R: list[tuple[str, str]]) -> dict:
    S = set(R)
    reflexive = all((a, a) in S for a in A)
    symmetric = all((b, a) in S for a, b in S)
    antisymmetric = not any(a != b and (b, a) in S for a, b in S)
    transitive = all((a, c) in S for a, b in S for b2, c in S if b == b2)
    classes = set()
    if reflexive and symmetric and transitive:
        classes = {frozenset(y for y in A if (x, y) in S) for x in A}
    return {"reflexiva": reflexive, "simetrica": symmetric, "antisimetrica": antisymmetric,
            "transitiva": transitive, "clases": len(classes)}


REL_TASKS = [
    Task("relaciones.equivalencia_2", "Sobre A = {1, 2, 3, 4}, define una relación de equivalencia con exactamente 2 clases.",
         {"A": ["1", "2", "3", "4"], "want": {"reflexiva": True, "simetrica": True, "transitiva": True, "clases": 2}}),
    Task("relaciones.orden_parcial", "Sobre A = {1, 2, 3}, define un orden parcial que tenga al menos un par (a, b) con a ≠ b.",
         {"A": ["1", "2", "3"], "want": {"reflexiva": True, "antisimetrica": True, "transitiva": True}, "non_identity": True}),
    Task("relaciones.no_transitiva", "Sobre A = {1, 2, 3}, define una relación reflexiva y simétrica que NO sea transitiva.",
         {"A": ["1", "2", "3"], "want": {"reflexiva": True, "simetrica": True, "transitiva": False}}),
    Task("relaciones.simetrica_no_reflexiva", "Sobre A = {1, 2, 3}, define una relación simétrica, no reflexiva y con al menos 2 pares.",
         {"A": ["1", "2", "3"], "want": {"simetrica": True, "reflexiva": False}, "min_pairs": 2}),
]


_PROP_LABEL = {"reflexiva": "reflexiva", "simetrica": "simétrica", "antisimetrica": "antisimétrica",
               "transitiva": "transitiva"}


def check_relations(task: Task, answer: dict) -> Verdict:
    try:
        A, R = parse_set(answer.get("elements")), parse_pairs(answer.get("pairs"))
    except GradingError as e:
        return Verdict(False, 0, str(e))
    if sorted(A) != sorted(task.spec["A"]):
        return Verdict(False, 0, "El conjunto A debe ser {" + ", ".join(task.spec["A"]) + "}.")
    outside = [p for p in R if p[0] not in A or p[1] not in A]
    if outside:
        return Verdict(False, 0, f"El par ({outside[0][0]}, {outside[0][1]}) usa elementos fuera de A.")
    props = relation_props(A, R)
    fails = []
    for k, v in task.spec["want"].items():
        if props[k] != v:
            fails.append(f"debe tener {v} clases (tiene {props[k]})" if k == "clases"
                         else ("debe ser " if v else "no debe ser ") + _PROP_LABEL[k])
    if task.spec.get("non_identity") and not any(a != b for a, b in R):
        fails.append("debe incluir algún par (a, b) con a ≠ b")
    if len(R) < task.spec.get("min_pairs", 0):
        fails.append(f"debe tener al menos {task.spec['min_pairs']} pares")
    if fails:
        return Verdict(False, 0, "Aún no cumple: la relación " + "; ".join(fails) + ".", {"props": props})
    return Verdict(True, 1, "¡Correcto! La relación cumple todas las propiedades pedidas.", {"props": props})


GRADER = Grader(REL_TASKS, check_relations)
