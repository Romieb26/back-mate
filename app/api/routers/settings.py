from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ...core.config import settings as env
from ...core.database import get_db
from ...models import Role, User
from ...schemas import SettingsOut, SettingsUpdate
from ...services import settings as service
from ..deps import require_roles

router = APIRouter(prefix="/settings", tags=["configuración"])
AdminOnly = Depends(require_roles(Role.admin))


def _out(db: Session) -> SettingsOut:
    row = service.get_settings_row(db)
    return SettingsOut(pass_ratio=service.get_pass_ratio(db), default_pass_ratio=env.pass_ratio,
                       updated_at=row.updated_at if row else None)


@router.get("", response_model=SettingsOut)
def get_settings(db: Session = Depends(get_db), _: User = AdminOnly):
    return _out(db)


@router.patch("", response_model=SettingsOut)
def update_settings(data: SettingsUpdate, db: Session = Depends(get_db), admin: User = AdminOnly):
    """Cambia el porcentaje para aprobar. Aplica a los intentos que se envíen a partir de ahora."""
    service.update_pass_ratio(db, data.pass_ratio, admin.id)
    return _out(db)
