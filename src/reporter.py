from __future__ import annotations

import csv
import json
from pathlib import Path

from .analyzer import ReportRow


FIELDS = [
    "id",
    "severity",
    "file",
    "key or segment",
    "source excerpt",
    "target excerpt",
    "message",
]


def write_report(path: Path, rows: list[ReportRow], report_format: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if report_format == "csv":
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(row.as_dict() for row in rows)
    else:
        with path.open("w", encoding="utf-8", newline="\n") as handle:
            json.dump([row.as_dict() for row in rows], handle, ensure_ascii=False, indent=2)
