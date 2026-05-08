 from __future__ import annotations
 
 from pathlib import Path
 
 from fastapi import APIRouter, Depends, HTTPException
 from sqlmodel.ext.asyncio.session import AsyncSession
 
 from app.models.db import Run
 from app.services.db import get_session
 
 
 router = APIRouter(prefix="/runs", tags=["runs"])
 
 
 @router.get("/{run_id}")
 async def get_run(run_id: int, session: AsyncSession = Depends(get_session)):
     run = await session.get(Run, run_id)
     if not run:
         raise HTTPException(status_code=404, detail="run_not_found")
 
     def read_file(p: str | None) -> str:
         if not p:
             return ""
         fp = Path(p)
         if not fp.exists():
             return ""
         return fp.read_text(encoding="utf-8", errors="replace")
 
     return {
         "id": run.id,
         "kind": run.kind,
         "target": run.target,
         "command": run.command,
         "status": run.status,
         "started_at": run.started_at,
         "finished_at": run.finished_at,
         "exit_code": run.exit_code,
         "stdout": read_file(run.stdout_path),
         "stderr": read_file(run.stderr_path),
     }
