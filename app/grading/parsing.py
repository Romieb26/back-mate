"""Lectura de entradas que comparten varios laboratorios."""
from __future__ import annotations

from .base import MAX_SET_INPUT, GradingError


def parse_set(text) -> list[str]:
    text = str(text or "")
    if len(text) > MAX_SET_INPUT:
        raise GradingError(f"Cada conjunto admite hasta {MAX_SET_INPUT} caracteres.")
    seen, out = set(), []
    for item in (x.strip() for x in text.split(",")):
        if item and item not in seen:
            seen.add(item)
            out.append(item)
    return out


def fmt_numbers(nums):
    return ", ".join(str(int(x)) if float(x).is_integer() else str(x) for x in nums)
