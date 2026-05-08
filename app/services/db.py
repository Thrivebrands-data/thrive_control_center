 from __future__ import annotations
 
 from sqlmodel import SQLModel
 from sqlmodel.ext.asyncio.session import AsyncSession
 from sqlmodel.ext.asyncio.session import create_async_engine
 
 from app.core.config import settings
 
 
 engine = create_async_engine(
     f"sqlite+aiosqlite:///{settings.sqlite_path.as_posix()}",
     echo=False,
     connect_args={"check_same_thread": False},
 )
 
 
 async def init_db() -> None:
     async with engine.begin() as conn:
         await conn.run_sync(SQLModel.metadata.create_all)
 
 
 async def get_session() -> AsyncSession:
     async with AsyncSession(engine) as session:
         yield session
