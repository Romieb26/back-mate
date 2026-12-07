"""Árboles binarios de búsqueda: altura, recorridos y retos."""
from __future__ import annotations

import re

from ..base import MAX_SET_INPUT, Grader, GradingError, Task, Verdict
from ..parsing import fmt_numbers


def parse_numbers(text) -> list[float]:
    text = str(text or "")
    if len(text) > MAX_SET_INPUT:
        raise GradingError(f"Los valores admiten hasta {MAX_SET_INPUT} caracteres.")
    try:
        nums = [float(x) for x in re.split(r"[ ,;]+", text.strip()) if x]
    except ValueError:
        raise GradingError("Escribe números válidos separados por comas.") from None
    if not nums:
        raise GradingError("Escribe al menos un número.")
    return nums


def bst(values: list[float]):
    """ABB sin balanceo (los duplicados se ignoran). Devuelve (altura, preorden)."""
    root = None
    for v in values:
        if root is None:
            root = [v, None, None]
            continue
        node = root
        while True:
            if v == node[0]:
                break
            i = 1 if v < node[0] else 2
            if node[i] is None:
                node[i] = [v, None, None]
                break
            node = node[i]

    def height(n):
        return 0 if n is None else 1 + max(height(n[1]), height(n[2]))

    pre = []

    def walk(n):
        if n is not None:
            pre.append(n[0])
            walk(n[1])
            walk(n[2])
    walk(root)
    return height(root), pre


TREE_TASKS = [
    Task("arboles.altura_3", "En modo ABB, escribe un orden de inserción de los valores 1 a 7 que produzca un árbol de altura 3.",
         {"set": [1, 2, 3, 4, 5, 6, 7], "height": 3}),
    Task("arboles.degenerado", "En modo ABB, inserta 5 valores distintos de forma que el árbol tenga altura 5.",
         {"count": 5, "height": 5}),
    Task("arboles.preorden", "En modo ABB, escribe un orden de inserción cuyo recorrido en preorden sea 4, 2, 1, 3, 6, 5, 7.",
         {"preorder": [4, 2, 1, 3, 6, 5, 7]}),
]


def check_trees(task: Task, answer: dict) -> Verdict:
    try:
        nums = parse_numbers(answer.get("values"))
    except GradingError as e:
        return Verdict(False, 0, str(e))
    sp = task.spec
    distinct = list(dict.fromkeys(nums))
    height, pre = bst(nums)
    info = {"altura": height, "preorden": fmt_numbers(pre)}
    if "set" in sp and sorted(distinct) != sorted(float(x) for x in sp["set"]):
        return Verdict(False, 0, "Usa exactamente los valores " + fmt_numbers(sp["set"]) + ".", info)
    if "count" in sp and len(distinct) != sp["count"]:
        return Verdict(False, 0, f"Usa exactamente {sp['count']} valores distintos.", info)
    ok = (pre == [float(x) for x in sp["preorder"]]) if "preorder" in sp else height == sp["height"]
    if not ok:
        return Verdict(False, 0, f"Aún no cumple. En un ABB tu árbol tiene altura {height} y preorden {info['preorden']}.", info)
    return Verdict(True, 1, "¡Correcto! El árbol cumple lo pedido.", info)


GRADER = Grader(TREE_TASKS, check_trees)
