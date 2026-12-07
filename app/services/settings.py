from typing import Optional

from sqlalchemy.orm import Session

from ..core.config import settings as env
from ..core.timeutil import utcnow
from ..models import SystemSettings


def get_pass_ratio(db: Session) -> float:
    """Fracción del puntaje máximo para aprobar: la guardada por el administrador o la del .env."""
    row = db.get(SystemSettings, 1)
    return row.pass_ratio if row else env.pass_ratio


def get_settings_row(db: Session) -> Optional[SystemSettings]:
    return db.get(SystemSettings, 1)


def update_pass_ratio(db: Session, value: float, admin_id: int) -> SystemSettings:
    row = db.get(SystemSettings, 1)
    if row is None:
        row = SystemSettings(id=1, pass_ratio=value)
        db.add(row)
    row.pass_ratio = round(value, 3)
    row.updated_at = utcnow()
    row.updated_by = admin_id
    db.commit()
    return row
