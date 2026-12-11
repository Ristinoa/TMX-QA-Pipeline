from __future__ import annotations

import re
import unicodedata


def collapse_whitespace(text: str) -> str:
    return " ".join(text.split())


def normalize_plain_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    return collapse_whitespace(text).strip().lower()


def base_locale(locale: str) -> str:
    return locale.lower().replace("_", "-").split("-", 1)[0]


def normalize_locale(locale: str, normalize_locales: bool = False) -> str:
    locale = locale.lower().replace("_", "-")
    return base_locale(locale) if normalize_locales else locale


def source_excerpt(seg_xml: str) -> str:
    return seg_xml
