from __future__ import annotations

import csv
import json
from pathlib import Path

from src.main import run


ROOT = Path(__file__).resolve().parents[1]
TMX = ROOT / "TMX"


def test_exact_duplicates_exit_one(tmp_path: Path) -> None:
    report = tmp_path / "duplicates.csv"
    assert run(["-i", str(TMX / "01_exact_duplicates_en-es.tmx"), "-r", str(report)]) == 1
    with report.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 2
    assert set(rows[0]) == {
        "id", "severity", "file", "key or segment",
        "source excerpt", "target excerpt", "message",
    }


def test_conflicting_targets_exit_one(tmp_path: Path) -> None:
    report = tmp_path / "conflicts.json"
    assert run(["-i", str(TMX / "02_conflicting_targets_en-de.tmx"), "-r", str(report), "-f", "json"]) == 1
    rows = json.loads(report.read_text(encoding="utf-8"))
    assert rows
    assert any("multiple target variants" in row["message"] for row in rows)


def test_edge_cases_and_locale_normalization(tmp_path: Path) -> None:
    report = tmp_path / "edge.json"
    assert run([
        "-i", str(TMX / "03_edge_cases_tags_whitespace_en-fr.tmx"),
        "-r", str(report),
        "--normalize-locales",
    ]) == 1
    rows = json.loads(report.read_text(encoding="utf-8"))
    assert rows
    assert any(row["severity"] == "warning" for row in rows)


def test_missing_input_exit_two(tmp_path: Path) -> None:
    assert run(["-i", str(tmp_path / "missing.tmx"), "-r", str(tmp_path / "out.csv")]) == 2


def test_malformed_xml_exit_two(tmp_path: Path) -> None:
    bad = tmp_path / "bad.tmx"
    bad.write_text("<tmx><body>", encoding="utf-8")
    assert run(["-i", str(bad), "-r", str(tmp_path / "out.csv")]) == 2


def test_utf8_report_round_trip(tmp_path: Path) -> None:
    report = tmp_path / "japanese.json"
    assert run(["-i", str(TMX / "04_master_dirty_tm_en-ja.tmx"), "-r", str(report)]) == 1
    text = report.read_text(encoding="utf-8")
    assert "おかえりなさい" in text
