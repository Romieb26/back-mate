from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.router import api_router
from .core.config import settings

app = FastAPI(title="LIMD API", version="0.3.0",
              description="Backend del Laboratorio Interactivo de Matemáticas Discretas")

app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list,
                   allow_methods=["*"], allow_headers=["*"])

app.include_router(api_router)


@app.get("/health", tags=["sistema"])
def health():
    return {"status": "ok"}
