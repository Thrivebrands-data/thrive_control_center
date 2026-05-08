 from __future__ import annotations
 
 import asyncio
 import os
 import shlex
 import subprocess
 from datetime import datetime
 from pathlib import Path
 
 from sqlmodel import select
 from sqlmodel.ext.asyncio.session import AsyncSession
 
 from app.core.config import settings
 from app.models.db import Run
 
 
 def _safe_env(extra: dict[str, str] | None = None) -> dict[str, str]:
     env = dict(os.environ)
     if extra:
         env.update(extra)
     return env
 
 
 async def run_python_pipeline(
     session: AsyncSession,
     *,
     client_key: str,
     cwd: Path,
     command: list[str],
     env: dict[str, str] | None = None,
 ) -> dict:
     settings.ensure_dirs()
     run = Run(kind="pipeline_python", target=client_key, command=" ".join(map(shlex.quote, command)), status="running")
     session.add(run)
     await session.commit()
     await session.refresh(run)
 
     stdout_path = settings.runs_dir / f"run_{run.id}_stdout.txt"
     stderr_path = settings.runs_dir / f"run_{run.id}_stderr.txt"
 
     def _exec() -> subprocess.CompletedProcess[str]:
         return subprocess.run(
             command,
             cwd=str(cwd),
             env=_safe_env(env),
             text=True,
             capture_output=True,
             check=False,
         )
 
     result = await asyncio.to_thread(_exec)
     stdout_path.write_text(result.stdout or "", encoding="utf-8")
     stderr_path.write_text(result.stderr or "", encoding="utf-8")
 
     run.status = "success" if result.returncode == 0 else "failed"
     run.exit_code = result.returncode
     run.finished_at = datetime.utcnow()
     run.stdout_path = stdout_path.as_posix()
     run.stderr_path = stderr_path.as_posix()
     session.add(run)
     await session.commit()
 
     return {
         "run_id": run.id,
         "status": run.status,
         "exit_code": run.exit_code,
         "stdout": result.stdout,
         "stderr": result.stderr,
     }
 
 
 async def start_bat_pipeline(
     session: AsyncSession,
     *,
     client_key: str,
     cwd: Path,
     bat_path: Path,
     env: dict[str, str] | None = None,
 ) -> dict:
     settings.ensure_dirs()
     run = Run(kind="pipeline_bat", target=client_key, command=str(bat_path), status="started")
     session.add(run)
     await session.commit()
     await session.refresh(run)
 
     stdout_path = settings.runs_dir / f"run_{run.id}_stdout.txt"
     stderr_path = settings.runs_dir / f"run_{run.id}_stderr.txt"
 
     stdout_f = open(stdout_path, "w", encoding="utf-8")
     stderr_f = open(stderr_path, "w", encoding="utf-8")
 
     # Windows .bat: requires shell=True / cmd.exe. On mac/linux, treat as executable script.
     if os.name == "nt":
         popen_args = ["cmd.exe", "/c", str(bat_path)]
         shell = False
     else:
         popen_args = [str(bat_path)]
         shell = False
 
     proc = subprocess.Popen(
         popen_args,
         cwd=str(cwd),
         env=_safe_env(env),
         stdout=stdout_f,
         stderr=stderr_f,
         text=True,
         shell=shell,
     )
 
     run.status = "running"
     run.stdout_path = stdout_path.as_posix()
     run.stderr_path = stderr_path.as_posix()
     run.exit_code = None
     session.add(run)
     await session.commit()
 
     async def _watch() -> None:
         try:
             rc = await asyncio.to_thread(proc.wait)
             run_in_db = (await session.exec(select(Run).where(Run.id == run.id))).one()
             run_in_db.exit_code = rc
             run_in_db.status = "success" if rc == 0 else "failed"
             run_in_db.finished_at = datetime.utcnow()
             session.add(run_in_db)
             await session.commit()
         finally:
             try:
                 stdout_f.close()
                 stderr_f.close()
             except Exception:
                 pass
 
     asyncio.create_task(_watch())
     return {"run_id": run.id, "status": "started"}
