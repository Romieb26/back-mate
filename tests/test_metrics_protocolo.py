"""Métricas que pide el protocolo (sección 8): tiempo de sesión y vista por periodo."""
from datetime import datetime, timedelta, timezone

from conftest import auth
from app import grading
from test_flow import setup_world


def started_target(key):
    """La expresión original del reto: es equivalente pero usa el símbolo prohibido (vale 40 %)."""
    return grading.get_task(key).spec["target"]


def test_session_time_and_period_metrics(client):
    admin, gid, s1, _ = setup_world(client)
    t1 = auth(client, "t1@limd.edu.mx", "Password123")
    t2 = auth(client, "t2@limd.edu.mx", "Password123")
    st1 = auth(client, "s1@limd.edu.mx", "Password123")

    p = client.post("/practices", headers=t1, json={"title": "Práctica sesiones", "activities": [
        {"title": "Tabla", "lab_key": "logica", "max_score": 7.33}]}).json()
    aid = client.post(f"/practices/{p['id']}/assignments", headers=t1, json={"group_id": gid}).json()["id"]
    started = client.post("/attempts/start", headers=st1,
                          json={"assignment_id": aid, "activity_id": p["activities"][0]["id"]}).json()
    att = started["id"]
    # respuesta equivalente con símbolo prohibido: 40 % de 7.33 = 2.932 → se guarda 2.93
    client.post(f"/attempts/{att}/submit", headers=st1,
                json={"answer": {"expression": started_target(started["task_key"])}})

    t0 = datetime(2026, 11, 1, 10, 0, tzinfo=timezone.utc)
    evs = [("sesion_inicio", t0), ("sesion_fin", t0 + timedelta(minutes=5)),
           ("sesion_inicio", t0 + timedelta(hours=1)), ("sesion_fin", t0 + timedelta(hours=1, seconds=90)),
           ("sesion_inicio", t0 + timedelta(hours=2))]  # sin cierre: no suma
    r = client.post("/events/batch", headers=st1, json={"events": [
        {"event_type": e, "occurred_at": t.isoformat()} for e, t in evs]})
    assert r.status_code == 201

    m = client.get(f"/metrics/students/{s1}", headers=t1).json()
    assert m["sessions"] == 2 and m["session_time_seconds"] == 300 + 90

    a = client.get(f"/attempts/{att}", headers=st1).json()
    assert a["score"] == 2.93 and a["max_score"] == 7.33  # NUMERIC(7,2)

    per = client.get("/periods", headers=admin).json()[0]["id"]
    pm = client.get(f"/metrics/periods/{per}", headers=t1)
    assert pm.status_code == 200, pm.text
    pm = pm.json()
    assert pm["groups_count"] == 1 and pm["students_count"] == 1 and pm["progress_pct"] == 100.0
    assert pm["groups"][0]["group_id"] == gid and pm["by_lab"][0]["lab_key"] == "logica"
    assert client.get(f"/metrics/periods/{per}", headers=t2).json()["groups_count"] == 0
    assert client.get(f"/metrics/periods/{per}", headers=st1).status_code == 403
    assert client.get("/metrics/periods/9999", headers=admin).status_code == 404


def test_free_exploration_counts_in_sessions_and_interactions(client):
    """La exploración libre (eventos sin intento) suma sesiones, tiempo e interacciones."""
    admin, gid, s1, _ = setup_world(client)
    t1 = auth(client, "t1@limd.edu.mx", "Password123")
    t2 = auth(client, "t2@limd.edu.mx", "Password123")
    st1 = auth(client, "s1@limd.edu.mx", "Password123")

    t0 = datetime(2026, 11, 2, 9, 0, tzinfo=timezone.utc)
    free = [
        {"event_type": "sesion_inicio", "lab_key": "grafos", "occurred_at": t0.isoformat(),
         "payload": {"origen": "web", "modo": "libre"}},
        {"event_type": "ejecucion", "lab_key": "grafos", "occurred_at": (t0 + timedelta(seconds=20)).isoformat(),
         "payload": {"op": "dijkstra", "origen": "A"}},
        {"event_type": "operacion", "lab_key": "grafos", "payload": {"op": "ver_matriz"}},
        {"event_type": "error", "lab_key": "grafos", "payload": {"op": "x", "message": "m"}},
        {"event_type": "sesion_fin", "lab_key": "grafos", "occurred_at": (t0 + timedelta(minutes=2)).isoformat(),
         "payload": {"origen": "web", "modo": "libre"}},
    ]
    assert client.post("/events/batch", headers=st1, json={"events": free}).status_code == 201

    m = client.get(f"/metrics/students/{s1}", headers=t1).json()
    assert m["sessions"] == 1 and m["session_time_seconds"] == 120
    assert m["interactions"] == 3          # ejecucion + operacion + error (las de sesión no cuentan)
    assert m["stats"]["attempts_total"] == 0   # no hubo práctica
    # el docente ve esa actividad en el registro de eventos; el de otro grupo, no
    evs = client.get(f"/events?student_id={s1}&lab_key=grafos", headers=t1).json()
    assert len(evs) == 5 and all(e["attempt_id"] is None for e in evs)
    assert client.get(f"/events?student_id={s1}", headers=t2).json() == []
