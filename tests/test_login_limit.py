"""Límite de intentos de login fallidos (fuerza bruta)."""
from conftest import ADMIN
from app.api.routers.auth import limiter


def test_login_blocked_after_failures(client):
    bad = {"email": ADMIN[0], "password": "incorrecta123"}
    for _ in range(limiter.max_failures):
        assert client.post("/auth/login", json=bad).status_code == 401
    r = client.post("/auth/login", json=bad)
    assert r.status_code == 429 and int(r.headers["Retry-After"]) > 0
    # bloqueado aunque ahora la contraseña sea la correcta
    assert client.post("/auth/login", json={"email": ADMIN[0], "password": ADMIN[1]}).status_code == 429
    limiter.reset()
    assert client.post("/auth/login", json={"email": ADMIN[0], "password": ADMIN[1]}).status_code == 200


def test_success_clears_email_failures(client):
    bad = {"email": ADMIN[0], "password": "incorrecta123"}
    for _ in range(limiter.max_failures - 1):
        client.post("/auth/login", json=bad)
    assert client.post("/auth/login", json={"email": ADMIN[0], "password": ADMIN[1]}).status_code == 200
    assert client.post("/auth/login", json=bad).status_code == 401


def test_ip_limit_is_per_ip_not_per_account(client):
    from app.api.routers.auth import ip_limiter
    # muchos correos distintos fallando desde la misma IP terminan bloqueando esa IP
    for i in range(ip_limiter.max_failures):
        client.post("/auth/login", json={"email": f"x{i}@limd.edu.mx", "password": "incorrecta123"})
    assert client.post("/auth/login", json={"email": ADMIN[0], "password": ADMIN[1]}).status_code == 429
