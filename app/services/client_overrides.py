 from __future__ import annotations
 
 from sqlmodel import select
 from sqlmodel.ext.asyncio.session import AsyncSession
 
 from app.models.db import ClientOverride
 
 
 async def get_override(session: AsyncSession, client_key: str) -> ClientOverride | None:
     return await session.get(ClientOverride, client_key)
 
 
 async def set_bat_path(session: AsyncSession, client_key: str, bat_path: str | None) -> ClientOverride:
     existing = await session.get(ClientOverride, client_key)
     if existing:
         existing.bat_path = bat_path
         session.add(existing)
         await session.commit()
         await session.refresh(existing)
         return existing
 
     ov = ClientOverride(client_key=client_key, bat_path=bat_path)
     session.add(ov)
     await session.commit()
     await session.refresh(ov)
     return ov
 
 
 async def list_overrides(session: AsyncSession) -> list[ClientOverride]:
     res = await session.exec(select(ClientOverride))
     return list(res.all())
