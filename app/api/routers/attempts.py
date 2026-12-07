from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ... import grading
from ...core.database import get_db
from ...models import (
    Activity,
    Attempt,
    AttemptStatus,
    Event,
    EventType,
    Group,
    PracticeAssignment,
    Role,
    User,
    as_utc,
    utcnow,
)
from ...schemas import AttemptAnswer, AttemptOut, AttemptStart, AttemptSubmit, CheckOut
from ...services.settings import get_pass_ratio
from ..deps import get_current_user, is_member, require_roles

router = APIRouter(prefix="/attempts", tags=["intentos"])


@router.post("/start", response_model=AttemptOut, status_code=201)
def start_attempt(data: AttemptStart, response: Response, db: Session = Depends(get_db),
                  user: User = Depends(require_roles(Role.estudiante))):
    asg = db.get(PracticeAssignment, data.assignment_id)
    if asg is None or not is_member(db, asg.group_id, user.id):
        raise HTTPException(404, "Asignación no encontrada")
    activity = db.get(Activity, data.activity_id)
    if activity is None or activity.practice_id != asg.practice_id:
        raise HTTPException(422, "La actividad no pertenece a la práctica asignada")
    if not asg.practice.is_active or not asg.group.is_active:
        raise HTTPException(409, "La práctica o el grupo están inactivos")
    if asg.due_date and as_utc(asg.due_date) < utcnow():
        raise HTTPException(409, "La fecha límite ya venció")

    base = (Attempt.assignment_id == asg.id, Attempt.activity_id == activity.id, Attempt.student_id == user.id)
    open_attempt = db.scalar(select(Attempt).where(*base, Attempt.status == AttemptStatus.en_progreso))
    if open_attempt:  # reanuda el intento en curso
        response.status_code = 200
        return open_attempt
    used = db.scalar(select(func.count(Attempt.id)).where(*base)) or 0
    if used >= asg.max_attempts:
        raise HTTPException(409, "Ya agotaste los intentos permitidos para esta actividad")

    task = grading.pick_task(activity.lab_key, activity.id, used + 1)
    attempt = Attempt(assignment_id=asg.id, activity_id=activity.id, student_id=user.id,
                      attempt_number=used + 1, max_score=activity.max_score,
                      task_key=task.key if task else None)
    db.add(attempt)
    db.flush()
    db.add(Event(user_id=user.id, attempt_id=attempt.id, lab_key=activity.lab_key,
                 event_type=EventType.practica_inicio,
                 payload={"assignment_id": asg.id, "activity_id": activity.id,
                          "attempt_number": attempt.attempt_number, "task_key": attempt.task_key}))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Conflicto al crear el intento; reintenta")
    return attempt


def _own_open_attempt(db: Session, attempt_id: int, user: User) -> Attempt:
    attempt = db.get(Attempt, attempt_id)
    if attempt is None or attempt.student_id != user.id:
        raise HTTPException(404, "Intento no encontrado")
    if attempt.status != AttemptStatus.en_progreso:
        raise HTTPException(409, "El intento ya fue enviado")
    return attempt


@router.post("/{attempt_id}/check", response_model=CheckOut)
def check_attempt(attempt_id: int, data: AttemptAnswer, db: Session = Depends(get_db),
                  user: User = Depends(require_roles(Role.estudiante))):
    """Comprueba una respuesta sin cerrar el intento. Cada comprobación fallida suma un error."""
    attempt = _own_open_attempt(db, attempt_id, user)
    if not attempt.task_key:
        raise HTTPException(422, "Esta actividad no tiene calificación automática")
    verdict = grading.grade(attempt.task_key, data.answer)
    if not verdict.ok:
        attempt.errors += 1
    db.add(Event(user_id=user.id, attempt_id=attempt.id, lab_key=attempt.activity.lab_key,
                 event_type=EventType.ejecucion if verdict.ok else EventType.error,
                 payload={"op": "comprobar", "ok": verdict.ok, "message": verdict.message,
                          "answer": data.answer}))
    db.commit()
    return CheckOut(ok=verdict.ok, message=verdict.message, errors=attempt.errors)


@router.post("/{attempt_id}/submit", response_model=AttemptOut)
def submit_attempt(attempt_id: int, data: AttemptSubmit, db: Session = Depends(get_db),
                   user: User = Depends(require_roles(Role.estudiante))):
    attempt = _own_open_attempt(db, attempt_id, user)

    if attempt.task_key:
        # Calificación en el servidor: el cliente no puede fijar puntaje ni errores.
        if data.score is not None:
            raise HTTPException(422, "Esta actividad la califica el servidor: envía `answer`, no `score`")
        if data.answer is None:
            raise HTTPException(422, "Falta `answer` con la respuesta del estudiante")
        verdict = grading.grade(attempt.task_key, data.answer)
        score = round(verdict.ratio * attempt.max_score, 2)
        errors = attempt.errors + (0 if verdict.ok else 1)
        result = {"task_key": attempt.task_key, "task": attempt.task_text, "answer": data.answer,
                  "verified": verdict.ok, "message": verdict.message, "detail": verdict.detail,
                  "checker": grading.CHECKER_VERSION}
    else:
        if data.score is None:
            raise HTTPException(422, "Falta `score`: esta actividad no tiene calificación automática")
        if data.score > attempt.max_score:
            raise HTTPException(422, f"score no puede exceder {attempt.max_score}")
        score, errors, result = round(data.score, 2), data.errors, data.result

    now = utcnow()
    attempt.status = AttemptStatus.enviado
    attempt.finished_at = now
    attempt.score = score
    attempt.errors = errors
    attempt.result = result
    attempt.success = score >= get_pass_ratio(db) * attempt.max_score
    attempt.duration_seconds = max(0, int((now - as_utc(attempt.started_at)).total_seconds()))
    lab = attempt.activity.lab_key
    db.add(Event(user_id=user.id, attempt_id=attempt.id, lab_key=lab, event_type=EventType.envio,
                 payload={"score": score, "max_score": attempt.max_score,
                          "errors": errors, "success": attempt.success}))
    db.add(Event(user_id=user.id, attempt_id=attempt.id, lab_key=lab, event_type=EventType.practica_fin,
                 payload={"duration_seconds": attempt.duration_seconds}))
    db.commit()
    return attempt


def _can_see(db: Session, user: User, attempt: Attempt) -> bool:
    if user.role == Role.admin:
        return True
    if user.role == Role.estudiante:
        return attempt.student_id == user.id
    return attempt.assignment.group.teacher_id == user.id


@router.get("", response_model=list[AttemptOut])
def list_attempts(group_id: Optional[int] = None, student_id: Optional[int] = None,
                  assignment_id: Optional[int] = None, status: Optional[AttemptStatus] = None,
                  limit: int = 100, offset: int = 0, db: Session = Depends(get_db),
                  user: User = Depends(get_current_user)):
    stmt = select(Attempt).order_by(Attempt.id.desc())
    if user.role == Role.estudiante:
        stmt = stmt.where(Attempt.student_id == user.id)
    elif user.role == Role.docente:
        stmt = (stmt.join(PracticeAssignment, PracticeAssignment.id == Attempt.assignment_id)
                .join(Group, Group.id == PracticeAssignment.group_id).where(Group.teacher_id == user.id))
    if group_id:
        stmt = stmt.where(Attempt.assignment_id.in_(
            select(PracticeAssignment.id).where(PracticeAssignment.group_id == group_id)))
    if student_id:
        stmt = stmt.where(Attempt.student_id == student_id)
    if assignment_id:
        stmt = stmt.where(Attempt.assignment_id == assignment_id)
    if status:
        stmt = stmt.where(Attempt.status == status)
    return db.scalars(stmt.limit(min(limit, 500)).offset(offset)).all()


@router.get("/{attempt_id}", response_model=AttemptOut)
def get_attempt(attempt_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    attempt = db.get(Attempt, attempt_id)
    if attempt is None or not _can_see(db, user, attempt):
        raise HTTPException(404, "Intento no encontrado")
    return attempt
