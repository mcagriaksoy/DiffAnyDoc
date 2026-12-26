"""Geometry-aware block operations shared by the PDF and OCR paths.

Visual lines are what a PDF gives us, but they are a poor unit to compare:
adding one word to a paragraph re-wraps every following line, and a line-based
diff then reports the whole paragraph as changed. :func:`reflow` joins the
visual lines of a paragraph back into one block, keeping per-word spans so
the viewer can still box the exact words that changed on the page.
"""

from __future__ import annotations

from typing import Iterable

from .model import BBox, Block, Span


def union(boxes: Iterable[BBox]) -> BBox | None:
    boxes = [b for b in boxes if b is not None]
    if not boxes:
        return None
    return (
        min(b[0] for b in boxes),
        min(b[1] for b in boxes),
        max(b[2] for b in boxes),
        max(b[3] for b in boxes),
    )


def make_line(words: list[tuple[str, BBox]], page: int, **extra) -> Block:
    """Build a text block from ``(word, bbox)`` pairs in reading order."""
    parts: list[str] = []
    spans: list[Span] = []
    offset = 0
    for word, box in words:
        if parts:
            parts.append(" ")
            offset += 1
        parts.append(word)
        spans.append(Span(offset, offset + len(word), page, box))
        offset += len(word)
    return Block(
        kind="text",
        text="".join(parts),
        bbox=union(box for _, box in words),
        spans=spans,
        **extra,
    )


def _append(target: Block, other: Block, separator: str) -> None:
    """Concatenate ``other`` onto ``target`` and shift its spans."""
    shift = len(target.text) + len(separator)
    target.text = target.text + separator + other.text
    target.spans = target.spans + [
        Span(s.start + shift, s.end + shift, s.page, s.bbox) for s in other.spans
    ]
    boxes = [b for b in (target.bbox, other.bbox) if b is not None]
    # Only union boxes on the same page; the block keeps its first page box.
    if target.spans and other.spans and target.spans[0].page != other.spans[0].page:
        return
    target.bbox = union(boxes)


def _hyphen_break(first: str, second: str) -> bool:
    return (
        first.endswith("-")
        and not first.endswith("--")
        and len(first) > 1
        and first[-2].isalpha()
        and second[:1].islower()
    )


def _join(target: Block, other: Block) -> None:
    if _hyphen_break(target.text, other.text):
        # Drop the hyphen: "inter-" + "national" -> "international". The span
        # of the hyphenated fragment keeps its own box, so both halves of the
        # word are still marked on the page.
        target.text = target.text[:-1]
        if target.spans and target.spans[-1].end > len(target.text):
            last = target.spans[-1]
            target.spans[-1] = Span(last.start, len(target.text), last.page, last.bbox)
        _append(target, other, "")
        target.style = {**target.style, "joined_hyphen": True}
    else:
        _append(target, other, " ")


def merge_hyphenation(blocks: list[Block]) -> list[Block]:
    """Join lines that were split by a hyphen at the line end.

    Returns a new list; a merged line disappears instead of shifting the text
    of every following line.
    """
    out: list[Block] = []
    for block in blocks:
        if (
            out
            and block.kind == "text"
            and out[-1].kind == "text"
            and out[-1].cells is None
            and block.cells is None
            and _hyphen_break(out[-1].text, block.text)
        ):
            _join(out[-1], block)
        else:
            out.append(block)
    return out


# --------------------------------------------------------------------------- #
# Paragraph reflow
# --------------------------------------------------------------------------- #


#: A line that wrapped spans at least this share of the text column.
MIN_WRAPPED_SHARE = 0.6


def _size(block: Block) -> float:
    size = block.style.get("size") if block.style else None
    if size:
        return float(size)
    if block.bbox:
        return max(block.bbox[3] - block.bbox[1], 1.0)
    return 10.0


def _is_columnar(block: Block) -> bool:
    """Lines with wide internal gaps are table rows or columns: never join."""
    size = _size(block)
    for before, after in zip(block.spans, block.spans[1:]):
        if before.page != after.page:
            continue
        if after.bbox[0] - before.bbox[2] > 2.2 * size:
            return True
    return False


def reflow(blocks: list[Block], page_width: float = 0.0) -> list[Block]:
    """Join the visual lines of each paragraph into one block.

    A line continues into the next one when it *wrapped*: it reaches the right
    edge of the text column, the next line starts at the column's left edge,
    the vertical gap is a normal line gap and the font size matches. Short
    lines (headings, list items, table rows, the last line of a paragraph)
    therefore always end their paragraph.
    """
    text_blocks = [b for b in blocks if b.kind == "text" and b.bbox is not None]
    if len(text_blocks) < 2:
        return list(blocks)

    lefts = [b.bbox[0] for b in text_blocks]  # type: ignore[index]
    # Lines never run past the column's right margin, so the widest line is
    # the best estimate of it. An outlier (a page number in the margin) only
    # makes joining *less* likely, never wrong.
    right_edge = max(b.bbox[2] for b in text_blocks)  # type: ignore[index]
    left_edge = min(lefts)
    # Width a full line can have: the page minus symmetric margins when the
    # page size is known. A wrapped line fills most of it; this stops two
    # short lines (a heading over a date) from being joined on a page where
    # no line is long.
    available = (page_width - 2 * left_edge) if page_width > 2 * left_edge else 0.0
    available = max(available, right_edge - left_edge)
    min_wrapped = left_edge + MIN_WRAPPED_SHARE * available

    out: list[Block] = []
    previous: Block | None = None  # last visual line appended to out[-1]
    for block in blocks:
        if (
            previous is not None
            and out
            and previous.bbox is not None
            and previous.bbox[2] >= min_wrapped
            and _continues(previous, block, left_edge, right_edge)
        ):
            current = out[-1]
            _join(current, block)
            current.style = {**current.style, "reflowed": True}
            previous = block
            continue
        if block.kind == "text" and block.bbox is not None and block.cells is None:
            copy = Block(
                kind=block.kind,
                text=block.text,
                bbox=block.bbox,
                style=dict(block.style),
                children=block.children,
                source_ref=dict(block.source_ref),
                spans=list(block.spans),
                cells=None,
                label=block.label,
            )
            out.append(copy)
            previous = block
        else:
            out.append(block)
            previous = None
    return out


def _continues(line: Block, nxt: Block, left_edge: float, right_edge: float) -> bool:
    if nxt.kind != "text" or nxt.bbox is None or line.bbox is None:
        return False
    if nxt.cells is not None or line.cells is not None:
        return False
    if not line.text.strip() or not nxt.text.strip():
        return False
    size_a, size_b = _size(line), _size(nxt)
    if abs(size_a - size_b) > 0.6:
        return False
    if bool(line.style.get("bold")) != bool(nxt.style.get("bold")):
        return False
    height = max(line.bbox[3] - line.bbox[1], size_a * 0.8)
    gap = nxt.bbox[1] - line.bbox[3]
    if gap < -0.5 * height or gap > 0.9 * height:
        return False
    tolerance = max(2.5 * size_a, 0.02 * (right_edge - left_edge))
    # The line must have wrapped: the next line's first word would not have
    # fitted after it. This works for justified and ragged-right text alike.
    first_word = nxt.spans[0].bbox if nxt.spans else nxt.bbox
    first_width = first_word[2] - first_word[0]
    space = 0.25 * size_a
    if line.bbox[2] + space + first_width <= right_edge + 0.5:
        return False
    # A sentence end followed by a capital is ambiguous (a new paragraph
    # without spacing, or a wrapped sentence): then demand a full line.
    if line.text.rstrip().endswith((".", ":", ";", "!", "?")) and (
        nxt.text[:1].isupper() or nxt.text[:1].isdigit()
    ):
        if line.bbox[2] < right_edge - tolerance:
            return False
    # The next line starts back at the paragraph's left edge (a first-line
    # indent is allowed on the line itself, not on the next one).
    if nxt.bbox[0] > line.bbox[0] + tolerance and nxt.bbox[0] > left_edge + tolerance:
        return False
    if _is_columnar(line) or _is_columnar(nxt):
        return False
    # A short label line ending with ":" usually introduces a list.
    if line.text.rstrip().endswith(":") and len(line.text) < 40:
        return False
    return True


# --------------------------------------------------------------------------- #
# A4 Sheet Pagination for Office and Plain Text Documents
# --------------------------------------------------------------------------- #

A4_WIDTH = 595.0
A4_HEIGHT = 842.0
A4_MARGIN = 54.0

HEADING_FONT_PT = 14.0
HEADING_LINE_H = 20.0
BODY_FONT_PT = 10.5
BODY_LINE_H = 15.0
CELL_FONT_PT = 9.5
CELL_LINE_H = 13.5
CELL_PAD_X = 4.0
CELL_PAD_Y = 3.0
CELL_MIN_ROW_H = 20.0


def is_heading_block(block: Block) -> bool:
    """Whether an office/text block should be styled as a heading on sheet pages."""
    return bool(block.style.get("heading") or (block.style.get("bold") and len(block.text) < 80))


def _load_sheet_font(size_px: int, bold: bool = False):
    import sys
    from PIL import ImageFont

    if sys.platform == "win32":
        font_names = (
            ["arialbd.ttf", "segoeuib.ttf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"]
            if bold
            else ["arial.ttf", "segoeui.ttf", "LiberationSans-Regular.ttf", "DejaVuSans.ttf"]
        )
    elif sys.platform == "darwin":
        font_names = (
            ["Helvetica-Bold.ttf", "Arial Bold.ttf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"]
            if bold
            else ["Helvetica.ttf", "Arial.ttf", "LiberationSans-Regular.ttf", "DejaVuSans.ttf"]
        )
    else:
        font_names = (
            ["LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf", "arialbd.ttf", "Cantarell-Bold.otf"]
            if bold
            else ["LiberationSans-Regular.ttf", "DejaVuSans.ttf", "arial.ttf", "Cantarell-Regular.otf"]
        )
    for name in font_names:
        try:
            return ImageFont.truetype(name, size_px)
        except (OSError, ImportError):
            continue
    try:
        return ImageFont.load_default(size=size_px)
    except TypeError:
        return ImageFont.load_default()


from functools import lru_cache


@lru_cache(maxsize=64)
def get_sheet_font(size_px: int, bold: bool = False):
    """Cached Pillow font shared by sheet layout and sheet rasterization."""
    return _load_sheet_font(max(6, int(size_px)), bold=bold)


@lru_cache(maxsize=4096)
def _measure_pt(text: str, font_size_pt: float, bold: bool = False) -> float:
    if not text:
        return 0.0
    try:
        font = get_sheet_font(max(12, round(font_size_pt * 2.0)), bold=bold)
        return float(font.getlength(text)) / 2.0
    except Exception:
        return len(text) * (font_size_pt * 0.56)


def _split_long_token_pt(
    token: str,
    max_width_pt: float,
    font_size_pt: float,
    bold: bool = False,
) -> list[tuple[str, float]]:
    """Break an over-wide token (e.g. long URL) so it never overflows max_width_pt."""
    parts: list[tuple[str, float]] = []
    cur = ""
    cur_w = 0.0
    for ch in token:
        cand = cur + ch
        cand_w = _measure_pt(cand, font_size_pt, bold=bold)
        if cand_w > max_width_pt and cur:
            parts.append((cur, cur_w))
            cur = ch
            cur_w = _measure_pt(ch, font_size_pt, bold=bold)
        else:
            cur = cand
            cur_w = cand_w
    if cur:
        parts.append((cur, cur_w))
    return parts


def wrap_text_pt(
    text: str,
    max_width_pt: float,
    font_size_pt: float,
    *,
    bold: bool = False,
) -> list[list[tuple[str, float, float]]]:
    """Word-wrap ``text`` using real font metrics in PDF points.

    Returns a list of visual lines; each line is a list of
    ``(word, x_offset_pt, width_pt)`` tuples.
    """
    max_w = max(float(max_width_pt), 24.0)
    space_w = _measure_pt(" ", font_size_pt, bold=bold)
    lines: list[list[tuple[str, float, float]]] = []

    raw_paragraphs = text.split("\n") if text else [""]
    for para in raw_paragraphs:
        words = para.split()
        if not words:
            lines.append([])
            continue
        cur_line: list[tuple[str, float, float]] = []
        cur_x = 0.0
        for word in words:
            w_pt = _measure_pt(word, font_size_pt, bold=bold)
            if w_pt > max_w:
                if cur_line:
                    lines.append(cur_line)
                    cur_line = []
                    cur_x = 0.0
                for chunk, chunk_w in _split_long_token_pt(word, max_w, font_size_pt, bold=bold):
                    if cur_line and cur_x + space_w + chunk_w > max_w:
                        lines.append(cur_line)
                        cur_line = []
                        cur_x = 0.0
                    cur_line.append((chunk, cur_x, chunk_w))
                    cur_x += chunk_w
                    if chunk_w >= max_w * 0.85:
                        lines.append(cur_line)
                        cur_line = []
                        cur_x = 0.0
                continue

            if cur_line and (cur_x + space_w + w_pt > max_w):
                lines.append(cur_line)
                cur_line = [(word, 0.0, w_pt)]
                cur_x = w_pt
            else:
                x_pos = (cur_x + space_w) if cur_line else 0.0
                cur_line.append((word, x_pos, w_pt))
                cur_x = x_pos + w_pt
        if cur_line:
            lines.append(cur_line)

    return lines or [[]]


def measure_table_row_height_pt(
    cells: list[str],
    table_width_pt: float,
    *,
    bold: bool = False,
) -> tuple[float, float]:
    """Fast ``(row_height_pt, cell_width_pt)`` for pagination without building wrapped lines for short cells."""
    cell_count = max(len(cells), 1)
    cell_w = table_width_pt / cell_count
    inner_w = max(cell_w - 2.0 * CELL_PAD_X, 20.0)
    # Conservative max character width (~0.68 * font_size_pt): any single-line cell
    # shorter than this threshold is guaranteed to fit on 1 line (20 pt) without
    # invoking Pillow font measurement.
    safe_chars = int(inner_w / (CELL_FONT_PT * (0.72 if bold else 0.66)))
    max_lines = 1
    for c in cells:
        s = str(c)
        if "\n" not in s and len(s) <= safe_chars:
            continue
        lines = wrap_text_pt(s, inner_w, CELL_FONT_PT, bold=bold)
        if len(lines) > max_lines:
            max_lines = len(lines)
    row_h = max(CELL_MIN_ROW_H, max_lines * CELL_LINE_H + 2.0 * CELL_PAD_Y)
    return row_h, cell_w


def measure_table_row_pt(
    cells: list[str],
    table_width_pt: float,
    *,
    bold: bool = False,
) -> tuple[float, float, list[list[list[tuple[str, float, float]]]]]:
    """Compute ``(row_height_pt, cell_width_pt, wrapped_cells)`` for a table row."""
    cell_count = max(len(cells), 1)
    cell_w = table_width_pt / cell_count
    inner_w = max(cell_w - 2.0 * CELL_PAD_X, 20.0)
    wrapped_cells = [
        wrap_text_pt(str(c), inner_w, CELL_FONT_PT, bold=bold)
        for c in cells
    ]
    max_lines = max((len(w) for w in wrapped_cells), default=1)
    row_h = max(CELL_MIN_ROW_H, max_lines * CELL_LINE_H + 2.0 * CELL_PAD_Y)
    return row_h, cell_w, wrapped_cells


def paginate_document(
    doc: "Document",
    page_width: float = A4_WIDTH,
    page_height: float = A4_HEIGHT,
    margin: float = A4_MARGIN,
) -> "Document":
    """Paginate office/text documents without geometry into standard A4 pages."""
    from .model import Document, Page

    # If the document already has explicit geometry on its pages/blocks, keep it.
    has_geometry = any(
        p.width > 0 and p.height > 0 and any(b.bbox is not None for b in p.blocks)
        for p in doc.pages
    )
    if has_geometry:
        return doc

    content_w = max(page_width - 2 * margin, 100.0)
    max_y = page_height - margin

    all_blocks: list[Block] = []
    for p in doc.pages:
        all_blocks.extend(p.blocks)

    build_word_spans = len(all_blocks) <= 2000
    pages: list[Page] = []
    current_page_idx = 0
    current_blocks: list[Block] = []
    y = margin

    def _flush_page() -> None:
        nonlocal current_page_idx, current_blocks, y
        pages.append(
            Page(
                index=current_page_idx,
                width=page_width,
                height=page_height,
                blocks=current_blocks,
            )
        )
        current_page_idx += 1
        current_blocks = []
        y = margin

    for block in all_blocks:
        is_heading = is_heading_block(block)
        is_bold = is_heading or bool(block.style.get("bold"))
        font_pt = HEADING_FONT_PT if is_heading else BODY_FONT_PT
        line_h = HEADING_LINE_H if is_heading else BODY_LINE_H

        if block.kind == "table" and block.children:
            table_w = content_w
            # Paginate table rows cleanly so large tables split across pages instead of overflowing.
            row_entries: list[tuple[Block, list[str], float, float]] = []
            for r_idx, row in enumerate(block.children):
                cells = row.cells or [c.text for c in row.children] or [row.text]
                row_h, cell_w = measure_table_row_height_pt(cells, table_w, bold=(r_idx == 0))
                row_entries.append((row, cells, row_h, cell_w))

            chunk_rows: list[Block] = []
            chunk_start_y = y
            row_y = y
            for r_idx, (row, cells, row_h, cell_w) in enumerate(row_entries):
                if (chunk_rows or current_blocks) and (row_y + row_h > max_y):
                    if chunk_rows:
                        part_block = (
                            block
                            if len(chunk_rows) == len(block.children)
                            else Block(
                                kind="table",
                                text="\n".join(r.text for r in chunk_rows),
                                bbox=(margin, chunk_start_y, margin + table_w, row_y),
                                style=dict(block.style),
                                children=chunk_rows,
                                source_ref=dict(block.source_ref),
                                label=block.label,
                            )
                        )
                        part_block.bbox = (margin, chunk_start_y, margin + table_w, row_y)
                        current_blocks.append(part_block)
                        chunk_rows = []
                    _flush_page()
                    chunk_start_y = y
                    row_y = y

                row.bbox = (margin, row_y, margin + table_w, row_y + row_h)
                row_text = row.text or " | ".join(cells)
                row_spans: list[Span] = []
                cur_cell_x = margin
                char_offset = 0
                for cell_str in cells:
                    c_box: BBox = (cur_cell_x, row_y, cur_cell_x + cell_w, row_y + row_h)
                    pos = row_text.find(cell_str, char_offset)
                    if pos == -1:
                        pos = char_offset
                    start = pos
                    end = pos + len(cell_str)
                    char_offset = end
                    row_spans.append(Span(start=start, end=end, page=current_page_idx, bbox=c_box))
                    cur_cell_x += cell_w
                row.spans = row_spans
                chunk_rows.append(row)
                row_y += row_h

            if chunk_rows:
                if len(chunk_rows) == len(block.children):
                    block.bbox = (margin, chunk_start_y, margin + table_w, row_y)
                    current_blocks.append(block)
                else:
                    part_block = Block(
                        kind="table",
                        text="\n".join(r.text for r in chunk_rows),
                        bbox=(margin, chunk_start_y, margin + table_w, row_y),
                        style=dict(block.style),
                        children=chunk_rows,
                        source_ref=dict(block.source_ref),
                        label=block.label,
                    )
                    current_blocks.append(part_block)
            y = row_y + 8.0
            continue

        if block.cells is not None:
            row_h, cell_w = measure_table_row_height_pt(block.cells, content_w, bold=False)
            if current_blocks and (y + row_h > max_y):
                _flush_page()
            block.bbox = (margin, y, margin + content_w, y + row_h)
            row_text = block.text or " | ".join(block.cells)
            row_spans = []
            cur_cell_x = margin
            char_offset = 0
            for cell_str in block.cells:
                c_box = (cur_cell_x, y, cur_cell_x + cell_w, y + row_h)
                pos = row_text.find(cell_str, char_offset)
                if pos == -1:
                    pos = char_offset
                start = pos
                end = pos + len(cell_str)
                char_offset = end
                row_spans.append(Span(start=start, end=end, page=current_page_idx, bbox=c_box))
                cur_cell_x += cell_w
            block.spans = row_spans
            current_blocks.append(block)
            y += row_h
            continue

        if block.kind == "image":
            w_pt = float(block.source_ref.get("width_pt") or block.style.get("width_pt") or 200.0)
            h_pt = float(block.source_ref.get("height_pt") or block.style.get("height_pt") or 150.0)
            avail_w = max(content_w, 50.0)
            avail_h = max(page_height - 2 * margin, 50.0)
            if w_pt > avail_w:
                ratio = avail_w / w_pt
                w_pt = avail_w
                h_pt = max(20.0, h_pt * ratio)
            if h_pt > avail_h:
                ratio = avail_h / h_pt
                h_pt = avail_h
                w_pt = max(20.0, w_pt * ratio)
            b_height = h_pt
            if current_blocks and (y + b_height > max_y):
                _flush_page()
            block.bbox = (margin, y, margin + w_pt, y + b_height)
            current_blocks.append(block)
            y += b_height + 6.0
            continue

        wrapped = wrap_text_pt(block.text, content_w, font_pt, bold=is_bold)
        b_height = max(1, len(wrapped)) * line_h
        if current_blocks and (y + b_height > max_y):
            _flush_page()

        max_line_w = max(
            (x_off + w_pt for line in wrapped for _, x_off, w_pt in line),
            default=20.0,
        )
        block.bbox = (
            margin,
            y,
            min(margin + max(max_line_w, 20.0), margin + content_w),
            y + b_height,
        )

        if build_word_spans:
            spans: list[Span] = []
            char_idx = 0
            cur_y = y
            for line in wrapped:
                for w_text, x_off, w_pt in line:
                    w_idx = block.text.find(w_text, char_idx)
                    if w_idx != -1:
                        char_idx = w_idx
                    w_box: BBox = (
                        margin + x_off,
                        cur_y,
                        margin + x_off + max(w_pt, 2.0),
                        cur_y + line_h,
                    )
                    spans.append(
                        Span(
                            start=char_idx,
                            end=char_idx + len(w_text),
                            page=current_page_idx,
                            bbox=w_box,
                        )
                    )
                    char_idx += len(w_text)
                cur_y += line_h
            block.spans = spans

        current_blocks.append(block)
        y += b_height + (8.0 if is_heading else 4.0)

    if current_blocks or not pages:
        pages.append(
            Page(
                index=current_page_idx,
                width=page_width,
                height=page_height,
                blocks=current_blocks,
            )
        )

    return Document(
        path=doc.path,
        kind=doc.kind,
        pages=pages,
        meta=dict(doc.meta),
    )


def project_document_to_pdf_geometry(doc: "Document", pdf_path: "Path") -> "Document | None":
    """Map native office ``Document`` blocks onto the real word boxes of a preview PDF.

    Keeps the native OOXML/OLE2 text, styles, and table structure intact while
    assigning exact page indices and word bounding boxes from ``pdf_path`` so
    highlight rectangles align pixel-for-pixel with the rendered Office pages.
    Returns ``None`` if the PDF cannot be read or matches too few blocks.
    """
    import math
    import re
    from collections import defaultdict
    import pdfplumber
    from .model import Document, Page

    def _norm(tok: str) -> str:
        return re.sub(r"\W+", "", tok.casefold())

    try:
        pdf_pages_meta: list[tuple[float, float]] = []
        pdf_words: list[tuple[int, str, BBox]] = []
        with pdfplumber.open(pdf_path) as pdf:
            if not pdf.pages:
                return None
            for p_idx, p in enumerate(pdf.pages):
                w = float(p.width or A4_WIDTH)
                h = float(p.height or A4_HEIGHT)
                pdf_pages_meta.append((w, h))
                raw_words = p.extract_words(use_text_flow=False, keep_blank_chars=False) or []
                # Sort strictly in visual reading order (top-to-bottom line bands, left-to-right).
                raw_words.sort(key=lambda wd: (round(float(wd["top"]) / 3.0), float(wd["x0"])))
                for wd in raw_words:
                    nt = _norm(wd.get("text", ""))
                    if not nt:
                        continue
                    box: BBox = (
                        float(wd["x0"]),
                        float(wd["top"]),
                        float(wd["x1"]),
                        float(wd["bottom"]),
                    )
                    pdf_words.append((p_idx, nt, box))
    except Exception:
        return None

    if not pdf_pages_meta or not pdf_words:
        return None

    token_index: dict[str, list[int]] = defaultdict(list)
    for idx, (_, nt, _) in enumerate(pdf_words):
        token_index[nt].append(idx)

    all_blocks: list[Block] = []
    for p in doc.pages:
        all_blocks.extend(p.blocks)

    n_pdf_words = len(pdf_words)
    cursor = 0
    matched_text_blocks = 0
    total_text_blocks = 0
    page_buckets: list[list[Block]] = [[] for _ in pdf_pages_meta]
    last_page = 0

    def _score_from(start_pdf_idx: int, norm_tokens: list[tuple[int, int, str]]) -> tuple[int, int, list[Span]]:
        """Try matching ``norm_tokens`` starting at ``start_pdf_idx``."""
        spans: list[Span] = []
        pos = start_pdf_idx
        start_page = pdf_words[start_pdf_idx][0]
        for m_start, m_end, nt in norm_tokens:
            end_i = min(n_pdf_words, pos + 18)
            found: int | None = None
            for i in range(pos, end_i):
                p_idx, pw, _ = pdf_words[i]
                if p_idx > start_page + 1:
                    break
                if pw == nt or (len(nt) >= 3 and (pw.startswith(nt) or nt.startswith(pw))):
                    found = i
                    break
            if found is not None:
                p_idx, _, box = pdf_words[found]
                spans.append(Span(start=m_start, end=m_end, page=p_idx, bbox=box))
                pos = found + 1
        return len(spans), pos, spans

    def _match_text(text: str, *, advance_cursor: bool = True) -> tuple[int | None, list[Span], BBox | None]:
        nonlocal cursor
        norm_tokens: list[tuple[int, int, str]] = []
        for m in re.finditer(r"\S+", text):
            nt = _norm(m.group(0))
            if nt:
                norm_tokens.append((m.start(), m.end(), nt))
        if not norm_tokens:
            return None, [], None

        min_required = max(1, math.ceil(len(norm_tokens) * 0.5))

        # Collect candidate start indices in the PDF word stream:
        # 1) Local forward window near cursor (fast path).
        # 2) Global inverted-index lookup on the first distinctive token (handles headers/footers/tables/page jumps).
        candidates: list[int] = []
        first_nt = norm_tokens[0][2]
        local_end = min(n_pdf_words, cursor + 180)
        for i in range(cursor, local_end):
            pw = pdf_words[i][1]
            if pw == first_nt or (len(first_nt) >= 3 and (pw.startswith(first_nt) or first_nt.startswith(pw))):
                candidates.append(i)
                if len(candidates) >= 8:
                    break

        best_count = 0
        best_end_pos = cursor
        best_spans: list[Span] = []

        for cand in candidates:
            cnt, end_pos, spans = _score_from(cand, norm_tokens)
            if cnt > best_count:
                best_count = cnt
                best_end_pos = end_pos
                best_spans = spans
                if cnt == len(norm_tokens):
                    break

        if best_count < min_required:
            # Global fallback via inverted index (prefer anchor token that is rarest / most distinctive).
            anchor_idx = 0
            best_rarity = 10**9
            for t_idx, (_, _, nt) in enumerate(norm_tokens[:6]):
                hits = token_index.get(nt)
                if hits and len(hits) < best_rarity:
                    best_rarity = len(hits)
                    anchor_idx = t_idx
            anchor_nt = norm_tokens[anchor_idx][2]
            global_hits = token_index.get(anchor_nt) or []
            # Order hits by proximity to cursor (preferring forward hits first).
            ordered_hits = sorted(
                global_hits,
                key=lambda h: (0 if h >= cursor else 1, abs(h - cursor)),
            )[:16]
            for hit in ordered_hits:
                cand_start = max(0, hit - anchor_idx - 2)
                cnt, end_pos, spans = _score_from(cand_start, norm_tokens)
                if cnt > best_count:
                    best_count = cnt
                    best_end_pos = end_pos
                    best_spans = spans
                    if cnt == len(norm_tokens):
                        break

        if best_count < min_required or not best_spans:
            return None, [], None

        primary_page = best_spans[0].page
        if advance_cursor:
            cursor = best_end_pos
        same_page_boxes = [s.bbox for s in best_spans if s.page == primary_page]
        return primary_page, best_spans, union(same_page_boxes)

    for block in all_blocks:
        is_hf = block.label in ("header", "footer") or bool(
            block.style.get("header") or block.style.get("footer")
        )
        if block.kind == "table" and block.children:
            table_page: int | None = None
            row_boxes: list[BBox] = []
            for row in block.children:
                total_text_blocks += 1
                r_page, r_spans, r_box = _match_text(row.text, advance_cursor=not is_hf)
                if r_page is not None:
                    matched_text_blocks += 1
                    row.spans = r_spans
                    row.bbox = r_box
                    if table_page is None:
                        table_page = r_page
                    if r_box is not None and r_page == table_page:
                        row_boxes.append(r_box)
            target_p = table_page if table_page is not None else last_page
            if not is_hf:
                last_page = target_p
            block.bbox = union(row_boxes)
            page_buckets[target_p].append(block)
            continue

        if block.text.strip():
            total_text_blocks += 1
            b_page, b_spans, b_box = _match_text(block.text, advance_cursor=not is_hf)
            if b_page is not None:
                matched_text_blocks += 1
                block.spans = b_spans
                block.bbox = b_box
                if not is_hf:
                    last_page = b_page
            target_p = b_page if b_page is not None else last_page
            page_buckets[target_p].append(block)
        else:
            page_buckets[last_page].append(block)

    # Safety guard: if almost nothing matched (e.g. scan/unusual encoding), fall back.
    if total_text_blocks >= 4 and (matched_text_blocks / total_text_blocks) < 0.25:
        return None

    pages = [
        Page(
            index=i,
            width=w,
            height=h,
            blocks=page_buckets[i],
        )
        for i, (w, h) in enumerate(pdf_pages_meta)
    ]
    return Document(
        path=doc.path,
        kind=doc.kind,
        pages=pages,
        meta={**doc.meta, "office_preview_pdf": str(pdf_path)},
    )
