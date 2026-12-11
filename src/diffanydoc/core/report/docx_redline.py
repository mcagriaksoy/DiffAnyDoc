"""Export a DiffResult as a Track Changes (.docx) redline document."""

from __future__ import annotations

import io
import zipfile
from datetime import datetime, timezone
from xml.sax.saxutils import escape

from ..model import DiffResult, Row

_W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def _xml_text(text: str) -> str:
    return f'<w:t xml:space="preserve">{escape(text)}</w:t>'


def _xml_del_text(text: str) -> str:
    return f'<w:delText xml:space="preserve">{escape(text)}</w:delText>'


def _row_to_paragraph(row: Row, rev_id: list[int], timestamp: str) -> str:
    """Convert one aligned DiffResult row into an OOXML paragraph with Track Changes."""

    def next_id() -> int:
        rev_id[0] += 1
        return rev_id[0]

    if row.kind == "equal":
        txt = row.right.text if row.right else (row.left.text if row.left else "")
        return f"<w:p><w:r>{_xml_text(txt)}</w:r></w:p>"

    if row.kind == "delete" and row.left is not None:
        rid = next_id()
        return (
            f'<w:p><w:del w:id="{rid}" w:author="DiffAnyDoc" w:date="{timestamp}">'
            f'<w:r>{_xml_del_text(row.left.text)}</w:r></w:del></w:p>'
        )

    if row.kind == "insert" and row.right is not None:
        rid = next_id()
        return (
            f'<w:p><w:ins w:id="{rid}" w:author="DiffAnyDoc" w:date="{timestamp}">'
            f'<w:r>{_xml_text(row.right.text)}</w:r></w:ins></w:p>'
        )

    # Replace / modified row: interleave equal, delete, and insert segments
    runs: list[str] = []
    if row.left_inline or row.right_inline:
        left_segs = row.left_inline or []
        right_segs = row.right_inline or []
        li = 0
        ri = 0
        while li < len(left_segs) or ri < len(right_segs):
            if li < len(left_segs) and left_segs[li].kind == "delete":
                rid = next_id()
                runs.append(
                    f'<w:del w:id="{rid}" w:author="DiffAnyDoc" w:date="{timestamp}">'
                    f'<w:r>{_xml_del_text(left_segs[li].text)}</w:r></w:del>'
                )
                li += 1
                continue
            if ri < len(right_segs) and right_segs[ri].kind == "insert":
                rid = next_id()
                runs.append(
                    f'<w:ins w:id="{rid}" w:author="DiffAnyDoc" w:date="{timestamp}">'
                    f'<w:r>{_xml_text(right_segs[ri].text)}</w:r></w:ins>'
                )
                ri += 1
                continue
            if ri < len(right_segs) and right_segs[ri].kind == "equal":
                runs.append(f"<w:r>{_xml_text(right_segs[ri].text)}</w:r>")
                ri += 1
                if li < len(left_segs) and left_segs[li].kind == "equal":
                    li += 1
                continue
            if li < len(left_segs):
                runs.append(f"<w:r>{_xml_text(left_segs[li].text)}</w:r>")
                li += 1
    else:
        if row.left is not None:
            rid = next_id()
            runs.append(
                f'<w:del w:id="{rid}" w:author="DiffAnyDoc" w:date="{timestamp}">'
                f'<w:r>{_xml_del_text(row.left.text)}</w:r></w:del>'
            )
        if row.right is not None:
            rid = next_id()
            runs.append(
                f'<w:ins w:id="{rid}" w:author="DiffAnyDoc" w:date="{timestamp}">'
                f'<w:r>{_xml_text(row.right.text)}</w:r></w:ins>'
            )

    return f"<w:p>{''.join(runs)}</w:p>"


def render_redline_docx(result: DiffResult) -> bytes:
    """Render a DiffResult into a valid Track Changes (.docx) byte payload."""
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rev_id = [0]
    paragraphs = [_row_to_paragraph(row, rev_id, timestamp) for row in result.rows]

    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:document xmlns:w="{_W_NS}">'
        f'<w:body>{"".join(paragraphs)}<w:sectPr/></w:body>'
        "</w:document>"
    )
    settings_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:settings xmlns:w="{_W_NS}"><w:trackRevisions/></w:settings>'
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '<Override PartName="/word/settings.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>'
        "</Types>"
    )
    package_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="word/document.xml"/>'
        "</Relationships>"
    )
    doc_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" '
        'Target="settings.xml"/>'
        "</Relationships>"
    )

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", package_rels)
        zf.writestr("word/_rels/document.xml.rels", doc_rels)
        zf.writestr("word/settings.xml", settings_xml)
        zf.writestr("word/document.xml", document_xml)
    return buf.getvalue()
