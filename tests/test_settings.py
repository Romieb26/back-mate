"""Configuración general: solo el administrador la ve y la cambia, y afecta cómo se califica el éxito."""
from conftest import auth
from test_flow import setup_world


def _submit_forbidden_symbol(client, gid):
    """Envía una respuesta equivalente con símbolo prohibido (vale 40 % del puntaje)."""
    from app import grading

    t1 = auth(client, "t1@limd.edu.mx", "Password123")
    st = auth(client, "s1@limd.edu.mx", "Password123")
    p = client.post("/practices", headers=t1, json={"title": "Práctica ajustes", "activities": [
        {"title": "Tabla", "lab_key": "logica"}]}).json()
    aid = client.post(f"/practices/{p['id']}/assignments", headers=t1, json={"group_id": gid}).json()["id"]
    started = client.post("/attempts/start", headers=st,
                          json={"assignment_id": aid, "activity_id": p["activities"][0]["id"]}).json()
    target = grading.get_task(started["task_key"]).spec["target"]
    r = client.post(f"/attempts/{started['id']}/submit", headers=st, json={"answer": {"expression": target}})
    assert r.status_code == 200, r.text
    return r.json()


def test_defaults_and_permissions(client):
    admin, gid, *_ = setup_world(client)
    r = client.get("/settings", headers=admin)
    assert r.status_code == 200
    body = r.json()
    assert body["pass_ratio"] == 0.6 and body["default_pass_ratio"] == 0.6 and body["updated_at"] is None
    for who in ("t1@limd.edu.mx", "s1@limd.edu.mx"):
        h = auth(client, who, "Password123")
        assert client.get("/settings", headers=h).status_code == 403
        assert client.patch("/settings", headers=h, json={"pass_ratio": 0.5}).status_code == 403
    assert client.get("/settings").status_code == 401


def test_update_validation(client):
    admin, *_ = setup_world(client)
    for bad in (0, -0.2, 1.01, "x"):
        assert client.patch("/settings", headers=admin, json={"pass_ratio": bad}).status_code == 422
    assert client.patch("/settings", headers=admin, json={}).status_code == 422
    r = client.patch("/settings", headers=admin, json={"pass_ratio": 0.75})
    assert r.status_code == 200 and r.json()["pass_ratio"] == 0.75 and r.json()["updated_at"] is not None
    assert client.get("/settings", headers=admin).json()["pass_ratio"] == 0.75
    assert client.patch("/settings", headers=admin, json={"pass_ratio": 1}).json()["pass_ratio"] == 1


def test_pass_ratio_changes_success(client):
    admin, gid, *_ = setup_world(client)
    # con 60 % por defecto, el 40 % de una respuesta con símbolo prohibido no alcanza
    assert _submit_forbidden_symbol(client, gid)["success"] is False

    client.patch("/settings", headers=admin, json={"pass_ratio": 0.3})
    t1 = auth(client, "t1@limd.edu.mx", "Password123")
    st = auth(client, "s1@limd.edu.mx", "Password123")
    # intento nuevo de la misma actividad (hay 3 intentos por defecto)
    aid = client.get("/assignments", headers=t1).json()[0]
    activity = aid["practice"]["activities"][0]["id"]
    started = client.post("/attempts/start", headers=st, json={"assignment_id": aid["id"], "activity_id": activity}).json()
    from app import grading

    target = grading.get_task(started["task_key"]).spec["target"]
    r = client.post(f"/attempts/{started['id']}/submit", headers=st, json={"answer": {"expression": target}})
    assert r.status_code == 200, r.text
    # el reto rota: puede valer 40 % o 100 %; con 30 % de umbral cualquiera de los dos aprueba
    assert r.json()["score"] > 0 and r.json()["success"] is True
