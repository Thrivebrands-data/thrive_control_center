 from __future__ import annotations
 
 from pathlib import Path
 from typing import Any, Literal
 
 from pydantic import Field
 from pydantic_settings import BaseSettings, SettingsConfigDict
 
 
 class Settings(BaseSettings):
     model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
 
     app_name: str = "Thrive Control Center"
     env: Literal["dev", "prod", "test"] = "dev"
     cors_origins: str = Field(default="http://localhost:3000")
 
     data_dir: Path = Field(default=Path("./data"))
     sqlite_path: Path = Field(default=Path("./data/registry.db"))
     runs_dir: Path = Field(default=Path("./data/runs"))
 
     clients_config_path: Path = Field(default=Path("./clients.yaml"))
 
     # MySQL env fallback
     mysql_host: str | None = None
     mysql_user: str | None = None
     mysql_password: str | None = None
     mysql_db: str | None = None
     mysql_port: int = 3306
 
     # Scripts
     launch_scripts_in_terminal: bool = False
 
     def ensure_dirs(self) -> None:
         self.data_dir.mkdir(parents=True, exist_ok=True)
         self.runs_dir.mkdir(parents=True, exist_ok=True)
 
 
 settings = Settings()
 
 
 def parse_origins(origins: str) -> list[str]:
     return [o.strip() for o in origins.split(",") if o.strip()]
 
 
 def load_clients_config(path: Path) -> dict[str, Any]:
     if not path.exists():
         return {}
 
     suffix = path.suffix.lower()
     if suffix in {".yaml", ".yml"}:
         import yaml
 
         return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
     if suffix == ".json":
         import json
 
         return json.loads(path.read_text(encoding="utf-8")) or {}
 
     raise ValueError(f"Unsupported clients config extension: {suffix}")
