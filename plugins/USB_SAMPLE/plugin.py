from pathlib import Path
from typing import List, Dict

import pandas as pd


def run(input_files: List[Path], params: Dict, output_dir: Path) -> str:
    sheet = params.get("sheet") or None
    save_csv = bool(params.get("save_csv", True))
    sample_rows = int(params.get("sample_rows", 0))

    total_rows = 0
    for p in input_files:
        df = pd.read_excel(p, sheet_name=sheet) if sheet else pd.read_excel(p)
        if sample_rows and sample_rows > 0:
            df = df.head(sample_rows)
        total_rows += len(df)
        if save_csv:
            csv_path = output_dir / (p.stem + ".csv")
            df.to_csv(csv_path, index=False)
    output = output_dir / "resume.txt"
    output.write_text(f"Total lignes: {total_rows}\n", encoding="utf-8")
    return f"Total lignes: {total_rows}"


