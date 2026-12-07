"""Conteo: permutaciones y combinaciones."""
from __future__ import annotations

import math

from ..base import Grader, Task, Verdict

COUNT_TASKS = [
    Task("conteo.comite", "¿De cuántas formas se puede elegir un comité de 3 personas entre 8? Configura el tipo de conteo, n y r.",
         {"kind": "Combinación", "n": 8, "r": 3}),
    Task("conteo.cargos", "¿De cuántas formas se pueden asignar presidente, secretario y tesorero entre 10 personas? Configura el tipo, n y r.",
         {"kind": "Permutación", "n": 10, "r": 3}),
    Task("conteo.manos", "¿Cuántas manos de 5 cartas se pueden formar con 12 cartas distintas? Configura el tipo, n y r.",
         {"kind": "Combinación", "n": 12, "r": 5}),
    Task("conteo.podio", "¿De cuántas maneras pueden ocupar 4 de 6 corredores los primeros 4 lugares? Configura el tipo, n y r.",
         {"kind": "Permutación", "n": 6, "r": 4}),
]


def _count(kind: str, n: int, r: int) -> int:
    return math.perm(n, r) if kind == "Permutación" else math.comb(n, r)


def check_counting(task: Task, answer: dict) -> Verdict:
    try:
        n, r = int(str(answer.get("n")).strip()), int(str(answer.get("r")).strip())
    except ValueError:
        return Verdict(False, 0, "n y r deben ser enteros.")
    kind = str(answer.get("kind") or "")
    if kind not in ("Combinación", "Permutación") or not (0 <= r <= n <= 170):
        return Verdict(False, 0, "Elige Combinación o Permutación con 0 ≤ r ≤ n ≤ 170.")
    sp = task.spec
    want = _count(sp["kind"], sp["n"], sp["r"])
    got = _count(kind, n, r)
    if kind == sp["kind"] and got == want:
        return Verdict(True, 1, f"¡Correcto! Son {want} formas.", {"resultado": got})
    if n == sp["n"] and r == sp["r"]:
        return Verdict(False, 0.5, "n y r son correctos, pero el tipo de conteo no: piensa si el orden importa.",
                       {"resultado": got})
    return Verdict(False, 0, f"Aún no: con esos datos obtienes {got}. Revisa n, r y si el orden importa.", {"resultado": got})


GRADER = Grader(COUNT_TASKS, check_counting)
