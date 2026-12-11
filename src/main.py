from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from .analyzer import analyze
from .parser import parse_tmx
from .reporter import write_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="TMX deviation and duplicate QA pipeline")
    parser.add_argument("-i", "--input", required=True, type=Path, help="TMX file or directory")
    parser.add_argument("-r", "--report", required=True, type=Path, help="Output CSV or JSON report")
    parser.add_argument("-f", "--format", choices=("csv", "json"), help="Report format")
    parser.add_argument(
        "--normalize-locales",
        action="store_true",
        help="Treat regional locale variants as equivalent",
    )
    return parser


def run(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    input_path: Path = args.input
    report_path: Path = args.report

    if not input_path.exists() or not input_path.is_file() and not input_path.is_dir():
        print(f"Input error: {input_path} does not exist", file=sys.stderr)
        return 2

    report_format = args.format
    if report_format is None:
        suffix = report_path.suffix.lower()
        report_format = "csv" if suffix == ".csv" else "json" if suffix == ".json" else None
    if report_format is None:
        print("Input error: specify --format or use a .csv/.json report extension", file=sys.stderr)
        return 2

    if report_path.exists() and report_path.resolve() == input_path.resolve():
        print("Input error: report path must differ from input file", file=sys.stderr)
        return 2

    try:
        if input_path.is_file():
            if input_path.suffix.lower() != ".tmx":
                print("Input error: input file must be a .tmx file", file=sys.stderr)
                return 2
            paths = [input_path]
        else:
            paths = sorted(input_path.rglob("*.tmx"))
            if not paths:
                print("Input error: no .tmx files found", file=sys.stderr)
                return 2

        units = []
        for path in paths:
            units.extend(parse_tmx(path))
        rows = analyze(units, args.normalize_locales)
        write_report(report_path, rows, report_format)
    except (ET.ParseError, OSError, UnicodeDecodeError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    except (ValueError, PermissionError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2

    return 1 if rows else 0


def main() -> None:
    sys.exit(run())


if __name__ == "__main__":
    main()
