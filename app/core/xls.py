from __future__ import annotations

from pathlib import Path
from typing import List

import pandas as pd


def read_excel_files(paths: List[Path]) -> List[pd.DataFrame]:
    frames: List[pd.DataFrame] = []
    for p in paths:
        frames.append(pd.read_excel(p))
    return frames


