"""Three-way document comparison and merge (Base + Left A + Right B)."""

from __future__ import annotations

from dataclasses import dataclass, field
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any, Literal

from ..model import Document
from .engine import preload_document
from .lines import document_lines

ThreeWayKind = Literal["unchanged", "left_only", "right_only", "both_same", "conflict"]


@dataclass(slots=True)
class ThreeWayRow:
    kind: ThreeWayKind
    base: str | None = None
    left: str | None = None
    right: str | None = None
    merged: str | None = None


@dataclass(slots=True)
class ThreeWayResult:
    base_name: str
    left_name: str
    right_name: str
    rows: list[ThreeWayRow] = field(default_factory=list)
    stats: dict[str, int] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {
            "base": self.base_name,
            "left": self.left_name,
            "right": self.right_name,
            "stats": dict(self.stats),
            "rows": [
                {
                    "kind": r.kind,
                    "base": r.base,
                    "left": r.left,
                    "right": r.right,
                    "merged": r.merged,
                }
                for r in self.rows
            ],
        }


def _side_ops(base_norms: list[str], side_norms: list[str]) -> tuple[dict[int, list[str]], dict[int, list[int]]]:
    """Map base indices -> replacement/equal side indices, and gap indices -> inserted side indices."""
    matcher = SequenceMatcher(None, base_norms, side_norms, autojunk=False)
    # base_edits[i] = list of side indices covering base[i] (or empty if deleted)
    # gap_inserts[i] = list of side indices inserted strictly before base[i] (i == len(base) for trailing)
    base_edits: dict[int, list[int]] = {}
    gap_inserts: dict[int, list[int]] = {}
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                base_edits[i1 + k] = [j1 + k]
        elif tag == "delete":
            for idx in range(i1, i2):
                base_edits[idx] = []
        elif tag == "insert":
            gap_inserts.setdefault(i1, []).extend(range(j1, j2))
        elif tag == "replace":
            # Map first base line to all replacement side lines, remaining base lines deleted
            base_edits[i1] = list(range(j1, j2))
            for idx in range(i1 + 1, i2):
                base_edits[idx] = []
    return base_edits, gap_inserts


def _coerce_doc(src: str | Path | Document, *, ocr: bool, ocr_language: str) -> tuple[str, Document]:
    if isinstance(src, Document):
        return src.path.name, src
    path = Path(src)
    _, doc, _ = preload_document(path, ocr=ocr, ocr_language=ocr_language)
    return path.name, doc


def compare_three_way(
    base: str | Path | Document,
    left: str | Path | Document,
    right: str | Path | Document,
    *,
    case_sensitive: bool = True,
    collapse_whitespace: bool = True,
    ocr: bool = False,
    ocr_language: str = "eng",
) -> ThreeWayResult:
    """Compare Left (A) and Right (B) against a common Base document."""
    base_name, base_doc = _coerce_doc(base, ocr=ocr, ocr_language=ocr_language)
    left_name, left_doc = _coerce_doc(left, ocr=ocr, ocr_language=ocr_language)
    right_name, right_doc = _coerce_doc(right, ocr=ocr, ocr_language=ocr_language)

    b_lines = document_lines(base_doc, case_sensitive=case_sensitive, collapse_whitespace=collapse_whitespace)
    l_lines = document_lines(left_doc, case_sensitive=case_sensitive, collapse_whitespace=collapse_whitespace)
    r_lines = document_lines(right_doc, case_sensitive=case_sensitive, collapse_whitespace=collapse_whitespace)

    b_norms = [ln.norm for ln in b_lines]
    l_norms = [ln.norm for ln in l_lines]
    r_norms = [ln.norm for ln in r_lines]

    l_edits, l_ins = _side_ops(b_norms, l_norms)
    r_edits, r_ins = _side_ops(b_norms, r_norms)

    rows: list[ThreeWayRow] = []

    def emit_gap(idx: int) -> None:
        li = l_ins.get(idx, [])
        ri = r_ins.get(idx, [])
        if not li and not ri:
            return
        l_txt = "\n".join(l_lines[j].text for j in li) if li else None
        r_txt = "\n".join(r_lines[j].text for j in ri) if ri else None
        l_n = [l_norms[j] for j in li]
        r_n = [r_norms[j] for j in ri]
        if li and not ri:
            rows.append(ThreeWayRow("left_only", base=None, left=l_txt, right=None, merged=l_txt))
        elif ri and not li:
            rows.append(ThreeWayRow("right_only", base=None, left=None, right=r_txt, merged=r_txt))
        elif l_n == r_n:
            rows.append(ThreeWayRow("both_same", base=None, left=l_txt, right=r_txt, merged=l_txt))
        else:
            rows.append(ThreeWayRow("conflict", base=None, left=l_txt, right=r_txt, merged=None))

    for i, b_line in enumerate(b_lines):
        emit_gap(i)
        l_idxs = l_edits.get(i, [i] if i < len(l_lines) else [])
        r_idxs = r_edits.get(i, [i] if i < len(r_lines) else [])

        l_n = [l_norms[j] for j in l_idxs]
        r_n = [r_norms[j] for j in r_idxs]
        b_n = [b_norms[i]]

        l_txt = "\n".join(l_lines[j].text for j in l_idxs) if l_idxs else None
        r_txt = "\n".join(r_lines[j].text for j in r_idxs) if r_idxs else None

        l_changed = l_n != b_n
        r_changed = r_n != b_n

        if not l_changed and not r_changed:
            rows.append(ThreeWayRow("unchanged", base=b_line.text, left=l_txt, right=r_txt, merged=b_line.text))
        elif l_changed and not r_changed:
            rows.append(ThreeWayRow("left_only", base=b_line.text, left=l_txt, right=r_txt, merged=l_txt))
        elif r_changed and not l_changed:
            rows.append(ThreeWayRow("right_only", base=b_line.text, left=l_txt, right=r_txt, merged=r_txt))
        elif l_n == r_n:
            rows.append(ThreeWayRow("both_same", base=b_line.text, left=l_txt, right=r_txt, merged=l_txt))
        else:
            rows.append(ThreeWayRow("conflict", base=b_line.text, left=l_txt, right=r_txt, merged=None))

    emit_gap(len(b_lines))

    stats = {
        "total": len(rows),
        "unchanged": sum(1 for r in rows if r.kind == "unchanged"),
        "left_only": sum(1 for r in rows if r.kind == "left_only"),
        "right_only": sum(1 for r in rows if r.kind == "right_only"),
        "both_same": sum(1 for r in rows if r.kind == "both_same"),
        "conflicts": sum(1 for r in rows if r.kind == "conflict"),
    }
    return ThreeWayResult(
        base_name=base_name,
        left_name=left_name,
        right_name=right_name,
        rows=rows,
        stats=stats,
    )
