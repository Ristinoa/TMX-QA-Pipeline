from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from .normalizer import normalize_locale, normalize_plain_text
from .parser import TranslationUnit


@dataclass(frozen=True)
class ReportRow:
    id: str
    severity: str
    file: str
    key_or_segment: str
    source_excerpt: str
    target_excerpt: str
    message: str

    def as_dict(self) -> dict[str, str]:
        return {
            "id": self.id,
            "severity": self.severity,
            "file": self.file,
            "key or segment": self.key_or_segment,
            "source excerpt": self.source_excerpt,
            "target excerpt": self.target_excerpt,
            "message": self.message,
        }


def analyze(units: list[TranslationUnit], normalize_locales: bool = False) -> list[ReportRow]:
    strict: dict[tuple[str, str, str, str], list[TranslationUnit]] = defaultdict(list)
    normalized: dict[tuple[str, str], list[TranslationUnit]] = defaultdict(list)

    for unit in units:
        strict[(unit.source_lang, unit.source_xml, unit.target_lang, unit.target_xml)].append(unit)
        source_locale = normalize_locale(unit.source_lang, normalize_locales)
        normalized[(source_locale, normalize_plain_text(unit.source_text))].append(unit)

    rows: list[ReportRow] = []
    number = 1

    def add(severity: str, unit: TranslationUnit, message: str) -> None:
        nonlocal number
        rows.append(
            ReportRow(
                id=f"DEV-{number:04d}",
                severity=severity,
                file=unit.file,
                key_or_segment=unit.tuid or normalize_plain_text(unit.source_text),
                source_excerpt=unit.source_xml,
                target_excerpt=unit.target_xml,
                message=message,
            )
        )
        number += 1

    seen_duplicate_pairs: set[tuple[str, str, str, str, str, str]] = set()
    for members in strict.values():
        if len(members) < 2:
            continue
        members = sorted(members, key=lambda u: (u.file, u.tuid))
        first = members[0]
        for duplicate in members[1:]:
            pair = (first.file, first.tuid, duplicate.file, duplicate.tuid, first.source_xml, first.target_xml)
            if pair in seen_duplicate_pairs:
                continue
            seen_duplicate_pairs.add(pair)
            add(
                "info",
                duplicate,
                f"Exact duplicate segment found (matches tuid={first.tuid or 'unknown'} "
                f"in {first.file})",
            )

    seen_variant_pairs: set[tuple[str, str, str, str]] = set()
    seen_text_pairs: set[tuple[str, str, str, str]] = set()
    for members in normalized.values():
        distinct_targets = {
            normalize_plain_text(unit.target_text): unit
            for unit in members
        }
        if len(distinct_targets) > 1:
            ordered = sorted(distinct_targets.values(), key=lambda u: (u.file, u.tuid))
            first = ordered[0]
            for variant in ordered[1:]:
                pair = (first.file, first.tuid, variant.file, variant.tuid)
                if pair not in seen_variant_pairs:
                    seen_variant_pairs.add(pair)
                    add(
                        "high",
                        variant,
                        "Identical normalized source mapped to multiple target variants",
                    )

        members_by_strict = {
            (unit.source_lang, unit.source_xml, unit.target_lang, unit.target_xml): unit
            for unit in members
        }
        ordered_units = sorted(members, key=lambda u: (u.file, u.tuid))
        if len(members_by_strict) > 1:
            for reference in ordered_units:
                for candidate in ordered_units:
                    if reference is candidate:
                        continue
                    pair = (reference.file, reference.tuid, candidate.file, candidate.tuid)
                    reverse = (candidate.file, candidate.tuid, reference.file, reference.tuid)
                    if pair in seen_text_pairs or reverse in seen_text_pairs:
                        continue
                    if reference.source_xml == candidate.source_xml:
                        continue
                    seen_text_pairs.add(pair)
                    add(
                        "warning",
                        candidate,
                        "Normalized source variant differs in case, whitespace, inline tags, or locale",
                    )

    return sorted(rows, key=lambda r: (r.file, r.id))
