"""Page rasterisation shared by the page viewer and the visual diff.

pdfium is not safe to call from several threads at once, so every render goes
through one process-wide lock. Both the PNG endpoint and the pixel comparison
use this module, which keeps the two from racing each other.
"""

from __future__ import annotations

import io
import sys
import threading
from collections import OrderedDict
from functools import lru_cache
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

#: Images are large (a page at 96 dpi is ~2.3 MB in RGB); keep few of them.
_MAX_IMAGES = 16
_MAX_PNGS = 96
_MAX_DOCS = 6

_LOCK = threading.Lock()
_IMAGES: "OrderedDict[tuple[str, int, int], Image.Image]" = OrderedDict()
_PNGS: "OrderedDict[tuple[str, int, int], bytes]" = OrderedDict()
_PDF_DOCS: "OrderedDict[tuple[str, int], Any]" = OrderedDict()
_SHEET_DOCS: "OrderedDict[tuple[str, int], Any]" = OrderedDict()


def _key(path: Path, index: int, dpi: int) -> tuple[str, int, int]:
    return (str(path), int(index), int(dpi))


def _doc_key(path: Path) -> tuple[str, int]:
    try:
        mtime = path.stat().st_mtime_ns
    except OSError:
        mtime = 0
    return (str(path), mtime)


_IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"}


def is_renderable_path(path: str | Path) -> bool:
    """Whether a file on disk can be rasterised as page images."""
    from .adapters import supported_extensions

    suffix = Path(path).suffix.lower()
    return suffix == ".pdf" or suffix in _IMAGE_SUFFIXES or suffix in supported_extensions()


@lru_cache(maxsize=32)
def _get_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    if sys.platform == "win32":
        font_names = (
            ["arialbd.ttf", "segoeuib.ttf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"]
            if bold
            else ["arial.ttf", "segoeui.ttf", "LiberationSans-Regular.ttf", "DejaVuSans.ttf"]
        )
    else:
        font_names = (
            ["LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf", "arialbd.ttf", "Cantarell-Bold.otf"]
            if bold
            else ["LiberationSans-Regular.ttf", "DejaVuSans.ttf", "arial.ttf", "Cantarell-Regular.otf"]
        )
    for name in font_names:
        try:
            return ImageFont.truetype(name, size)
        except (OSError, ImportError):
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _render_pdf_page(pdf_path: Path, index: int, dpi: int) -> Image.Image:
    """Render one page from a PDF file via pypdfium2 (caller holds ``_LOCK``)."""
    import pypdfium2 as pdfium

    dkey = _doc_key(pdf_path)
    document = _PDF_DOCS.get(dkey)
    if document is not None:
        _PDF_DOCS.move_to_end(dkey)
    else:
        document = pdfium.PdfDocument(pdf_path.read_bytes())
        _PDF_DOCS[dkey] = document
        _PDF_DOCS.move_to_end(dkey)
        while len(_PDF_DOCS) > _MAX_DOCS:
            _, old_doc = _PDF_DOCS.popitem(last=False)
            try:
                old_doc.close()
            except Exception:
                pass
    if index < 0 or index >= len(document):
        raise IndexError(f"page {index} does not exist")
    page = document[index]
    try:
        bitmap = page.render(scale=max(dpi, 24) / 72)
        try:
            return bitmap.to_pil().convert("RGB")
        finally:
            bitmap.close()
    finally:
        page.close()


def render_sheet_page(path: str | Path, index: int, dpi: int = 96) -> Image.Image:
    """Render one paginated page of an office/text document into an A4 sheet image."""
    from .adapters import load
    from .layout import (
        A4_MARGIN,
        BODY_FONT_PT,
        BODY_LINE_H,
        CELL_FONT_PT,
        CELL_LINE_H,
        CELL_PAD_X,
        CELL_PAD_Y,
        HEADING_FONT_PT,
        HEADING_LINE_H,
        get_sheet_font,
        is_heading_block,
        measure_table_row_pt,
        paginate_document,
        wrap_text_pt,
    )

    target = Path(path)
    dkey = _doc_key(target)
    doc = _SHEET_DOCS.get(dkey)
    if doc is not None:
        _SHEET_DOCS.move_to_end(dkey)
    else:
        doc = paginate_document(load(target))
        _SHEET_DOCS[dkey] = doc
        _SHEET_DOCS.move_to_end(dkey)
        while len(_SHEET_DOCS) > _MAX_DOCS:
            _SHEET_DOCS.popitem(last=False)

    if index < 0 or index >= len(doc.pages):
        raise IndexError(f"page {index} does not exist (total: {len(doc.pages)})")

    page = doc.pages[index]
    width_pt = page.width or 595.0
    height_pt = page.height or 842.0
    scale = max(dpi, 24) / 72.0

    img_w = max(1, round(width_pt * scale))
    img_h = max(1, round(height_pt * scale))

    image = Image.new("RGB", (img_w, img_h), "#ffffff")
    draw = ImageDraw.Draw(image)

    title_font = get_sheet_font(max(10, round(HEADING_FONT_PT * scale)), bold=True)
    body_font = get_sheet_font(max(8, round(BODY_FONT_PT * scale)), bold=False)
    bold_body_font = get_sheet_font(max(8, round(BODY_FONT_PT * scale)), bold=True)
    cell_font = get_sheet_font(max(8, round(CELL_FONT_PT * scale)), bold=False)
    cell_bold_font = get_sheet_font(max(8, round(CELL_FONT_PT * scale)), bold=True)
    footer_font = get_sheet_font(max(7, round(8.5 * scale)), bold=False)

    content_w_pt = max(width_pt - 2.0 * A4_MARGIN, 100.0)

    def _draw_table_row(
        cells: list[str],
        row_x_pt: float,
        row_y_pt: float,
        table_w_pt: float,
        *,
        is_header: bool = False,
    ) -> float:
        row_h_pt, cell_w_pt, wrapped_cells = measure_table_row_pt(
            cells, table_w_pt, bold=is_header
        )
        fill_bg = "#f3f4f6" if is_header else "#fbfcfd"
        c_font = cell_bold_font if is_header else cell_font
        tx_pt = row_x_pt
        for wrapped_lines in wrapped_cells:
            draw.rectangle(
                [
                    tx_pt * scale,
                    row_y_pt * scale,
                    (tx_pt + cell_w_pt) * scale,
                    (row_y_pt + row_h_pt) * scale,
                ],
                outline="#d0d7de",
                fill=fill_bg,
            )
            ly_pt = row_y_pt + CELL_PAD_Y
            for line in wrapped_lines:
                for w_text, x_off_pt, _ in line:
                    draw.text(
                        ((tx_pt + CELL_PAD_X + x_off_pt) * scale, ly_pt * scale),
                        w_text,
                        fill="#111827" if is_header else "#24292e",
                        font=c_font,
                    )
                ly_pt += CELL_LINE_H
            tx_pt += cell_w_pt
        return row_h_pt

    for block in page.blocks:
        if not block.bbox:
            continue
        bx0, btop, bx1, _ = block.bbox
        px0 = bx0 * scale
        ptop = btop * scale

        if block.kind == "image":
            img_data = block.source_ref.get("data")
            zip_target = block.source_ref.get("zip_target")
            if not img_data and zip_target and target.is_file():
                try:
                    import zipfile

                    with zipfile.ZipFile(target) as zf:
                        img_data = zf.read(str(zip_target))
                except Exception:
                    img_data = None
            pic_w = max(1, round((bx1 - bx0) * scale))
            pic_h = max(1, round((block.bbox[3] - btop) * scale))
            pasted = False
            if img_data:
                try:
                    with Image.open(io.BytesIO(img_data)) as pic:
                        pic_rgb = pic.convert("RGB")
                        if (pic_w, pic_h) != pic_rgb.size:
                            pic_rgb = pic_rgb.resize((pic_w, pic_h), Image.Resampling.LANCZOS)
                        image.paste(pic_rgb, (round(px0), round(ptop)))
                        pasted = True
                except Exception:
                    pasted = False
            if not pasted:
                draw.rectangle([px0, ptop, px0 + pic_w, ptop + pic_h], outline="#d0d7de", fill="#f6f8fa")
                name = block.source_ref.get("name") or "Image"
                draw.text((px0 + 6 * scale, ptop + 6 * scale), f"[{name}]", fill="#57606a", font=body_font)
            continue

        if block.kind == "table" and block.children:
            table_w_pt = max(bx1 - bx0, 60.0)
            ty_pt = btop
            for r_idx, row in enumerate(block.children):
                cells = row.cells or [c.text for c in row.children] or [row.text]
                if not cells:
                    continue
                row_h_pt = _draw_table_row(cells, bx0, ty_pt, table_w_pt, is_header=(r_idx == 0))
                ty_pt += row_h_pt
            continue

        if block.cells is not None:
            table_w_pt = max(bx1 - bx0, 60.0)
            _draw_table_row(block.cells, bx0, btop, table_w_pt, is_header=False)
            continue

        is_heading = is_heading_block(block)
        is_bold = is_heading or bool(block.style.get("bold"))
        font = title_font if is_heading else (bold_body_font if is_bold else body_font)
        font_pt = HEADING_FONT_PT if is_heading else BODY_FONT_PT
        line_h_pt = HEADING_LINE_H if is_heading else BODY_LINE_H
        text_color = "#111827" if is_heading else "#24292e"

        text = block.text
        if not text:
            continue

        wrapped = wrap_text_pt(text, content_w_pt, font_pt, bold=is_bold)
        cur_y_pt = btop
        for line in wrapped:
            for w_text, x_off_pt, _ in line:
                draw.text(
                    ((bx0 + x_off_pt) * scale, cur_y_pt * scale),
                    w_text,
                    fill=text_color,
                    font=font,
                )
            cur_y_pt += line_h_pt

    footer_text = f"{index + 1} / {len(doc.pages)}"
    draw.text(
        ((width_pt - 54.0 - 20.0) * scale, (height_pt - 36.0) * scale),
        footer_text,
        fill="#9ca3af",
        font=footer_font,
    )

    return image


def render_page(path: str | Path, index: int, dpi: int = 96) -> Image.Image:
    """Render one PDF page or image frame to an RGB image. Cached, bounded, thread-safe."""
    target = Path(path)
    key = _key(target, index, dpi)
    with _LOCK:
        cached = _IMAGES.get(key)
        if cached is not None:
            _IMAGES.move_to_end(key)
            return cached

        if target.suffix.lower() in _IMAGE_SUFFIXES:
            with Image.open(target) as raw:
                n_frames = getattr(raw, "n_frames", 1) or 1
                if index < 0 or index >= n_frames:
                    raise IndexError(f"page {index} does not exist")
                if n_frames > 1:
                    raw.seek(index)
                dpi_info = raw.info.get("dpi")
                if dpi_info and dpi_info[0] >= 140.0 and target.suffix.lower() in (".tif", ".tiff"):
                    src_dpi_x = float(dpi_info[0])
                    src_dpi_y = float(dpi_info[1]) if dpi_info[1] > 0 else src_dpi_x
                else:
                    src_dpi_x = 96.0
                    src_dpi_y = 96.0
                width_pt = raw.width * 72.0 / src_dpi_x
                height_pt = raw.height * 72.0 / src_dpi_y
                scale = max(dpi, 24) / 72.0
                out_w = max(1, round(width_pt * scale))
                out_h = max(1, round(height_pt * scale))
                image = raw.convert("RGB")
                if (out_w, out_h) != image.size:
                    image = image.resize((out_w, out_h), Image.Resampling.LANCZOS)
        elif target.suffix.lower() == ".pdf":
            image = _render_pdf_page(target, index, dpi)
        else:
            from .office_preview import OFFICE_PREVIEW_SUFFIXES, office_preview_pdf

            preview_pdf = (
                office_preview_pdf(target)
                if target.suffix.lower() in OFFICE_PREVIEW_SUFFIXES
                else None
            )
            if preview_pdf is not None:
                try:
                    image = _render_pdf_page(preview_pdf, index, dpi)
                except Exception:
                    image = render_sheet_page(target, index, dpi)
            else:
                image = render_sheet_page(target, index, dpi)

        _IMAGES[key] = image
        _IMAGES.move_to_end(key)
        while len(_IMAGES) > _MAX_IMAGES:
            _IMAGES.popitem(last=False)
    return image


def render_page_png(path: str | Path, index: int, dpi: int = 96) -> bytes:
    """PNG bytes for the page viewer."""
    key = _key(Path(path), index, dpi)
    with _LOCK:
        cached = _PNGS.get(key)
        if cached is not None:
            _PNGS.move_to_end(key)
            return cached

    buffer = io.BytesIO()
    render_page(path, index, dpi).save(buffer, format="PNG", compress_level=1)
    data = buffer.getvalue()

    with _LOCK:
        _PNGS[key] = data
        _PNGS.move_to_end(key)
        while len(_PNGS) > _MAX_PNGS:
            _PNGS.popitem(last=False)
    return data


def clear_cache() -> None:
    """Drop rendered pages (tests and low-memory situations)."""
    with _LOCK:
        _IMAGES.clear()
        _PNGS.clear()
        _SHEET_DOCS.clear()
        while _PDF_DOCS:
            _, doc = _PDF_DOCS.popitem(last=False)
            try:
                doc.close()
            except Exception:
                pass
