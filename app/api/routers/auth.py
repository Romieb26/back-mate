from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...core.config import settings
from ...core.database import get_db
from ...core.ratelimit import LoginLimiter
from ...core.security import DUMMY_HASH, create_access_token, verify_password
from ...models import Event, EventType, User
from ...schemas import LoginIn, TokenOut, UserOut
from ..deps import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])
limiter = LoginLimiter(settings.login_max_failures, settings.login_window_seconds)        # por correo
ip_limiter = LoginLimiter(settings.login_max_failures_ip, settings.login_window_seconds)  # por IP


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, request: Request, db: Session = Depends(get_db)):
    email = data.email.lower()
    ip = request.client.host if request.client else "?"
    wait = max(limiter.retry_after(email), ip_limiter.retry_after(ip))
    if wait:
        raise HTTPException(429, f"Demasiados intentos fallidos. Intenta de nuevo en {wait} s.",
                            headers={"Retry-After": str(wait)})
    user = db.scalar(select(User).where(User.email == email))
    if user is None:
        verify_password(data.password, DUMMY_HASH)  # iguala tiempos de respuesta
    if user is None or not user.is_active or not verify_password(data.password, user.password_hash):
        limiter.fail(email)
        ip_limiter.fail(ip)
        raise HTTPException(401, "Credenciales inválidas")
    limiter.success(email)
    db.add(Event(user_id=user.id, event_type=EventType.acceso, payload={}))
    db.commit()
    return TokenOut(access_token=create_access_token(user), user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
