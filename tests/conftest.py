import os

os.environ.setdefault("JWT_SECRET", "t" * 48)
os.environ["DATABASE_URL"] = "sqlite+pysqlite://"
# Para correr contra PostgreSQL real (¡borra las tablas de esa BD!):
#   TEST_DATABASE_URL=postgresql+psycopg://limd:pass@localhost:5432/limd_test pytest
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models
from app.core.database import Base, get_db
from app.main import app
from app.api.routers.auth import ip_limiter, limiter
from app.core.security import hash_password

ADMIN = ("admin@limd.edu.mx", "AdminPass123")


@pytest.fixture()
def client():
    if TEST_DATABASE_URL:
        engine = create_engine(TEST_DATABASE_URL)
        Base.metadata.drop_all(engine)
    else:
        engine = create_engine("sqlite+pysqlite://", connect_args={"check_same_thread": False},
                               poolclass=StaticPool)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override():
        db = Session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override
    limiter.reset()
    ip_limiter.reset()
    with Session() as db:
        db.add(models.User(email=ADMIN[0], full_name="Admin", role=models.Role.admin,
                           password_hash=hash_password(ADMIN[1])))
        db.commit()
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
    engine.dispose()


def auth(client, email, password):
    r = client.post("/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
