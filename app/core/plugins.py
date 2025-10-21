from __future__ import annotations

import importlib.util
import json
import runpy
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

from app.ui.views.plugins_view import DiscoveredPlugin


PLUGIN_FILENAME = "plugin.py"
MANIFEST_FILENAME = "plugin.json"


def _discover_from_root(root: Path) -> List[DiscoveredPlugin]:
    plugins: List[DiscoveredPlugin] = []
    if not root.exists():
        return plugins
    for candidate in root.rglob(MANIFEST_FILENAME):
        manifest_path = candidate
        module_path = manifest_path.parent / PLUGIN_FILENAME
        if not module_path.exists():
            continue
        try:
            meta = json.loads(manifest_path.read_text(encoding="utf-8"))
            name = str(meta.get("name", manifest_path.parent.name))
            version = str(meta.get("version", "0.0.0"))
            params_schema = meta.get("params")
            plugins.append(
                DiscoveredPlugin(
                    name=name,
                    version=version,
                    module_path=module_path,
                    params_schema=params_schema,
                )
            )
        except Exception:
            continue
    return plugins


def discover_plugins_on_drive(drive_root: Path) -> List[DiscoveredPlugin]:
    return _discover_from_root(drive_root)


def discover_plugins_in_directory(directory: Path) -> List[DiscoveredPlugin]:
    return _discover_from_root(directory)


def execute_plugin(
    module_path: Path,
    input_files: List[Path],
    params: Dict,
    output_dir: Path,
) -> str:
    # Execute plugin in-process by loading module and calling run(inputs, params, output_dir)
    spec = importlib.util.spec_from_file_location("usb_plugin", module_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Impossible de charger le plugin.")
    module = importlib.util.module_from_spec(spec)
    sys.modules["usb_plugin"] = module
    spec.loader.exec_module(module)  # type: ignore[assignment]

    if not hasattr(module, "run"):
        raise RuntimeError("Le plugin ne définit pas la fonction run(inputs, params, output_dir).")

    run_fn = getattr(module, "run")
    result = run_fn(input_files, params, output_dir)
    return str(result) if result is not None else "OK"


