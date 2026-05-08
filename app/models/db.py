 from __future__ import annotations
 
 from datetime import datetime
 from typing import Optional
 
 from sqlmodel import Field, SQLModel
 
 
 class Script(SQLModel, table=True):
     __tablename__ = "scripts"
 
     id: Optional[int] = Field(default=None, primary_key=True)
     name: str
     path: str
     type: str = "python"  # python | notebook | other
     created_at: datetime = Field(default_factory=datetime.utcnow)
     last_run_at: Optional[datetime] = None
     last_status: Optional[str] = None  # success | failed | running
 
 
 class Run(SQLModel, table=True):
     __tablename__ = "runs"
 
     id: Optional[int] = Field(default=None, primary_key=True)
     kind: str  # pipeline_python | pipeline_bat | script
     target: str  # client key or script id
     command: str
     status: str = "started"  # started | running | success | failed
     started_at: datetime = Field(default_factory=datetime.utcnow)
     finished_at: Optional[datetime] = None
     stdout_path: Optional[str] = None
     stderr_path: Optional[str] = None
     exit_code: Optional[int] = None


class ClientOverride(SQLModel, table=True):
    __tablename__ = "client_overrides"

    client_key: str = Field(primary_key=True)
    bat_path: Optional[str] = None
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Project(SQLModel, table=True):
    __tablename__ = "projects"

    id: Optional[int] = Field(default=None, primary_key=True)
    tab: str  # Live | Inactive | Down | Pipeline
    project: str
    task_features: str
    phase: Optional[str] = None
    department: Optional[str] = None
    req_ref: Optional[str] = None
    status: Optional[str] = None
    remark: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
