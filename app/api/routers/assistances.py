from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...core.database import get_db
from ...models import Assistance, AssistFeature, Attempt, Event, EventType, LabKey, Role, User
from ...schemas import AssistanceIn, AssistanceOut
from ..deps import get_current_user, teacher_student_ids

router = APIRouter(prefix="/assistances", tags=["asistencias"])


@router.post("", response_model=AssistanceOut, status_code=201)
def create_assistance(data: AssistanceIn, db: Session = Depends(get_db),
                      user: User = Depends(get_current_user)):
    """Registra una respuesta del modelo ONNX local. Además genera un evento `asistencia` (RF-07)."""
    if data.attempt_id is not None:
        attempt = db.get(Attempt, data.attempt_id)
        if attempt is None or attempt.student_id != user.id:
            raise HTTPException(403, f"El intento {data.attempt_id} no existe o no es tuyo")
    if data.source_event_id is not None:
        ev = db.get(Event, data.source_event_id)
        if ev is None or ev.user_id != user.id:
            raise HTTPException(403, f"El evento {data.source_event_id} no existe o no es tuyo")
        if data.attempt_id is not None and ev.attempt_id not in (None, data.attempt_id):
            raise HTTPException(422, "El evento de origen pertenece a otro intento")

    a = Assistance(user_id=user.id, **data.model_dump())
    db.add(a)
    db.flush()
    db.add(Event(user_id=user.id, attempt_id=data.attempt_id, lab_key=data.lab_key,
                 event_type=EventType.asistencia, occurred_at=data.occurred_at,
                 payload={"assistance_id": a.id, "feature": data.feature.value,
                          "source_event_id": data.source_event_id}))
    db.commit()
    return a


@router.get("", response_model=list[AssistanceOut])
def list_assistances(student_id: Optional[int] = None, attempt_id: Optional[int] = None,
                     feature: Optional[AssistFeature] = None, lab_key: Optional[LabKey] = None,
                     since: Optional[datetime] = None, limit: int = 100, offset: int = 0,
                     db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    stmt = select(Assistance).order_by(Assistance.id.desc())
    if user.role == Role.estudiante:
        stmt = stmt.where(Assistance.user_id == user.id)
    elif user.role == Role.docente:
        stmt = stmt.where(Assistance.user_id.in_(teacher_student_ids(db, user.id)))
    if student_id:
        stmt = stmt.where(Assistance.user_id == student_id)
    if attempt_id:
        stmt = stmt.where(Assistance.attempt_id == attempt_id)
    if feature:
        stmt = stmt.where(Assistance.feature == feature)
    if lab_key:
        stmt = stmt.where(Assistance.lab_key == lab_key)
    if since:
        stmt = stmt.where(Assistance.created_at >= since)
    return db.scalars(stmt.limit(max(1, min(limit, 500))).offset(max(0, offset))).all()
