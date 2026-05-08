 from __future__ import annotations
 
 import asyncio
 import os
 import platform
 import shlex
 import subprocess
 from datetime import datetime
 from pathlib import Path
 
 from sqlmodel import select
 from sqlmodel.ext.asyncio.session import AsyncSession
 
 from app.core.config import settings
 from app.models.db import Run, Script
 
 
 async def list_scripts(session: AsyncSession) -> list[Script]:
     res = await session.exec(select(Script).order_by(Script.created_at.desc()))
     return list(res.all())
 
 
 async def add_script(session: AsyncSession, *, name: str, path: str, type: str) -> Script:
     script = Script(name=name, path=path, type=type)
     session.add(script)
     await session.commit()
     await session.refresh(script)
     return script
 
 
 async def delete_script(session: AsyncSession, *, script_id: int) -> None:
     script = await session.get(Script, script_id)
     if not script:
         return
     await session.delete(script)
     await session.commit()
 
 
 def _launch_in_terminal(command: str, cwd: str | None = None) -> None:
     system = platform.system().lower()
     if system == "darwin":
         # macOS Terminal via AppleScript
         osa = f'''
 tell application "Terminal"
   activate
   do script {shlex.quote(f"cd {shlex.quote(cwd or os.getcwd())} && {command}")}
 end tell
 '''
         subprocess.Popen(["osascript", "-e", osa])
         return
     if system == "windows":
         subprocess.Popen(["cmd.exe", "/c", "start", "cmd.exe", "/k", command], cwd=cwd or None)
         return
     # linux
     subprocess.Popen(["x-terminal-emulator", "-e", command], cwd=cwd or None)
 
 
 async def run_script(session: AsyncSession, *, script_id: int) -> dict:
     script = await session.get(Script, script_id)
     if not script:
         return {"error": "not_found"}
 
     settings.ensure_dirs()
     run = Run(kind="script", target=str(script_id), command=script.path, status="started")
     session.add(run)
     await session.commit()
     await session.refresh(run)
 
     stdout_path = settings.runs_dir / f"run_{run.id}_stdout.txt"
     stderr_path = settings.runs_dir / f"run_{run.id}_stderr.txt"
 
     path = Path(script.path).expanduser()
     cwd = str(path.parent) if path.parent.exists() else None
 
     if settings.launch_scripts_in_terminal:
         if script.type == "python":
             cmd = " ".join(map(shlex.quote, [os.environ.get("PYTHON", "python3"), str(path)]))
         else:
             cmd = shlex.quote(str(path))
         _launch_in_terminal(cmd, cwd=cwd)
 
         script.last_run_at = datetime.utcnow()
         script.last_status = "running"
         session.add(script)
         await session.commit()
         return {"run_id": run.id, "status": "started", "launched_in_terminal": True}
 
     stdout_f = open(stdout_path, "w", encoding="utf-8")
     stderr_f = open(stderr_path, "w", encoding="utf-8")
 
     if script.type == "python":
         popen_args = [os.environ.get("PYTHON", "python3"), str(path)]
     else:
         popen_args = [str(path)]
 
     proc = subprocess.Popen(
         popen_args,
         cwd=cwd or None,
         stdout=stdout_f,
         stderr=stderr_f,
         text=True,
     )
 
     run.status = "running"
     run.stdout_path = stdout_path.as_posix()
     run.stderr_path = stderr_path.as_posix()
     session.add(run)
 
     script.last_run_at = datetime.utcnow()
     script.last_status = "running"
     session.add(script)
     await session.commit()
 
     async def _watch() -> None:
         try:
             rc = await asyncio.to_thread(proc.wait)
             run_in_db = await session.get(Run, run.id)
             if run_in_db:
                 run_in_db.exit_code = rc
                 run_in_db.status = "success" if rc == 0 else "failed"
                 run_in_db.finished_at = datetime.utcnow()
                 session.add(run_in_db)
 
             script_in_db = await session.get(Script, script_id)
             if script_in_db:
                 script_in_db.last_status = "success" if rc == 0 else "failed"
                 session.add(script_in_db)
 
             await session.commit()
         finally:
             try:
                 stdout_f.close()
                 stderr_f.close()
             except Exception:
                 pass
 
     asyncio.create_task(_watch())
     return {"run_id": run.id, "status": "started", "launched_in_terminal": False}
