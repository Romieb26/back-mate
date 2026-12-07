"""Calificación en el servidor: cada reto acepta su respuesta correcta y rechaza la incorrecta."""
import pytest

from answers import CORRECT, WRONG
from app import grading
from app.models import LabKey

ALL = [t.key for g in grading.GRADERS.values() for t in g.tasks]


def test_every_lab_has_tasks_and_answers():
    assert set(grading.GRADERS) == set(LabKey)
    assert set(ALL) == set(CORRECT) == set(WRONG)


@pytest.mark.parametrize("key", ALL)
def test_correct_answer_passes(key):
    v = grading.grade(key, CORRECT[key])
    assert v.ok and v.ratio == 1, v.message


@pytest.mark.parametrize("key", ALL)
def test_wrong_answer_fails(key):
    v = grading.grade(key, WRONG[key])
    assert not v.ok and v.ratio < 1, v.message


def test_partial_credit_and_ascii_operators():
    # "P -> Q" es equivalente pero usa → escrito en ASCII: antes el cliente lo dejaba pasar
    v = grading.grade("logica.sin_implicacion", {"expression": "P -> Q"})
    assert v.ratio == 0.4 and "no permitido" in v.message
    assert grading.grade("conteo.comite", {"kind": "Permutación", "n": "8", "r": "3"}).ratio == 0.5
    assert grading.grade("booleana.simplificar", {"expression": "P ∧ (Q ∨ ¬Q)"}).ratio == 0.5


def test_bad_input_never_crashes():
    for key in ALL:
        for bad in ({}, {"expression": "((((", "A": None}, {"values": "x, y"}, {"n": "a"},
                    {"expression": "(" * 400}, {"pairs": "1,2"}, {"edges": "A--B"}):
            v = grading.grade(key, bad)
            assert not v.ok and isinstance(v.message, str)


def test_logic_parser_matches_front_precedence():
    # ∧ antes que ∨ antes que → antes que ↔; → asocia a la derecha
    a = grading.parse_logic("P ∨ Q ∧ R")
    assert a == ("∨", ("var", "P"), ("∧", ("var", "Q"), ("var", "R")))
    b = grading.parse_logic("P → Q → R")
    assert b == ("→", ("var", "P"), ("→", ("var", "Q"), ("var", "R")))
    assert grading.parse_logic("p & !q") == ("∧", ("var", "P"), ("not", ("var", "Q")))
