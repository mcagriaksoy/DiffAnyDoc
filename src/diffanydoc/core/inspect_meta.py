"""File metadata and hidden/zero-width character inspection."""

from __future__ import annotations

import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_INVISIBLE_CHARS: dict[str, str] = {
    "\u200b": "Zero-Width Space (U+200B)",
    "\u200c": "Zero-Width Non-Joiner (U+200C)",
    "\u200d": "Zero-Width Joiner (U+200D)",
    "\ufeff": "Byte Order Mark / ZWNBSP (U+FEFF)",
    "\u202e": "Right-to-Left Override (U+202E)",
    "\u202d": "Left-to-Right Override (U+202D)",
    "\u00ad": "Soft Hyphen (U+00AD)",
}

_OOXML_CORE_TAGS = {
    "title": "{http://purl.org/dc/elements/1.1/}title",
    "author": "{http://purl.org/dc/elements/1.1/}creator",
    "subject": "{http://purl.org/dc/elements/1.1/}subject",
    "last_modified_by": "{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}lastModifiedBy",
    "created": "{http://purl.org/dc/terms/}created",
    "modified": "{http://purl.org/dc/terms/}modified",
}


@dataclass(frozen=True)
class MetadataDiffItem:
    field: str
    left: str
    right: str
    changed: bool


def extract_file_metadata(path: Path) -> dict[str, str]:
    """Extract standard document metadata for PDF, DOCX, and XLSX files."""
    suffix = path.suffix.lower()
    meta: dict[str, str] = {}
    if suffix == ".pdf":
        try:
            import pdfplumber

            with pdfplumber.open(path) as pdf:
                raw = pdf.metadata or {}
                for key in ("Title", "Author", "Subject", "Creator", "Producer", "CreationDate", "ModDate"):
                    val = raw.get(key)
                    if val:
                        meta[key.lower()] = str(val).strip()
        except Exception:
            pass
    elif suffix in {".docx", ".xlsx", ".xlsm"}:
        try:
            with zipfile.ZipFile(path, "r") as zf:
                if "docProps/core.xml" in zf.namelist():
                    root = ET.fromstring(zf.read("docProps/core.xml"))
                    for label, tag in _OOXML_CORE_TAGS.items():
                        el = root.find(tag)
                        if el is not None and el.text and el.text.strip():
                            meta[label] = el.text.strip()
        except Exception:
            pass
    return meta


def detect_hidden_characters(text: str) -> dict[str, int]:
    """Count zero-width, bidi-override, and soft-hyphen characters in text."""
    counts: dict[str, int] = {}
    for ch, label in _INVISIBLE_CHARS.items():
        n = text.count(ch)
        if n > 0:
            counts[label] = n
    return counts


def compare_metadata_and_hidden(
    left_path: Path,
    right_path: Path,
    left_text: str = "",
    right_text: str = "",
) -> dict[str, Any]:
    """Compare document metadata and hidden Unicode characters between two files."""
    left_meta = extract_file_metadata(left_path)
    right_meta = extract_file_metadata(right_path)
    all_keys = sorted(set(left_meta) | set(right_meta))
    fields = [
        {
            "field": k,
            "left": left_meta.get(k, ""),
            "right": right_meta.get(k, ""),
            "changed": left_meta.get(k, "") != right_meta.get(k, ""),
        }
        for k in all_keys
    ]
    left_hidden = detect_hidden_characters(left_text)
    right_hidden = detect_hidden_characters(right_text)
    return {
        "metadata_fields": fields,
        "metadata_changed_count": sum(1 for f in fields if f["changed"]),
        "hidden_characters": {
            "left": left_hidden,
            "right": right_hidden,
            "left_total": sum(left_hidden.values()),
            "right_total": sum(right_hidden.values()),
        },
    }
