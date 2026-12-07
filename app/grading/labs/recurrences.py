"""Recurrencias: sucesiones generadas por una recurrencia."""
from __future__ import annotations

from ..base import Grader, Task, Verdict
from ..parsing import fmt_numbers


def recurrence_terms(kind: str, a0: float, a1: float, c: float, d: float, count: int) -> list[float]:
    """Fibonacci: aₙ = aₙ₋₁ + aₙ₋₂ (usa a₀ y a₁). Lineal: aₙ = c·aₙ₋₁ + d. Aritmética: aₙ = aₙ₋₁ + c·n + d."""
    out = [a0]
    for n in range(1, count):
        if kind == "Fibonacci":
            out.append(a1 if n == 1 else out[n - 1] + out[n - 2])
        elif kind == "Lineal":
            out.append(c * out[n - 1] + d)
        else:
            out.append(out[n - 1] + c * n + d)
    return out


REC_TASKS = [
    Task("recurrencias.lineal", "Configura una recurrencia lineal aₙ = c·aₙ₋₁ + d que genere 1, 3, 7, 15, 31 (al menos 5 términos).",
         {"kind": "Lineal", "target": [1, 3, 7, 15, 31]}),
    Task("recurrencias.fibonacci", "Usa el modelo Fibonacci con a₀ = a₁ de modo que el sexto término (a₅) sea 16. Muestra al menos 6 términos.",
         {"kind": "Fibonacci", "target": [2, 2, 4, 6, 10, 16]}),
    Task("recurrencias.aritmetica", "Configura una recurrencia aₙ = aₙ₋₁ + c·n + d que genere 2, 5, 10, 17, 26 (al menos 5 términos).",
         {"kind": "Aritmética", "target": [2, 5, 10, 17, 26]}),
]


def check_recurrences(task: Task, answer: dict) -> Verdict:
    try:
        a0, a1, c, d = (float(str(answer.get(k, "0")).strip() or "0") for k in ("a", "b", "c", "d"))
        count = int(str(answer.get("terms")).strip())
    except ValueError:
        return Verdict(False, 0, "Los parámetros deben ser números.")
    kind = str(answer.get("kind") or "")
    sp = task.spec
    if kind != sp["kind"]:
        return Verdict(False, 0, f"Usa el modelo {sp['kind']}.")
    need = len(sp["target"])
    if not (need <= count <= 30):
        return Verdict(False, 0, f"Muestra entre {need} y 30 términos.")
    seq = recurrence_terms(kind, a0, a1, c, d, need)
    if seq != [float(x) for x in sp["target"]]:
        return Verdict(False, 0, f"Aún no: tus primeros términos son {fmt_numbers(seq)}.", {"terminos": fmt_numbers(seq)})
    return Verdict(True, 1, "¡Correcto! La recurrencia genera la sucesión pedida.", {"terminos": fmt_numbers(seq)})


GRADER = Grader(REC_TASKS, check_recurrences)
