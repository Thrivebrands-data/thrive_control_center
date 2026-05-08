 from __future__ import annotations
 
 from pathlib import Path
 
 from fastapi import APIRouter, HTTPException
 from pydantic import BaseModel
 
 from app.core.config import load_clients_config, settings
 from app.services.log_parser import parse_log_file
 
 
 router = APIRouter(prefix="/logs", tags=["logs"])
 
 
 def _client_cfg(client_key: str) -> dict:
     cfg = load_clients_config(settings.clients_config_path).get("CLIENTS", {})
     if client_key not in cfg:
         raise HTTPException(status_code=404, detail="client_not_found")
     return cfg[client_key]
 
 
 @router.get("/parsed")
 async def parsed(client: str):
     cfg = _client_cfg(client)
     log_path = cfg.get("log_path")
     if not log_path:
         raise HTTPException(status_code=400, detail="log_path_missing")
     return parse_log_file(Path(log_path).expanduser())
 
 
 @router.get("/tail")
 async def tail(client: str, lines: int = 100):
     cfg = _client_cfg(client)
     log_path = cfg.get("log_path")
     if not log_path:
         raise HTTPException(status_code=400, detail="log_path_missing")
     p = Path(log_path).expanduser()
     if not p.exists():
         return {"lines": [], "meta": {"error": "log_not_found"}}
     raw_lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
     lines = max(1, min(int(lines), 2000))
     return {"lines": raw_lines[-lines:], "meta": {"path": str(p), "total_lines": len(raw_lines)}}
