"""Lógica proposicional: tokenizador, parser, equivalencia y retos."""
from __future__ import annotations

import itertools
import re
from typing import Optional

from ..base import MAX_EXPRESSION, MAX_VARIABLES, Grader, GradingError, Task, Verdict

# Misma gramática que el laboratorio del front: ¬ ! ~ · ∧ & * · ∨ | + · → -> => · ↔ <-> <=>
_OP_RE = re.compile(r"<->|<=>|->|=>|[()!~¬∧&*∨|+→↔]")


_ATOM_RE = re.compile(r"[A-Za-z][A-Za-z0-9_]*")


_CANON = {"!": "¬", "~": "¬", "&": "∧", "*": "∧", "|": "∨", "+": "∨",
          "->": "→", "=>": "→", "<->": "↔", "<=>": "↔"}


_PRECEDENCE = {"↔": 1, "→": 2, "∨": 3, "∧": 4}


def tokenize_logic(source: str) -> list[str]:
    if len(source) > MAX_EXPRESSION:
        raise GradingError(f"La expresión excede {MAX_EXPRESSION} caracteres.")
    tokens, i = [], 0
    while i < len(source):
        if source[i].isspace():
            i += 1
            continue
        m = _OP_RE.match(source, i)
        if m:
            tokens.append(_CANON.get(m.group(), m.group()))
            i = m.end()
            continue
        m = _ATOM_RE.match(source, i)
        if m:
            word = m.group()
            if re.fullmatch(r"true|verdadero", word, re.I):
                tokens.append("1")
            elif re.fullmatch(r"false|falso", word, re.I):
                tokens.append("0")
            else:
                tokens.append(word.upper())
            i = m.end()
            continue
        if source[i] in "01":
            tokens.append(source[i])
            i += 1
            continue
        raise GradingError(f"Símbolo no reconocido cerca de: {source[i:i + 8]}")
    return tokens


def parse_logic(source: str):
    """Devuelve un árbol de tuplas: ('var', n) | ('const', b) | ('not', x) | (op, a, b)."""
    tokens = tokenize_logic(source)
    if not tokens:
        raise GradingError("Escribe una expresión lógica.")
    pos = 0

    def primary():
        nonlocal pos
        if pos >= len(tokens):
            raise GradingError("La expresión está incompleta.")
        t = tokens[pos]
        pos += 1
        if t == "¬":
            return ("not", primary())
        if t == "(":
            node = expression(1)
            if pos >= len(tokens) or tokens[pos] != ")":
                raise GradingError("Falta cerrar un paréntesis.")
            pos += 1
            return node
        if t in ("0", "1"):
            return ("const", t == "1")
        if re.fullmatch(r"[A-Z][A-Z0-9_]*", t):
            return ("var", t)
        raise GradingError(f'Se esperaba una variable o paréntesis, no "{t}".')

    def expression(min_prec):
        nonlocal pos
        left = primary()
        while pos < len(tokens):
            op = tokens[pos]
            p = _PRECEDENCE.get(op)
            if not p or p < min_prec:
                break
            pos += 1
            # → y ↔ asocian a la derecha; ∧ y ∨ a la izquierda (igual que en el front)
            right = expression(p if op in ("→", "↔") else p + 1)
            left = (op, left, right)
        return left

    try:
        ast = expression(1)
    except RecursionError:
        raise GradingError("La expresión está demasiado anidada.") from None
    if pos < len(tokens):
        raise GradingError(f'No se esperaba "{tokens[pos]}".')
    return ast


def logic_variables(ast, acc: Optional[set] = None) -> set:
    acc = set() if acc is None else acc
    kind = ast[0]
    if kind == "var":
        acc.add(ast[1])
    elif kind == "not":
        logic_variables(ast[1], acc)
    elif kind != "const":
        logic_variables(ast[1], acc)
        logic_variables(ast[2], acc)
    return acc


def evaluate_logic(ast, values: dict) -> bool:
    kind = ast[0]
    if kind == "const":
        return ast[1]
    if kind == "var":
        return bool(values.get(ast[1], False))
    if kind == "not":
        return not evaluate_logic(ast[1], values)
    a, b = evaluate_logic(ast[1], values), evaluate_logic(ast[2], values)
    if kind == "∧":
        return a and b
    if kind == "∨":
        return a or b
    if kind == "→":
        return (not a) or b
    return a == b  # ↔


def equivalent(a, b) -> bool:
    names = sorted(logic_variables(a) | logic_variables(b))
    if len(names) > MAX_VARIABLES:
        raise GradingError(f"La comparación admite hasta {MAX_VARIABLES} variables.")
    for combo in itertools.product((False, True), repeat=len(names)):
        vals = dict(zip(names, combo))
        if evaluate_logic(a, vals) != evaluate_logic(b, vals):
            return False
    return True


LOGIC_TASKS = [
    Task("logica.sin_implicacion", "Escribe una expresión equivalente a P → Q sin usar los símbolos → ni ↔.",
         {"target": "P → Q", "forbid": ["→", "↔"]}),
    Task("logica.sin_conjuncion", "Escribe una expresión equivalente a ¬(P ∧ Q) sin usar el símbolo ∧.",
         {"target": "¬(P ∧ Q)", "forbid": ["∧"]}),
    Task("logica.sin_bicondicional", "Escribe una expresión equivalente a P ↔ Q sin usar el símbolo ↔.",
         {"target": "P ↔ Q", "forbid": ["↔"]}),
    Task("logica.sin_disyuncion", "Escribe una expresión equivalente a ¬(P ∨ Q) sin usar el símbolo ∨.",
         {"target": "¬(P ∨ Q)", "forbid": ["∨"]}),
]


def check_logic(task: Task, answer: dict) -> Verdict:
    src = str(answer.get("expression") or "").strip()
    if not src:
        return Verdict(False, 0, "Escribe una expresión en el editor.")
    try:
        ast = parse_logic(src)
        ok_equiv = equivalent(ast, parse_logic(task.spec["target"]))
    except GradingError as e:
        return Verdict(False, 0, f"Expresión inválida: {e}")
    if not ok_equiv:
        return Verdict(False, 0, f"La expresión no es equivalente a {task.spec['target']}.")
    # Se revisan los tokens ya normalizados: "->" cuenta igual que "→".
    used = set(tokenize_logic(src)) & set(task.spec["forbid"])
    if used:
        return Verdict(False, 0.4, "Es equivalente, pero usa un símbolo no permitido ("
                       + " ".join(task.spec["forbid"]) + ").", {"forbidden_used": sorted(used)})
    return Verdict(True, 1, "¡Correcto! La expresión es equivalente y cumple la restricción.")


GRADER = Grader(LOGIC_TASKS, check_logic)
