from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET


@dataclass(frozen=True)
class TranslationUnit:
    tuid: str
    creationdate: str
    creationid: str
    source_lang: str
    target_lang: str
    source_xml: str
    target_xml: str
    source_text: str
    target_text: str
    source_seg: ET.Element
    target_seg: ET.Element
    file: str


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _canonical_seg(seg: ET.Element) -> str:
    return ET.tostring(seg, encoding="unicode", short_empty_elements=True)


def parse_tmx(path: Path) -> list[TranslationUnit]:
    tree = ET.parse(path)
    root = tree.getroot()
    units: list[TranslationUnit] = []
    lang_attr = "{http://www.w3.org/XML/1998/namespace}lang"

    header = next(
        (element for element in root.iter() if _local_name(element.tag) == "header"),
        None,
    )
    header_source_lang = (
        header.get("srclang", "").lower().replace("_", "-") if header is not None else ""
    )

    for tu in root.iter():
        if _local_name(tu.tag) != "tu":
            continue

        segments: dict[str, tuple[ET.Element, str]] = {}
        for tuv in tu:
            if _local_name(tuv.tag) != "tuv":
                continue
            lang = tuv.get(lang_attr) or tuv.get("lang")
            seg = next((child for child in tuv if _local_name(child.tag) == "seg"), None)
            if lang and seg is not None:
                segments[lang.lower()] = (seg, "".join(seg.itertext()))

        langs = list(segments)
        if len(langs) < 2:
            continue

        source_lang = header_source_lang if header_source_lang in segments else langs[0]
        source_data = segments[source_lang]
        target_lang, target_data = next(
            ((lang, data) for lang, data in segments.items() if lang != source_lang),
            (langs[1], segments[langs[1]]),
        )
        source_seg, source_text = source_data
        target_seg, target_text = target_data
        units.append(
            TranslationUnit(
                tuid=tu.get("tuid", ""),
                creationdate=tu.get("creationdate", ""),
                creationid=tu.get("creationid", ""),
                source_lang=source_lang,
                target_lang=target_lang,
                source_xml=_canonical_seg(source_seg),
                target_xml=_canonical_seg(target_seg),
                source_text=source_text,
                target_text=target_text,
                source_seg=source_seg,
                target_seg=target_seg,
                file=path.name,
            )
        )
    return units
