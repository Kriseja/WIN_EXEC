from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List


class HistoryStore:
    def __init__(self) -> None:
        self.path = Path.home() / ".winexec_history.json"
        if not self.path.exists():
            self.path.write_text("[]", encoding="utf-8")

    def list_runs(self) -> List[Dict[str, Any]]:
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except Exception:
            return []

    def record_run(
        self,
        plugin_name: str,
        input_files: List[Path],
        output_dir: Path,
        result_summary: str,
    ) -> None:
        runs = self.list_runs()
        runs.append(
            {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "plugin_name": plugin_name,
                "input_files": [str(p) for p in input_files],
                "output_dir": str(output_dir),
                "result": result_summary,
            }
        )
        self.path.write_text(json.dumps(runs, ensure_ascii=False, indent=2), encoding="utf-8")


