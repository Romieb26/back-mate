"""Funciones: inyectiva, sobreyectiva, biyectiva y retos."""
from __future__ import annotations

from ..base import MAX_SET_INPUT, Grader, GradingError, Task, Verdict
from ..parsing import parse_set


def parse_mapping(text) -> list[tuple[str, str]]:
    text = str(text or "")
    if len(text) > MAX_SET_INPUT:
        raise GradingError(f"La función admite hasta {MAX_SET_INPUT} caracteres.")
    out = []
    for item in (x.strip() for x in text.split(",")):
        if not item:
            continue
        parts = item.split(":")
        if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
            raise GradingError("Usa el formato elemento:imagen, por ejemplo 1:a.")
        out.append((parts[0].strip(), parts[1].strip()))
    return out


FUN_TASKS = [
    Task("funciones.inyectiva", "Con dominio A = {1, 2, 3} y codominio B = {a, b, c, d}, define una función inyectiva.",
         {"A": ["1", "2", "3"], "B": ["a", "b", "c", "d"], "inj": True}),
    Task("funciones.sobreyectiva", "Con dominio A = {1, 2, 3, 4} y codominio B = {a, b}, define una función sobreyectiva.",
         {"A": ["1", "2", "3", "4"], "B": ["a", "b"], "sob": True}),
    Task("funciones.biyectiva", "Con dominio A = {1, 2, 3} y codominio B = {a, b, c}, define una función biyectiva distinta de 1:a, 2:b, 3:c.",
         {"A": ["1", "2", "3"], "B": ["a", "b", "c"], "inj": True, "sob": True, "not": [["1", "a"], ["2", "b"], ["3", "c"]]}),
    Task("funciones.ninguna", "Con dominio A = {1, 2, 3} y codominio B = {x, y, z}, define una función que no sea inyectiva ni sobreyectiva.",
         {"A": ["1", "2", "3"], "B": ["x", "y", "z"], "inj": False, "sob": False}),
]


def check_functions(task: Task, answer: dict) -> Verdict:
    try:
        A, B, f = parse_set(answer.get("domain")), parse_set(answer.get("codomain")), parse_mapping(answer.get("map"))
    except GradingError as e:
        return Verdict(False, 0, str(e))
    sp = task.spec
    if sorted(A) != sorted(sp["A"]) or sorted(B) != sorted(sp["B"]):
        return Verdict(False, 0, "Usa el dominio {" + ", ".join(sp["A"]) + "} y el codominio {" + ", ".join(sp["B"]) + "}.")
    if len(f) != len(A) or any(sum(1 for x, _ in f if x == a) != 1 for a in A):
        return Verdict(False, 0, "No es función: cada elemento del dominio debe tener exactamente una imagen.")
    if any(y not in B for _, y in f):
        return Verdict(False, 0, "Todas las imágenes deben pertenecer al codominio.")
    images = {y for _, y in f}
    props = {"inj": len(images) == len(A), "sob": images == set(B)}
    names = {"inj": "inyectiva", "sob": "sobreyectiva"}
    fails = [("debe ser " if sp[k] else "no debe ser ") + names[k] for k in ("inj", "sob") if k in sp and props[k] != sp[k]]
    if "not" in sp and sorted(f) == sorted(tuple(p) for p in sp["not"]):
        fails.append("debe ser distinta de la identidad 1:a, 2:b, 3:c")
    if fails:
        return Verdict(False, 0, "Aún no cumple: la función " + "; ".join(fails) + ".", {"props": props})
    return Verdict(True, 1, "¡Correcto! La función cumple lo pedido.", {"props": props})


GRADER = Grader(FUN_TASKS, check_functions)
