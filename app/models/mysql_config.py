 from __future__ import annotations
 
 from datetime import datetime
 from typing import Optional
 
 from sqlmodel import Field, SQLModel
 
 
 class MySQLConfig(SQLModel, table=True):
     __tablename__ = "mysql_config"
 
     id: Optional[int] = Field(default=1, primary_key=True)
     host: str
     user: str
     password: str
     db: str
     port: int = 3306
     updated_at: datetime = Field(default_factory=datetime.utcnow)
