 from __future__ import annotations
 
 import re
 from pathlib import Path
 from typing import Any
 
 
 def _parse_kv_block(lines: list[str]) -> dict[str, Any]:
     out: dict[str, Any] = {}
     for line in lines:
         if ":" not in line:
             continue
         k, v = line.split(":", 1)
         key = k.strip().lower().replace(" ", "_")
         val = v.strip()
         if re.fullmatch(r"-?\d+", val):
             out[key] = int(val)
         elif re.fullmatch(r"-?\d+\.\d+", val):
             out[key] = float(val)
         else:
             out[key] = val
     return out
 
 
 def parse_log_file(path: Path) -> dict[str, Any]:
     """
     Generic parser designed for extensibility.
 
     Looks for blocks like:
       STOCK DISTRIBUTION
       ...
 
       REPORT METRICS
       ...
 
       ORDERS SUMMARY
       ...
     """
     if not path.exists():
         return {"stock": {}, "reports": {}, "orders": {}, "meta": {"error": "log_not_found"}}
 
     text = path.read_text(encoding="utf-8", errors="replace")
     lines = [ln.rstrip("\n") for ln in text.splitlines()]
 
     def find_block(title: str) -> list[str]:
         title_re = re.compile(rf"^\s*{re.escape(title)}\s*$", re.IGNORECASE)
         idx = next((i for i, ln in enumerate(lines) if title_re.match(ln)), None)
         if idx is None:
             return []
         block: list[str] = []
         for ln in lines[idx + 1 :]:
             if ln.strip() == "":
                 if block:
                     break
                 continue
             if re.fullmatch(r"[A-Z0-9 _-]{6,}", ln.strip()) and ln.strip().upper() in {
                 "STOCK DISTRIBUTION",
                 "REPORT METRICS",
                 "ORDERS SUMMARY",
             }:
                 break
             block.append(ln)
         return block
 
     stock_lines = find_block("STOCK DISTRIBUTION")
     reports_lines = find_block("REPORT METRICS")
     orders_lines = find_block("ORDERS SUMMARY")
 
     return {
         "stock": _parse_kv_block(stock_lines),
         "reports": _parse_kv_block(reports_lines),
         "orders": _parse_kv_block(orders_lines),
         "meta": {"path": str(path)},
     }
