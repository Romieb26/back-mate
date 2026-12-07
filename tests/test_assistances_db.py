import pytest
from sqlalchemy.exc import IntegrityError

from conftest import auth
from test_flow import setup_world


def _practice(client, gid):
    t1 = auth(client, "t1@limd.edu.mx", "Password123")
    p = client.post("/practices", headers=t1, json={"title": "Práctica ONNX", "activities": [
        {"title": "Tabla", "lab_key": "logica"}]}).json()
    r = client.post(f"/practices/{p['id']}/assignments", headers=t1, json={"group_id": gid})
    assert r.status_code == 201, r.text
    aid = r.json()["id"]
    return t1, aid, p["activities"][0]["id"]


def test_assistance_linked_to_event(client):
    _, gid, s1, _ = setup_world(client)
    t1, aid, act = _practice(client, gid)
    st1 = auth(client, "s1@limd.edu.mx", "Password123")
    st2 = auth(client, "s2@limd.edu.mx", "Password123")
    att = client.post("/attempts/start", headers=st1, json={"assignment_id": aid, "activity_id": act}).json()["id"]
    err = client.post("/events", headers=st1, json={"event_type": "error", "lab_key": "logica",
                      "attempt_id": att, "payload": {"message": "paréntesis sin cerrar"}}).json()

    body = {"feature": "explicacion_error", "lab_key": "logica", "attempt_id": att,
            "source_event_id": err["id"],
            "context": {"operacion": "evaluar", "esperado": "expresión válida", "obtenido": "(p AND q"},
            "generated_text": "Falta cerrar un paréntesis.", "model_name": "limd-tutor", "latency_ms": 120}
    r = client.post("/assistances", headers=st1, json=body)
    assert r.status_code == 201, r.text
    out = r.json()
    assert out["source_event_id"] == err["id"] and out["context"]["obtenido"] == "(p AND q"
    # genera evento 'asistencia' que apunta a la respuesta
    evs = client.get("/events", headers=st1, params={"event_type": "asistencia"}).json()
    assert evs[0]["payload"]["assistance_id"] == out["id"]
    # otro estudiante no puede colgarse del evento ni ver la asistencia
    assert client.post("/assistances", headers=st2, json={**body, "attempt_id": None}).status_code == 403
    assert client.get("/assistances", headers=st2).json() == []
    # el docente del grupo sí la ve
    assert len(client.get("/assistances", headers=t1, params={"student_id": s1}).json()) == 1
    # valores fuera del enum se rechazan
    assert client.post("/assistances", headers=st1, json={**body, "feature": "otra"}).status_code == 422


def test_db_constraints(client):
    """Las reglas también viven en la BD (CHECK / índice parcial), no solo en Pydantic."""
    from app import models as m
    from app.core.database import get_db
    from app.main import app

    _, gid, s1, _ = setup_world(client)
    _, aid, act = _practice(client, gid)
    st1 = auth(client, "s1@limd.edu.mx", "Password123")
    client.post("/attempts/start", headers=st1, json={"assignment_id": aid, "activity_id": act})

    db = next(app.dependency_overrides[get_db]())
    # segundo intento abierto para la misma actividad
    db.add(m.Attempt(assignment_id=aid, activity_id=act, student_id=s1, attempt_number=2, max_score=10))
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()
    # puntaje mayor al máximo
    db.add(m.Attempt(assignment_id=aid, activity_id=act, student_id=s1, attempt_number=3, max_score=10,
                     status=m.AttemptStatus.enviado, score=11))
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()
    db.close()
