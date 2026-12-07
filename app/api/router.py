"""Une todos los routers de la API (el orden define el de la documentación OpenAPI)."""
from fastapi import APIRouter

from .routers import academic, assistances, attempts, auth, events, metrics, practices, settings, users

api_router = APIRouter()
for router in (auth.router, users.router, academic.subjects, academic.periods, academic.groups,
               practices.router, attempts.router, events.router, assistances.router, metrics.router, settings.router):
    api_router.include_router(router)
