 from __future__ import annotations
 
 from pathlib import Path
 
 from fastapi import APIRouter, Depends, HTTPException
 from pydantic import BaseModel
 from sqlmodel.ext.asyncio.session import AsyncSession
 
 from app.core.config import load_clients_config, settings
from app.services.client_overrides import get_override
 from app.services.db import get_session
 from app.services.pipeline_runner import run_python_pipeline, start_bat_pipeline
 
 
 router = APIRouter(prefix="/pipeline", tags=["pipeline"])
 
 
 class RunPipelineRequest(BaseModel):
     client: str
 
 
 def _client_cfg(client_key: str) -> dict:
     cfg = load_clients_config(settings.clients_config_path).get("CLIENTS", {})
     if client_key not in cfg:
         raise HTTPException(status_code=404, detail="client_not_found")
     return cfg[client_key]
 
 
 @router.post("/run/python")
 async def run_python(req: RunPipelineRequest, session: AsyncSession = Depends(get_session)):
     cfg = _client_cfg(req.client)
     root = Path(cfg.get("root", ".")).expanduser()
     pipeline_script = cfg.get("pipeline_script")
     if not pipeline_script:
         raise HTTPException(status_code=400, detail="pipeline_script_missing")
     command = [cfg.get("python", "python3"), pipeline_script]
     return await run_python_pipeline(session, client_key=req.client, cwd=root, command=command)
 
 
 @router.post("/run/bat")
 async def run_bat(req: RunPipelineRequest, session: AsyncSession = Depends(get_session)):
     cfg = _client_cfg(req.client)
     root = Path(cfg.get("root", ".")).expanduser()
    ov = await get_override(session, req.client)
    bat = (ov.bat_path if ov and ov.bat_path else None) or cfg.get("bat")
     if not bat:
         raise HTTPException(status_code=400, detail="bat_missing")
     return await start_bat_pipeline(session, client_key=req.client, cwd=root, bat_path=Path(bat).expanduser())
