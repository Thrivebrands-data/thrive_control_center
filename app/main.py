from __future__ import annotations
 
from contextlib import asynccontextmanager
 
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
 
from app.api.routes.clients import router as clients_router
from app.api.routes.logs import router as logs_router
from app.api.routes.mysql import router as mysql_router
from app.api.routes.pipeline import router as pipeline_router
from app.api.routes.projects import router as projects_router
from app.api.routes.runs import router as runs_router
from app.api.routes.scripts import router as scripts_router
from app.core.config import parse_origins, settings
from app.services.db import init_db
 
 
@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.ensure_dirs()
    await init_db()
    yield
 
 
app = FastAPI(title=settings.app_name, lifespan=lifespan)
 
app.add_middleware(
    CORSMiddleware,
    allow_origins=parse_origins(settings.cors_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
 
app.include_router(clients_router)
app.include_router(pipeline_router)
app.include_router(logs_router)
app.include_router(projects_router)
app.include_router(scripts_router)
app.include_router(mysql_router)
app.include_router(runs_router)
 
 
@app.get("/health")
async def health():
    return {"ok": True, "name": settings.app_name}
