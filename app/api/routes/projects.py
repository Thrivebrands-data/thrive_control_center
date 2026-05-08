from __future__ import annotations
 
from datetime import datetime
 
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
 
from app.models.db import Project
from app.services.db import get_session
 
 
router = APIRouter(prefix="/projects", tags=["projects"])
 
 
VALID_TABS = {"Live", "Inactive", "Down", "Pipeline"}
 
 
class ProjectCreate(BaseModel):
     tab: str = Field(..., description="Live | Inactive | Down | Pipeline")
     project: str
     task_features: str
     phase: str | None = None
     department: str | None = None
     req_ref: str | None = None
     status: str | None = None
     remark: str | None = None
 
 
class ProjectUpdate(BaseModel):
     tab: str | None = None
     project: str | None = None
     task_features: str | None = None
     phase: str | None = None
     department: str | None = None
     req_ref: str | None = None
     status: str | None = None
     remark: str | None = None
 
 
def _validate_tab(tab: str) -> None:
     if tab not in VALID_TABS:
         raise HTTPException(status_code=400, detail="invalid_tab")
 
 
@router.get("")
async def list_projects(tab: str | None = None, session: AsyncSession = Depends(get_session)):
     stmt = select(Project).order_by(Project.updated_at.desc())
     if tab:
         _validate_tab(tab)
         stmt = stmt.where(Project.tab == tab)
     res = await session.exec(stmt)
     return list(res.all())
 
 
@router.post("")
async def create_project(payload: ProjectCreate, session: AsyncSession = Depends(get_session)):
     _validate_tab(payload.tab)
     item = Project(
         tab=payload.tab,
         project=payload.project,
         task_features=payload.task_features,
         phase=payload.phase,
         department=payload.department,
         req_ref=payload.req_ref,
         status=payload.status,
         remark=payload.remark,
         created_at=datetime.utcnow(),
         updated_at=datetime.utcnow(),
     )
     session.add(item)
     await session.commit()
     await session.refresh(item)
     return item
 
 
@router.put("/{project_id}")
async def update_project(project_id: int, payload: ProjectUpdate, session: AsyncSession = Depends(get_session)):
     item = await session.get(Project, project_id)
     if not item:
         raise HTTPException(status_code=404, detail="project_not_found")
 
     data = payload.model_dump(exclude_unset=True)
     if "tab" in data and data["tab"] is not None:
         _validate_tab(data["tab"])
 
     for k, v in data.items():
         setattr(item, k, v)
     item.updated_at = datetime.utcnow()
 
     session.add(item)
     await session.commit()
     await session.refresh(item)
     return item
 
 
@router.delete("/{project_id}")
async def delete_project(project_id: int, session: AsyncSession = Depends(get_session)):
     item = await session.get(Project, project_id)
     if not item:
         raise HTTPException(status_code=404, detail="project_not_found")
     await session.delete(item)
     await session.commit()
     return {"ok": True}
