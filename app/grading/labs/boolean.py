"""Álgebra booleana: tautologías, contradicciones, mayoría y simplificación."""
from __future__ import annotations

import itertools
import re

from ..base import MAX_VARIABLES, Grader, GradingError, Task, Verdict
from .logic import equivalent, evaluate_logic, logic_variables, parse_logic, tokenize_logic

BOOL_TASKS = [
    Task("booleana.mayoria", "Escribe una expresión con P, Q y R que sea verdadera exactamente cuando al menos dos de ellas son verdaderas.",
         {"target": "(P ∧ Q) ∨ (P ∧ R) ∨ (Q ∧ R)"}),
    Task("booleana.tautologia", "Escribe una tautología que use las tres variables P, Q y R.",
         {"all": True, "vars": ["P", "Q", "R"]}),
    Task("booleana.simplificar", "Simplifica (P ∧ Q) ∨ (P ∧ ¬Q): escribe una expresión equivalente que use una sola aparición de variable.",
         {"target": "(P ∧ Q) ∨ (P ∧ ¬Q)", "max_atoms": 1}),
    Task("booleana.contradiccion", "Escribe una contradicción que use las variables P y Q.",
         {"all": False, "vars": ["P", "Q"]}),
]


def check_boolean(task: Task, answer: dict) -> Verdict:
    src = str(answer.get("expression") or "").strip()
    if not src:
        return Verdict(False, 0, "Escribe una expresión.")
    try:
        ast = parse_logic(src)
        names = sorted(logic_variables(ast))
        if len(names) > MAX_VARIABLES:
            raise GradingError(f"Usa máximo {MAX_VARIABLES} variables.")
        rows = [evaluate_logic(ast, dict(zip(names, combo)))
                for combo in itertools.product((False, True), repeat=len(names))]
    except GradingError as e:
        return Verdict(False, 0, f"Expresión inválida: {e}")
    sp = task.spec
    if "vars" in sp:
        missing = [v for v in sp["vars"] if v not in names]
        if missing:
            return Verdict(False, 0, "Debe usar las variables " + ", ".join(sp["vars"]) + ".")
        if all(r == sp["all"] for r in rows):
            return Verdict(True, 1, "¡Correcto! " + ("Es una tautología." if sp["all"] else "Es una contradicción."))
        return Verdict(False, 0, "No es " + ("tautología" if sp["all"] else "contradicción")
                       + f": tiene {sum(rows)} filas verdaderas de {len(rows)}.")
    try:
        same = equivalent(ast, parse_logic(sp["target"]))
    except GradingError as e:
        return Verdict(False, 0, str(e))
    if not same:
        return Verdict(False, 0, "La expresión no es equivalente a la pedida.")
    atoms = sum(1 for t in tokenize_logic(src) if re.fullmatch(r"[A-Z][A-Z0-9_]*", t))
    if "max_atoms" in sp and atoms > sp["max_atoms"]:
        return Verdict(False, 0.5, f"Es equivalente, pero usa {atoms} apariciones de variables; se pide {sp['max_atoms']}.")
    return Verdict(True, 1, "¡Correcto! La expresión es equivalente y cumple la condición.")


GRADER = Grader(BOOL_TASKS, check_boolean)
