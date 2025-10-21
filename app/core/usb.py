from __future__ import annotations

import platform
import subprocess
from pathlib import Path
from typing import List


def find_removable_drives() -> List[Path]:
    system = platform.system().lower()
    if system == "windows":
        # Use wmic to list logical disks where DriveType=2 (removable)
        try:
            output = subprocess.check_output(
                [
                    "wmic",
                    "logicaldisk",
                    "where",
                    "drivetype=2",
                    "get",
                    "deviceid",
                ],
                text=True,
                shell=True,
            )
        except Exception:
            return []
        drives = []
        for line in output.splitlines():
            line = line.strip()
            if not line or line.lower().startswith("deviceid"):
                continue
            # Example: 'E:'
            drives.append(Path(f"{line}\\"))
        return drives
    elif system == "darwin":
        # On macOS, external volumes mount under /Volumes
        volumes = Path("/Volumes")
        if not volumes.exists():
            return []
        return [p for p in volumes.iterdir() if p.is_dir()]
    else:
        # Linux: check /media and /run/media
        candidates = [Path("/media"), Path("/run/media")] 
        found: List[Path] = []
        for base in candidates:
            if base.exists():
                for p in base.rglob("*"):
                    if p.is_dir():
                        found.append(p)
        return found


