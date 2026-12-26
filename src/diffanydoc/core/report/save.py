"""Write merged document changes back to disk (format-preserving ``.docx`` or UTF-8 text)."""

from __future__ import annotations

import copy
import io
import re
import zipfile
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape as xml_escape

_W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_W = f"{{{_W_NS}}}"
_XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

_CONTENT_TYPES_XML = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
    "</Types>"
)

_RELS_XML = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" '
    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
    'Target="word/document.xml"/>'
    "</Relationships>"
)


def _norm_ws(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).strip()


def _elem_text(elem: ET.Element) -> str:
    parts: list[str] = []
    for node in elem.iter():
        if node.tag == _W + "t" and node.text:
            parts.append(node.text)
        elif node.tag == _W + "tab":
            parts.append("\t")
        elif node.tag in (_W + "br", _W + "cr"):
            parts.append("\n")
    return "".join(parts)


def _set_paragraph_text(p_elem: ET.Element, new_text: str) -> None:
    """Replace visible text inside a ``<w:p>`` while keeping its ``<w:pPr>`` and first ``<w:rPr>``."""
    runs = p_elem.findall(_W + "r")
    first_rpr = None
    for r in runs:
        rpr = r.find(_W + "rPr")
        if rpr is not None:
            first_rpr = copy.deepcopy(rpr)
            break

    # Remove existing runs & hyperlinks while preserving pPr, bookmarkStart/End, etc.
    for child in list(p_elem):
        if child.tag in (_W + "r", _W + "hyperlink", _W + "ins", _W + "del"):
            p_elem.remove(child)

    lines = new_text.split("\n")
    r_new = ET.Element(_W + "r")
    if first_rpr is not None:
        r_new.append(first_rpr)
    for idx, line in enumerate(lines):
        if idx > 0:
            ET.SubElement(r_new, _W + "br")
        t_elem = ET.SubElement(r_new, _W + "t")
        t_elem.set(_XML_SPACE, "preserve")
        t_elem.text = line
    p_elem.append(r_new)


def _set_cell_text(tc_elem: ET.Element, new_text: str) -> None:
    """Replace text inside a ``<w:tc>`` while preserving ``<w:tcPr>`` and paragraph/run styles."""
    paragraphs = tc_elem.findall(_W + "p")
    lines = new_text.split("\n")
    if not paragraphs:
        p = ET.SubElement(tc_elem, _W + "p")
        _set_paragraph_text(p, new_text)
        return

    template_p = paragraphs[0]
    for extra in paragraphs[1:]:
        tc_elem.remove(extra)

    _set_paragraph_text(template_p, lines[0] if lines else "")
    for extra_line in lines[1:]:
        cloned_p = copy.deepcopy(template_p)
        _set_paragraph_text(cloned_p, extra_line)
        tc_elem.append(cloned_p)


def _row_cells_text(tr_elem: ET.Element) -> list[str]:
    cells: list[str] = []
    for tc in tr_elem.findall(_W + "tc"):
        p_texts = [_elem_text(p) for p in tc.findall(_W + "p")]
        cells.append("\n".join(t for t in p_texts if t).strip())
    return cells


def _row_joined_text(tr_elem: ET.Element) -> str:
    return " | ".join(_row_cells_text(tr_elem))


def _register_namespaces_from_xml(xml_bytes: bytes) -> None:
    """Register all XML namespace prefixes from the original document.xml so ElementTree keeps them."""
    try:
        for _, (prefix, uri) in ET.iterparse(io.BytesIO(xml_bytes), events=("start-ns",)):
            if prefix:
                ET.register_namespace(prefix, uri)
    except Exception:
        ET.register_namespace("w", _W_NS)


def patch_docx_bytes(source_docx: str | Path, edits: list[dict[str, Any]]) -> bytes:
    """Patch an existing ``.docx`` in-place in memory, preserving all styles, tables, and media."""
    src = Path(source_docx)
    with zipfile.ZipFile(src, "r") as zin:
        doc_xml_bytes = zin.read("word/document.xml")
        _register_namespaces_from_xml(doc_xml_bytes)
        root = ET.fromstring(doc_xml_bytes)
        body = root.find(_W + "body")

        if body is not None and edits:
            for edit in edits:
                op = str(edit.get("op") or "replace")
                old_text = edit.get("oldText")
                new_text = edit.get("newText")
                old_cells = edit.get("oldCells")
                new_cells = edit.get("newCells")
                prev_text = edit.get("prevText")

                old_norm = _norm_ws(str(old_text or ""))
                prev_norm = _norm_ws(str(prev_text or ""))

                if op == "replace" and old_norm and new_text is not None:
                    replaced = False
                    # 1) Try matching a table row first when cells are involved
                    if old_cells or new_cells or " | " in str(old_text):
                        for tbl in body.iter(_W + "tbl"):
                            for tr in tbl.findall(_W + "tr"):
                                if _norm_ws(_row_joined_text(tr)) == old_norm:
                                    tcs = tr.findall(_W + "tc")
                                    target_cells = (
                                        list(new_cells)
                                        if isinstance(new_cells, list) and new_cells
                                        else [c.strip() for c in str(new_text).split(" | ")]
                                    )
                                    for idx, tc in enumerate(tcs):
                                        if idx < len(target_cells):
                                            _set_cell_text(tc, str(target_cells[idx]))
                                    replaced = True
                                    break
                            if replaced:
                                break
                    # 2) Otherwise match a body paragraph
                    if not replaced:
                        for p in body.iter(_W + "p"):
                            if _norm_ws(_elem_text(p)) == old_norm:
                                _set_paragraph_text(p, str(new_text))
                                replaced = True
                                break

                elif op == "delete" and old_norm:
                    deleted = False
                    for tbl in body.iter(_W + "tbl"):
                        for tr in list(tbl.findall(_W + "tr")):
                            if _norm_ws(_row_joined_text(tr)) == old_norm:
                                tbl.remove(tr)
                                deleted = True
                                break
                        if deleted:
                            break
                    if not deleted:
                        for p in list(body.findall(_W + "p")):
                            if _norm_ws(_elem_text(p)) == old_norm:
                                body.remove(p)
                                break

                elif op == "insert" and new_text is not None:
                    inserted = False
                    # 1) If inserting a table row (e.g. V1.8 right after V1.7), clone previous <w:tr>
                    if (new_cells or " | " in str(new_text)) and prev_norm:
                        target_cells = (
                            list(new_cells)
                            if isinstance(new_cells, list) and new_cells
                            else [c.strip() for c in str(new_text).split(" | ")]
                        )
                        for tbl in body.iter(_W + "tbl"):
                            trs = tbl.findall(_W + "tr")
                            for idx, tr in enumerate(trs):
                                if _norm_ws(_row_joined_text(tr)) == prev_norm:
                                    cloned_tr = copy.deepcopy(tr)
                                    for c_idx, tc in enumerate(cloned_tr.findall(_W + "tc")):
                                        val = str(target_cells[c_idx]) if c_idx < len(target_cells) else ""
                                        _set_cell_text(tc, val)
                                    # Insert right after tr in tbl
                                    children = list(tbl)
                                    pos = children.index(tr)
                                    tbl.insert(pos + 1, cloned_tr)
                                    inserted = True
                                    break
                            if inserted:
                                break
                    # 2) Otherwise insert a cloned paragraph after prev_text (or before sectPr)
                    if not inserted:
                        body_children = list(body)
                        anchor_pos = -1
                        template_p: ET.Element | None = None
                        if prev_norm:
                            for idx, child in enumerate(body_children):
                                if child.tag == _W + "p" and _norm_ws(_elem_text(child)) == prev_norm:
                                    anchor_pos = idx
                                    template_p = child
                                    break
                        if template_p is not None:
                            new_p = copy.deepcopy(template_p)
                            _set_paragraph_text(new_p, str(new_text))
                            body.insert(anchor_pos + 1, new_p)
                        else:
                            new_p = ET.Element(_W + "p")
                            _set_paragraph_text(new_p, str(new_text))
                            sect_pr = body.find(_W + "sectPr")
                            if sect_pr is not None:
                                body.insert(list(body).index(sect_pr), new_p)
                            else:
                                body.append(new_p)

        patched_xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)

        out_buf = io.BytesIO()
        with zipfile.ZipFile(out_buf, "w", compression=zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename == "word/document.xml":
                    zout.writestr(item, patched_xml)
                else:
                    zout.writestr(item, zin.read(item.filename))
        return out_buf.getvalue()


def _build_docx_bytes(content: str) -> bytes:
    paragraphs: list[str] = []
    for line in content.splitlines():
        escaped = xml_escape(line)
        paragraphs.append(
            f'<w:p><w:r><w:t xml:space="preserve">{escaped}</w:t></w:r></w:p>'
        )
    if not paragraphs:
        paragraphs.append("<w:p/>")

    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{''.join(paragraphs)}<w:sectPr/></w:body>"
        "</w:document>"
    )

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", _CONTENT_TYPES_XML.encode("utf-8"))
        zf.writestr("_rels/.rels", _RELS_XML.encode("utf-8"))
        zf.writestr("word/document.xml", doc_xml.encode("utf-8"))
    return buf.getvalue()


#: File extensions that can safely be overwritten in-place as UTF-8 text.
SAFE_INPLACE_TEXT_SUFFIXES = frozenset({
    ".txt", ".md", ".markdown", ".csv", ".tsv", ".json", ".jsonl",
    ".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs",
    ".html", ".htm", ".css", ".scss", ".less", ".xml", ".svg",
    ".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf", ".env",
    ".log", ".sql", ".sh", ".bash", ".zsh", ".ps1", ".bat", ".cmd",
    ".c", ".h", ".cpp", ".hpp", ".cc", ".rs", ".go", ".java", ".kt",
    ".rb", ".php", ".pl", ".lua", ".r", ".swift", ".cs", ".tex", ".rst",
})


def can_save_inplace(path: str | Path | None) -> bool:
    """Return True only for formats that DiffAnyDoc can rewrite without corruption."""
    if path is None:
        return False
    suffix = Path(path).suffix.lower()
    return suffix == ".docx" or suffix in SAFE_INPLACE_TEXT_SUFFIXES


def write_merged_document(
    target: str | Path,
    content: str,
    *,
    source_path: str | Path | None = None,
    edits: list[dict[str, Any]] | None = None,
) -> Path:
    """Persist merged changes to ``target``.

    When saving a ``.docx`` with an original ``source_path`` and ``edits``,
    patches the original OOXML archive in-place so all styles, tables, images,
    headers, and footers are preserved intact. Refuses to overwrite binary
    formats (such as ``.pdf``, ``.xlsx``, ``.doc``, images) with plain text.
    """
    dest = Path(target)
    suffix = dest.suffix.lower()
    if suffix != ".docx" and suffix not in SAFE_INPLACE_TEXT_SUFFIXES:
        raise ValueError(
            f"Cannot overwrite binary/unsupported format ({suffix or 'unknown'}) "
            "in-place as text. Use Save As (.txt) instead."
        )
    dest.parent.mkdir(parents=True, exist_ok=True)
    if suffix == ".docx":
        src = Path(source_path) if source_path else None
        if src is not None and src.is_file() and src.suffix.lower() == ".docx" and edits:
            data = patch_docx_bytes(src, edits)
            dest.write_bytes(data)
        else:
            dest.write_bytes(_build_docx_bytes(content))
    else:
        text = content + ("\n" if content and not content.endswith("\n") else "")
        dest.write_text(text, encoding="utf-8")
    return dest
