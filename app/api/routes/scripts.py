 from __future__ import annotations
 
 from fastapi import APIRouter, Depends, HTTPException
 from pydantic import BaseModel
 from sqlmodel.ext.asyncio.session import AsyncSession
 
 from app.services.db import get_session
 from app.services.script_registry import add_script, delete_script, list_scripts, run_script
 
 
 router = APIRouter(prefix="/scripts", tags=["scripts"])
 
 
 class AddScriptRequest(BaseModel):
     name: str
     path: str
     type: str = "python"
 
 
 @router.get("")
 async def get_scripts(session: AsyncSession = Depends(get_session)):
     return await list_scripts(session)
 
 
 @router.post("")
 async def create_script(req: AddScriptRequest, session: AsyncSession = Depends(get_session)):
     return await add_script(session, name=req.name, path=req.path, type=req.type)
 
 
 @router.delete("/{script_id}")
 async def remove_script(script_id: int, session: AsyncSession = Depends(get_session)):
     await delete_script(session, script_id=script_id)
     return {"ok": True}
 
 
 @router.post("/run/{script_id}")
 async def run(script_id: int, session: AsyncSession = Depends(get_session)):
     res = await run_script(session, script_id=script_id)
     if "error" in res:
         raise HTTPException(status_code=404, detail="script_not_found")
     return res
