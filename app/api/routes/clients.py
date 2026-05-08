 from __future__ import annotations
 
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel.ext.asyncio.session import AsyncSession
 
 from app.core.config import load_clients_config, settings
from app.services.client_overrides import list_overrides, set_bat_path
from app.services.db import get_session
 
 
 router = APIRouter(tags=["clients"])
 
 
 @router.get("/clients")
 async def get_clients():
     cfg = load_clients_config(settings.clients_config_path).get("CLIENTS", {})
     return {"clients": cfg}


@router.get("/clients/overrides")
async def get_overrides(session: AsyncSession = Depends(get_session)):
    items = await list_overrides(session)
    return {"overrides": {it.client_key: {"bat_path": it.bat_path, "updated_at": it.updated_at} for it in items}}


class SetBatPathRequest(BaseModel):
    client: str
    bat_path: str | None = None


@router.post("/clients/overrides/bat")
async def set_bat(req: SetBatPathRequest, session: AsyncSession = Depends(get_session)):
    clients = load_clients_config(settings.clients_config_path).get("CLIENTS", {})
    if req.client not in clients:
        raise HTTPException(status_code=404, detail="client_not_found")
    ov = await set_bat_path(session, req.client, req.bat_path)
    return {"client": ov.client_key, "bat_path": ov.bat_path, "updated_at": ov.updated_at}
