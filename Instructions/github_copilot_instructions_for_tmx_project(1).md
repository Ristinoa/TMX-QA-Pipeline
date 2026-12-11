# GitHub Copilot Instructions: TMX Deviation & Duplicate QA Pipeline

## Project Overview

This project is a Localization Engineering CLI utility designed to inspect, normalize, and detect duplicates or potential translation deviations in Translation Memory eXchange (TMX 1.4) files. It surfaces exact duplicates, conflicting target variants, whitespace/casing discrepancies, and inline XML tag variations for **human review**.

## Core Operational Constraints (CRITICAL)

1. **Human-in-the-Loop Philosophy (No Automated Quality Judgment):**
   * **Report possible deviations for human review only.** Never classify, label, or judge a translation as "correct" or "incorrect."
   * Use neutral, descriptive terminology in code, logs, and reports (e.g., `deviation`, `variant`, `duplicate`, `candidate_conflict`) rather than prescriptive labels (`error`, `wrong`, `invalid_translation`).
   * Do not silently delete or overwrite conflicting translations; surface them in the structured QA report so a linguist or localization engineer can make the final decision.

2. **Immutable Inputs:**
   * **Never modify, overwrite, or write in-place to input files.** Treat all input directories and `.tmx` files as strictly read-only.
   * All generated artifacts (reports, logs, or optional cleaned outputs) must be written to distinct output paths specified via CLI arguments.

3. **Character Encoding:**
   * **Always read and write files using UTF-8 (`encoding="utf-8"`)** unless the input XML declaration or specification explicitly dictates another encoding.
   * Ensure XML serialization preserves UTF-8 declaration headers (`<?xml version="1.0" encoding="UTF-8"?>`).

4. **Library Usage (Do Not Reimplement Parsers):**
   * **Strictly use standard or specified libraries for parsing and serialization.** Do not write custom XML, TMX, or CSV parsers, and never use regular expressions to parse or manipulate XML structures.
   * Use `lxml.etree` or Python's built-in `xml.etree.ElementTree` for TMX/XML handling.
   * Use Python's built-in `csv` and `json` modules for report generation.
   * Use Python's built-in `argparse` for CLI argument parsing.

## Architecture & Directory Structure

* `data/input/` — Read-only raw `.tmx` files (e.g., `01_exact_duplicates_en-es.tmx`, `04_master_dirty_tm_en-ja.tmx`).
* `data/output/` — Generated QA deviation reports (`.csv` or `.json`).
* `src/`
  * `parser.py` — Library-backed TMX 1.4 reader preserving XML declarations, `<header>` metadata, `xml:lang` attributes, and inline elements.
  * `normalizer.py` — Text, locale, and inline-tag normalization utilities for generating comparison keys.
  * `analyzer.py` — Core logic for grouping Translation Units (`<tu>`) and identifying exact duplicates, target variants, and tag/whitespace deviations.
  * `reporter.py` — Exports standardized deviation rows using `csv` / `json`.
  * `main.py` — `argparse` CLI entry point and exit code handler.
* `tests/` — Unit and integration tests using `pytest`.

## Detection & Comparison Strategy

1. **Inline Tag Handling:**
   * TMX `<seg>` elements frequently contain mixed content (text + child elements like `<ph>`, `<bpt>`, `<ept>`, `<it>`, `<ut>`).
   * Use library DOM traversal (e.g., `.itertext()`) to extract plain text for normalized comparison while preserving raw XML serialization for `source excerpt` and `target excerpt` inspection.

2. **Two-Tier Hashing / Key Strategy:**
   * **Strict Key:** `(source_lang, canonical_source_xml, target_lang, canonical_target_xml)` — flags 100% exact duplicate `<tu>` entries.
   * **Normalized Source Key:** `(base_source_lang, normalized_plain_text)` — lowercased, collapsed whitespace, stripped inline tags, and normalized primary language subtag (e.g., `en-US` and `en-GB` -> `en`) to detect near-duplicates, tag mismatches, and 1-to-many target variants.

## Standardized Report Schema

Every generated report row (whether exported as CSV or JSON) **must** contain the exact following 7 fields:

1. `id` — Unique identifier for the report finding (e.g., `DEV-0001` or deterministic hash).
2. `severity` — Classification level of the deviation for triage (`info`, `warning`, `high`).
3. `file` — Source `.tmx` filename or relative path where the deviation was detected.
4. `key or segment` — The `tuid` attribute, segment index, or normalized lookup key associated with the entry.
5. `source excerpt` — The source `<seg>` text or XML snippet from the TMX.
6. `target excerpt` — The target `<seg>` text or XML snippet from the TMX.
7. `message` — Objective, neutral description of the detected deviation for human review (e.g., `"Exact duplicate segment found (matches tuid=101)"` or `"Identical normalized source mapped to multiple target variants"`).

## CLI Specification & Exit Codes (`main.py`)

Implement the CLI strictly using Python's built-in `argparse` module.

### Arguments
* `--input` / `-i` (required): Path to an input `.tmx` file or directory of `.tmx` files.
* `--report` / `-r` (required): Output file path for the deviation report (`.csv` or `.json`).
* `--format` / `-f` (optional): Report format (`csv` or `json`, inferred from `--report` extension if omitted).
* `--normalize-locales` (optional flag): Treat regional language variants (e.g., `en-US`, `en-GB`) as equivalent during source grouping.

### Exit Codes (MANDATORY)
The CLI must terminate with deterministic exit codes via `sys.exit()`:
* **`0`** — Execution succeeded and **nothing was reported** (0 deviations found).
* **`1`** — Execution succeeded and **one or more deviations were reported** for human review.
* **`2`** — **Input error** (e.g., missing/unreadable input file, malformed XML/TMX syntax, invalid CLI arguments, or encoding failure).

## Python Conventions & Testing Guidelines

* **Python Version:** Target Python 3.11+ with full type hints and `dataclasses` (e.g., `ReportRow`, `TranslationUnit`). Use `pathlib.Path` for path handling.
* **Test Coverage (`pytest`):**
  * Verify exit code `0` on clean TMX files with no duplicates/deviations.
  * Verify exit code `1` when duplicates, target variants, or tag/whitespace deviations are detected, and assert all 7 required report columns are present.
  * Verify exit code `2` on missing files, malformed XML, or invalid arguments.
  * Verify input file checksums/timestamps remain completely unchanged before and after execution.
  * Verify UTF-8 round-trip fidelity for non-ASCII scripts (e.g., Japanese, French, German, Spanish).