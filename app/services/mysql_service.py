 from __future__ import annotations
 
 from typing import Any
 
 import mysql.connector
 from sqlmodel import select
 from sqlmodel.ext.asyncio.session import AsyncSession
 
 from app.core.config import settings
 from app.models.mysql_config import MySQLConfig
 
 
 async def save_mysql_config(
     session: AsyncSession, *, host: str, user: str, password: str, db: str, port: int
 ) -> MySQLConfig:
     cfg = await session.get(MySQLConfig, 1)
     if cfg:
         cfg.host = host
         cfg.user = user
         cfg.password = password
         cfg.db = db
         cfg.port = port
     else:
         cfg = MySQLConfig(id=1, host=host, user=user, password=password, db=db, port=port)
     session.add(cfg)
     await session.commit()
     await session.refresh(cfg)
     return cfg
 
 
 async def get_mysql_config(session: AsyncSession) -> dict[str, Any] | None:
     cfg = await session.get(MySQLConfig, 1)
     if cfg:
         return {"host": cfg.host, "user": cfg.user, "password": cfg.password, "db": cfg.db, "port": cfg.port}
 
     # env fallback
     if settings.mysql_host and settings.mysql_user and settings.mysql_password and settings.mysql_db:
         return {
             "host": settings.mysql_host,
             "user": settings.mysql_user,
             "password": settings.mysql_password,
             "db": settings.mysql_db,
             "port": settings.mysql_port,
         }
 
     return None
 
 
 def test_connection(cfg: dict[str, Any]) -> None:
     conn = mysql.connector.connect(
         host=cfg["host"],
         user=cfg["user"],
         password=cfg["password"],
         database=cfg["db"],
         port=int(cfg.get("port", 3306)),
         connection_timeout=5,
     )
     conn.close()
 
 
 def list_tables(cfg: dict[str, Any]) -> list[str]:
     conn = mysql.connector.connect(
         host=cfg["host"],
         user=cfg["user"],
         password=cfg["password"],
         database=cfg["db"],
         port=int(cfg.get("port", 3306)),
     )
     try:
         cur = conn.cursor()
         cur.execute("SHOW TABLES;")
         rows = cur.fetchall()
         return [r[0] for r in rows]
     finally:
         conn.close()
