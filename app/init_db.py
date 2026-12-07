"""Aplica las migraciones (Alembic) y crea el administrador inicial. Uso:

    python -m app.init_db            # migraciones + administrador (ADMIN_EMAIL / ADMIN_PASSWORD)
    python -m app.init_db --demo     # además datos de demostración (solo desarrollo)

Equivale a `alembic upgrade head` seguido de la carga del administrador.
"""
import argparse
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import select

from . import models as m
from .core.config import settings
from .core.database import SessionLocal
from .core.security import hash_password

ALEMBIC_INI = Path(__file__).resolve().parent.parent / "alembic.ini"


def migrate():
    command.upgrade(Config(str(ALEMBIC_INI)), "head")


def ensure_user(db, email, name, password, role):
    user = db.scalar(select(m.User).where(m.User.email == email))
    if user is None:
        user = m.User(email=email, full_name=name, password_hash=hash_password(password), role=role)
        db.add(user)
        db.flush()
        print(f"  + {role.value}: {email}")
    return user


def seed_admin(db):
    email, pwd = settings.admin_email, settings.admin_password
    if not email or not pwd:
        raise SystemExit("Define ADMIN_EMAIL y ADMIN_PASSWORD en el entorno o en .env")
    ensure_user(db, email.lower(), "Administrador LIMD", pwd, m.Role.admin)


def seed_demo(db, password):
    print("Cargando datos de demostración (NO usar en producción)")
    teacher = ensure_user(db, "docente@limd.edu.mx", "Elena Rodríguez", password, m.Role.docente)
    student = ensure_user(db, "estudiante@limd.edu.mx", "Ana Martínez", password, m.Role.estudiante)
    subject = db.scalar(select(m.Subject).where(m.Subject.code == "MD-01"))
    if subject is None:
        subject = m.Subject(code="MD-01", name="Matemáticas Discretas")
        db.add(subject)
    period = db.scalar(select(m.Period).where(m.Period.name == "Septiembre–Diciembre 2026"))
    if period is None:
        period = m.Period(name="Septiembre–Diciembre 2026", year=2026,
                          start_date=date(2026, 9, 1), end_date=date(2026, 12, 18))
        db.add(period)
    db.flush()
    group = db.scalar(select(m.Group).where(m.Group.name == "3°A"))
    if group is None:
        group = m.Group(name="3°A", subject_id=subject.id, period_id=period.id,
                        cuatrimestre=3, teacher_id=teacher.id)
        group.students.append(student)
        db.add(group)
        db.flush()
    if db.scalar(select(m.Practice).where(m.Practice.title == "Práctica 1: Lógica y conjuntos")) is None:
        p = m.Practice(title="Práctica 1: Lógica y conjuntos", created_by=teacher.id,
                       description="Tablas de verdad y operaciones entre conjuntos.")
        p.activities = [m.Activity(title="Tabla de verdad", lab_key=m.LabKey.logica, position=0),
                        m.Activity(title="Operaciones de conjuntos", lab_key=m.LabKey.conjuntos, position=1)]
        db.add(p)
        db.flush()
        db.add(m.PracticeAssignment(practice_id=p.id, group_id=group.id, period_id=period.id,
                                    due_date=datetime.now(timezone.utc) + timedelta(days=30), max_attempts=3))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="carga docente, estudiante, grupo y práctica de ejemplo")
    parser.add_argument("--demo-password", default="Limd2026!", help="contraseña de las cuentas demo")
    args = parser.parse_args()

    migrate()
    print("Esquema al día (alembic upgrade head).")
    with SessionLocal() as db:
        seed_admin(db)
        if args.demo:
            seed_demo(db, args.demo_password)
        db.commit()
    print("Listo.")


if __name__ == "__main__":
    main()
