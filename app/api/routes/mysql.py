 from __future__ import annotations
 
 from fastapi import APIRouter, Depends, HTTPException
 from pydantic import BaseModel
 from sqlmodel.ext.asyncio.session import AsyncSession
 
 from app.services.db import get_session
 from app.services.mysql_service import get_mysql_config, list_tables, save_mysql_config, test_connection
 
 
 router = APIRouter(prefix="/mysql", tags=["mysql"])
 
 
 class MySQLConnectRequest(BaseModel):
     host: str
     user: str
     password: str
     db: str
     port: int = 3306
 
 
 @router.post("/connect")
 async def connect(req: MySQLConnectRequest, session: AsyncSession = Depends(get_session)):
     cfg = {"host": req.host, "user": req.user, "password": req.password, "db": req.db, "port": req.port}
     try:
         test_connection(cfg)
     except Exception as e:
         raise HTTPException(status_code=400, detail=f"mysql_connection_failed: {e}")
     await save_mysql_config(session, host=req.host, user=req.user, password=req.password, db=req.db, port=req.port)
     return {"ok": True}
 
 
 @router.get("/tables")
 async def tables(session: AsyncSession = Depends(get_session)):
     cfg = await get_mysql_config(session)
     if not cfg:
         raise HTTPException(status_code=400, detail="mysql_not_configured")
     try:
         return {"tables": list_tables(cfg)}
     except Exception as e:
         raise HTTPException(status_code=400, detail=f"mysql_list_tables_failed: {e}")
