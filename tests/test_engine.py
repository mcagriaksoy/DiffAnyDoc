from __future__ import annotations

from pathlib import Path

import pytest

from diffanydoc.core.adapters import load
from diffanydoc.core.diff import DiffOptions, compare
from diffanydoc.core.normalize import normalize_line
from diffanydoc.core.report.html import render_html

from .pdfgen import write_pdf


@pytest.fixture
def text_pair(tmp_path: Path) -> tuple[Path, Path]:
    left = tmp_path / "a.txt"
    right = tmp_path / "b.txt"
    left.write_text(
        "Sözleşme\n"
        "1. Taraflar\n"
        "Alıcı: Acme A.Ş.\n"
        "Satıcı: Beta Ltd.\n"
        "2. Bedel\n"
        "Toplam 10.000 TL.\n",
        encoding="utf-8",
    )
    right.write_text(
        "Sözleşme\n"
        "1. Taraflar\n"
        "Alıcı: Acme A.Ş.\n"
        "Satıcı: Gama Ltd.\n"
        "Ödeme 30 gün içinde yapılır.\n"
        "2. Bedel\n"
        "Toplam 12.500 TL.\n",
        encoding="utf-8",
    )
    return left, right


@pytest.fixture
def pdf_pair(tmp_path: Path) -> tuple[Path, Path]:
    left = write_pdf(
        tmp_path / "left.pdf",
        [["Invoice 2024-001", "Customer: Acme", "Total: 1000 EUR"]],
    )
    right = write_pdf(
        tmp_path / "right.pdf",
        [["Invoice 2024-001", "Customer: Acme", "Total: 1250 EUR"]],
    )
    return left, right


def test_normalize_ignores_typography_and_spacing() -> None:
    assert normalize_line("  “Merhaba”\u00a0 dünya ") == '"Merhaba" dünya'
    assert normalize_line("ABC", case_sensitive=False) == "abc"
    assert normalize_line("inter-\nactive") != normalize_line("interactive")


def test_identical_files_have_no_changes(text_pair: tuple[Path, Path]) -> None:
    left, _ = text_pair
    result = compare(left, left, DiffOptions(context=3))
    assert result.identical
    assert result.change_count == 0
    assert result.stats.similarity == 1.0


def test_changed_line_is_paired_not_split(text_pair: tuple[Path, Path]) -> None:
    result = compare(*text_pair, DiffOptions(context=1))
    kinds = [row.kind for row in result.rows]

    replaces = [row for row in result.rows if row.kind == "replace"]
    assert any(row.left and "Beta" in row.left.text for row in replaces)
    assert any(row.right and "Gama" in row.right.text for row in replaces)

    inserts = [row for row in result.rows if row.kind == "insert"]
    assert [row.right.text for row in inserts] == ["Ödeme 30 gün içinde yapılır."]
    assert "insert" in kinds
    assert result.stats.changed == 2
    assert result.stats.added == 1
    assert result.stats.removed == 0
    assert 0 < result.stats.similarity < 1


def test_removed_line_is_reported(text_pair: tuple[Path, Path]) -> None:
    result = compare(text_pair[1], text_pair[0], DiffOptions(context=1))
    deletes = [row.left.text for row in result.rows if row.kind == "delete"]
    assert deletes == ["Ödeme 30 gün içinde yapılır."]
    assert result.stats.removed == 1


def test_inline_segments_reconstruct_both_sides(text_pair: tuple[Path, Path]) -> None:
    result = compare(*text_pair, DiffOptions(context=1))
    for row in result.rows:
        if row.kind != "replace":
            continue
        left_text = "".join(segment.text for segment in row.left_inline or [])
        right_text = "".join(segment.text for segment in row.right_inline or [])
        assert left_text == row.left.text
        assert right_text == row.right.text


def test_case_insensitive_option(tmp_path: Path) -> None:
    left = tmp_path / "l.txt"
    right = tmp_path / "r.txt"
    left.write_text("Toplam Bedel\n", encoding="utf-8")
    right.write_text("toplam bedel\n", encoding="utf-8")
    assert not compare(left, right, DiffOptions()).identical
    assert compare(left, right, DiffOptions(case_sensitive=False)).identical


def test_pdf_adapter_extracts_lines(pdf_pair: tuple[Path, Path]) -> None:
    document = load(pdf_pair[0])
    assert document.kind == "pdf"
    assert document.page_count == 1
    texts = [block.text for block in document.pages[0].blocks]
    assert texts[0] == "Invoice 2024-001"
    assert "Total: 1000 EUR" in texts
    assert document.pages[0].blocks[0].bbox is not None


def test_pdf_diff_finds_amount_change(pdf_pair: tuple[Path, Path]) -> None:
    result = compare(*pdf_pair)
    assert not result.identical
    assert result.stats.changed == 1
    changed = [row for row in result.rows if row.kind == "replace"]
    assert changed and changed[0].left and "1000" in changed[0].left.text


def test_multipage_page_map(tmp_path: Path) -> None:
    left = write_pdf(
        tmp_path / "multi_l.pdf",
        [["Page one"], ["Page two"], ["Page three"]],
    )
    right = write_pdf(
        tmp_path / "multi_r.pdf",
        [["Page one"], ["Page two"], ["Page three"]],
    )
    result = compare(left, right)
    assert [(p.left, p.right) for p in result.page_map] == [(0, 0), (1, 1), (2, 2)]


def test_folding_keeps_context(tmp_path: Path) -> None:
    left = tmp_path / "fold_l.txt"
    right = tmp_path / "fold_r.txt"
    lines = [f"line {index}" for index in range(40)]
    left.write_text("\n".join(lines) + "\n", encoding="utf-8")
    changed = list(lines)
    changed[20] = "line 20 changed"
    right.write_text("\n".join(changed) + "\n", encoding="utf-8")

    result = compare(left, right, DiffOptions(context=2))
    hidden = sum(row.hidden_before for row in result.rows)
    assert hidden > 0
    assert len(result.rows) < len(lines)


def test_full_output_can_disable_folding(tmp_path: Path) -> None:
    left = tmp_path / "full_l.txt"
    right = tmp_path / "full_r.txt"
    lines = [f"line {index}" for index in range(20)]
    left.write_text("\n".join(lines) + "\n", encoding="utf-8")
    right.write_text("\n".join(reversed(lines)) + "\n", encoding="utf-8")
    result = compare(left, right, DiffOptions(fold_equal=False))
    assert all(row.hidden_before == 0 for row in result.rows)


def test_whitespace_edits_render_as_minor_in_html(tmp_path: Path) -> None:
    left = tmp_path / "space-a.txt"
    right = tmp_path / "space-b.txt"
    left.write_text("alpha beta\n", encoding="utf-8")
    right.write_text("alpha  beta\n", encoding="utf-8")

    result = compare(left, right, DiffOptions(collapse_whitespace=False))
    report = render_html(result, language="en")

    assert '<del class="minor"> </del>' in report
    assert '<ins class="minor">  </ins>' in report
    assert "--diff-minor-strong" in report


def test_fast_checksum_skips_loading_identical_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    left = tmp_path / "same-a.txt"
    right = tmp_path / "same-b.txt"
    left.write_text("Merhaba Dünya\nSatır 2\n", encoding="utf-8")
    right.write_text("Merhaba Dünya\nSatır 2\n", encoding="utf-8")

    def forbidden_load(_path: Path):
        raise AssertionError("load() must not be called when SHA-256 checksums match")

    monkeypatch.setattr("diffanydoc.core.diff.engine.load", forbidden_load)
    result = compare(left, right)

    assert result.identical is True
    assert result.byte_identical is True
    assert result.left_sha256 is not None
    assert result.left_sha256 == result.right_sha256
    assert result.rows == []
    assert result.stats.similarity == 1.0


def test_fast_check_can_be_disabled_to_parse_rows(tmp_path: Path) -> None:
    left = tmp_path / "parse-a.txt"
    right = tmp_path / "parse-b.txt"
    left.write_text("Satır 1\nSatır 2\n", encoding="utf-8")
    right.write_text("Satır 1\nSatır 2\n", encoding="utf-8")

    result = compare(left, right, DiffOptions(fast_check=False, fold_equal=False))
    assert result.identical is True
    assert result.byte_identical is True
    assert len(result.rows) == 2


def test_pdf_table_extraction_and_cell_alignment(tmp_path: Path) -> None:
    left = write_pdf(
        tmp_path / "table-l.pdf",
        [["Invoice Summary"]],
        tables=[
            [
                (
                    72.0,
                    700.0,
                    [150.0, 80.0, 100.0],
                    24.0,
                    [
                        ["Item", "Qty", "Price"],
                        ["Consulting", "10", "1000"],
                        ["Support", "5", "500"],
                    ],
                )
            ]
        ],
    )
    right = write_pdf(
        tmp_path / "table-r.pdf",
        [["Invoice Summary"]],
        tables=[
            [
                (
                    72.0,
                    700.0,
                    [150.0, 80.0, 100.0],
                    24.0,
                    [
                        ["Item", "Qty", "Price"],
                        ["Consulting", "10", "1250"],
                        ["Support", "5", "500"],
                    ],
                )
            ]
        ],
    )

    doc = load(left)
    kinds = [b.kind for b in doc.pages[0].blocks]
    assert "table" in kinds

    result = compare(left, right, DiffOptions(context=1))
    assert not result.identical
    changed = [r for r in result.rows if r.kind == "replace"]
    assert len(changed) == 1
    row = changed[0]
    assert row.left is not None and row.right is not None
    assert row.left.cells == ["Consulting", "10", "1000"]
    assert row.right.cells == ["Consulting", "10", "1250"]
    deleted = "".join(
        seg.text for seg in (row.left_inline or []) if seg.kind == "delete"
    )
    inserted = "".join(
        seg.text for seg in (row.right_inline or []) if seg.kind == "insert"
    )
    assert deleted == "1000"
    assert inserted == "1250"


def test_large_csv_comparison_is_fast_and_aligns_cells(tmp_path: Path) -> None:
    import time

    left = tmp_path / "large-a.csv"
    right = tmp_path / "large-b.csv"
    rows_a = ["id,name,department,salary"] + [
        f"{i},Employee {i},Engineering,{5000 + i}" for i in range(1, 3001)
    ]
    rows_b = list(rows_a)
    rows_b[1500] = "1500,Employee 1500,Engineering,99999"

    left.write_text("\n".join(rows_a) + "\n", encoding="utf-8")
    right.write_text("\n".join(rows_b) + "\n", encoding="utf-8")

    t0 = time.monotonic()
    result = compare(left, right, DiffOptions(fold_equal=False))
    elapsed = time.monotonic() - t0

    assert elapsed < 1.5, f"3000-row CSV took too long: {elapsed:.2f}s"
    assert result.left_kind == "csv"
    assert result.stats.changed == 1
    # Auto-folding keeps the DOM payload small on 3000-line files
    assert len(result.rows) < 50
    changed = [r for r in result.rows if r.kind == "replace"]
    assert len(changed) == 1
    assert changed[0].left is not None and changed[0].left.cells == [
        "1500",
        "Employee 1500",
        "Engineering",
        "6500",
    ]
    assert changed[0].right is not None and changed[0].right.cells == [
        "1500",
        "Employee 1500",
        "Engineering",
        "99999",
    ]


def test_detailed_reading_and_vocabulary_metrics(tmp_path: Path) -> None:
    f1 = tmp_path / "doc1.txt"
    f2 = tmp_path / "doc2.txt"

    # doc1 has 10 words, doc2 has 12 words (2 added words, 1 changed word)
    f1.write_text("The quick brown fox jumps over the lazy sleeping dog.\n\nSecond paragraph.\n", encoding="utf-8")
    f2.write_text("The fast brown fox leaps over the lazy sleeping dog.\n\nSecond modified paragraph with extra words.\n", encoding="utf-8")

    result = compare(f1, f2, DiffOptions())
    stats = result.stats

    assert stats.left_words > 0
    assert stats.right_words > stats.left_words
    assert stats.left_chars > 0
    assert stats.right_chars > 0
    assert stats.left_reading_time_min > 0
    assert stats.words_added > 0
    assert stats.words_removed > 0
    assert 0 < stats.change_density <= 1.0

    d = stats.as_dict()
    assert "left_words" in d
    assert "right_words" in d
    assert "left_reading_time_min" in d
    assert "change_density" in d


def test_ignore_headers_footers_filters_repeating_bands() -> None:
    from diffanydoc.core.diff.lines import document_lines
    from diffanydoc.core.model import Block, Document, Page

    doc = Document(
        path=Path("sample.pdf"),
        kind="pdf",
        pages=[
            Page(
                index=0,
                width=600.0,
                height=800.0,
                blocks=[
                    Block(kind="text", text="ACME Confidential", bbox=(50.0, 20.0, 200.0, 35.0)),
                    Block(kind="text", text="Body line 1", bbox=(50.0, 200.0, 200.0, 215.0)),
                    Block(kind="text", text="Page 1", bbox=(270.0, 760.0, 330.0, 775.0)),
                ],
            ),
            Page(
                index=1,
                width=600.0,
                height=800.0,
                blocks=[
                    Block(kind="text", text="ACME Confidential", bbox=(50.0, 20.0, 200.0, 35.0)),
                    Block(kind="text", text="Body line 2", bbox=(50.0, 200.0, 200.0, 215.0)),
                    Block(kind="text", text="Page 2", bbox=(270.0, 760.0, 330.0, 775.0)),
                ],
            ),
        ],
    )
    kept = document_lines(doc, ignore_headers_footers=True)
    assert [line.text for line in kept] == ["Body line 1", "Body line 2"]


def test_pdf_shifted_text_strict_vs_text_only_mode(tmp_path: Path) -> None:
    from diffanydoc.core.diff.geometry import change_rects

    lines = ["Invoice 2026-001", "Customer: Acme Corp", "Total: 1000 EUR"]
    left_pdf = write_pdf(tmp_path / "shift-left.pdf", [lines])
    # Shift the second line ("Customer: Acme Corp") 50pt to the right
    right_pdf = write_pdf(
        tmp_path / "shift-right.pdf",
        [lines],
        line_offsets={1: (50.0, 0.0)},
    )

    # 1. Strict (Full PDF / Visual & Position) mode flags the shifted line as a change
    strict_res = compare(
        left_pdf,
        right_pdf,
        DiffOptions(compare_mode="strict", fold_equal=False),
    )
    assert strict_res.identical is False
    assert strict_res.stats.changed == 1
    shifted_rows = [r for r in strict_res.rows if r.kind == "replace"]
    assert len(shifted_rows) == 1
    assert shifted_rows[0].moved is True
    assert shifted_rows[0].right is not None
    shift_meta = shifted_rows[0].right.style.get("position_shift")
    assert shift_meta is not None
    assert shift_meta["dx"] >= 45.0

    strict_rects = change_rects(strict_res)
    assert len(strict_rects["left"].get("0", [])) == 1
    assert len(strict_rects["right"].get("0", [])) == 1
    assert strict_rects["right"]["0"][0]["kind"] == "shift"

    # 2. Content / OCR-Only (text_only) mode ignores the positional shift as a diff
    text_only_res = compare(
        left_pdf,
        right_pdf,
        DiffOptions(compare_mode="text_only", fold_equal=False),
    )
    assert text_only_res.identical is True
    assert text_only_res.stats.changed == 0
    assert text_only_res.stats.similarity == 1.0
    assert all(r.kind == "equal" for r in text_only_res.rows)
    # Still preserves position_shift metadata for subtle non-error UI display
    assert text_only_res.rows[1].right is not None
    assert text_only_res.rows[1].right.style.get("position_shift") is not None

    text_only_rects = change_rects(text_only_res)
    assert text_only_rects["left"] == {}
    assert text_only_rects["right"] == {}


def test_pdf_reordered_and_shifted_blocks_numbered_and_paired(tmp_path: Path) -> None:
    from diffanydoc.core.diff.geometry import change_rects

    # Left PDF has 3 blocks in top-to-bottom order
    left_lines = [
        "1. Bolum: Kurumsal Giris",
        "2. Bolum: Teknik Sartname",
        "3. Bolum: Maliyet Tablosu",
    ]
    left_pdf = write_pdf(tmp_path / "reordered-left.pdf", [left_lines])

    # Right PDF has the exact same 3 blocks but in a different vertical order
    # AND shifted horizontally to the right
    right_lines = [
        "3. Bolum: Maliyet Tablosu",
        "1. Bolum: Kurumsal Giris",
        "2. Bolum: Teknik Sartname",
    ]
    right_pdf = write_pdf(
        tmp_path / "reordered-right.pdf",
        [right_lines],
        line_offsets={0: (80.0, 0.0), 1: (45.0, -20.0), 2: (60.0, -40.0)},
    )

    strict_res = compare(
        left_pdf,
        right_pdf,
        DiffOptions(compare_mode="strict", fold_equal=False),
    )
    # Must NOT produce any false deletions or insertions
    assert strict_res.stats.added == 0
    assert strict_res.stats.removed == 0
    assert len(strict_res.rows) == 3

    # Every row is paired (left and right both exist) with no inline word deletions/insertions
    shift_ids: list[int] = []
    for row in strict_res.rows:
        assert row.left is not None and row.right is not None
        assert row.left.text == row.right.text
        assert all(s.kind == "equal" for s in row.left_inline)
        assert all(s.kind == "equal" for s in row.right_inline)
        smeta = row.right.style.get("position_shift")
        assert smeta is not None
        shift_ids.append(smeta["id"])
        assert smeta["left_bbox"] is not None
        assert smeta["right_bbox"] is not None

    assert shift_ids == [1, 2, 3]

    rects = change_rects(strict_res)
    left_rects = rects["left"].get("0", [])
    right_rects = rects["right"].get("0", [])
    assert len(left_rects) == 3
    assert len(right_rects) == 3
    assert [r["shift_id"] for r in left_rects] == [1, 2, 3]
    assert all(r["kind"] == "shift" for r in right_rects)

    # In text_only mode, all 3 blocks are 100% equal with 0 changes
    text_only_res = compare(
        left_pdf,
        right_pdf,
        DiffOptions(compare_mode="text_only", fold_equal=False),
    )
    assert text_only_res.identical is True
    assert text_only_res.stats.added == 0
    assert text_only_res.stats.removed == 0
    assert text_only_res.stats.changed == 0
    assert text_only_res.stats.similarity == 1.0


def test_fixed_footer_copyright_not_flagged_as_shifted_when_body_changes() -> None:
    """An unmoved footer/copyright at the same (x, y) must stay equal even if the block above changes height."""
    from diffanydoc.core.model import Block, Document, Page

    left_doc = Document(
        path=Path("left.pdf"),
        kind="pdf",
        pages=[
            Page(
                index=0,
                width=595.0,
                height=842.0,
                blocks=[
                    Block(kind="text", text="Supply Voltage: 3.3 V", bbox=(50.0, 100.0, 260.0, 114.0)),
                    Block(kind="text", text="Copyright 2026 Acme Semiconductors", bbox=(50.0, 780.0, 320.0, 792.0)),
                ],
            )
        ],
    )
    right_doc = Document(
        path=Path("right.pdf"),
        kind="pdf",
        pages=[
            Page(
                index=0,
                width=595.0,
                height=842.0,
                blocks=[
                    Block(kind="text", text="Supply Voltage: 5.0 V", bbox=(50.0, 100.0, 260.0, 145.0)),
                    Block(kind="text", text="Copyright 2026 Acme Semiconductors", bbox=(50.0, 780.0, 320.0, 792.0)),
                ],
            )
        ],
    )
    result = compare(left_doc, right_doc, DiffOptions(compare_mode="strict", fold_equal=False))
    footer_rows = [r for r in result.rows if r.left and "Copyright" in r.left.text]
    assert len(footer_rows) == 1
    assert footer_rows[0].kind == "equal"
    assert not footer_rows[0].moved
    assert footer_rows[0].right is not None
    assert footer_rows[0].right.style.get("position_shift") is None


def test_identical_pdf_images_with_renumbered_xobject_names_match_equal() -> None:
    """Re-exported PDFs renumber internal image names (Im1 -> Im7); identical content must not diff."""
    from diffanydoc.core.model import Block, Document, Page

    left_doc = Document(
        path=Path("a.pdf"),
        kind="pdf",
        pages=[
            Page(
                index=0,
                width=595.0,
                height=842.0,
                blocks=[
                    Block(kind="text", text="Datasheet Rev 1", bbox=(50.0, 60.0, 200.0, 74.0)),
                    Block(
                        kind="image",
                        text="",
                        bbox=(420.0, 40.0, 540.0, 80.0),
                        source_ref={"name": "Im1", "fingerprint": "abc123def456"},
                    ),
                    Block(kind="text", text="   \u200b  ", bbox=(50.0, 400.0, 80.0, 412.0)),
                ],
            )
        ],
    )
    right_doc = Document(
        path=Path("b.pdf"),
        kind="pdf",
        pages=[
            Page(
                index=0,
                width=595.0,
                height=842.0,
                blocks=[
                    Block(kind="text", text="Datasheet Rev 1", bbox=(50.0, 60.0, 200.0, 74.0)),
                    Block(
                        kind="image",
                        text="",
                        bbox=(420.0, 40.0, 540.0, 80.0),
                        source_ref={"name": "Im7", "fingerprint": "abc123def456"},
                    ),
                ],
            )
        ],
    )
    result = compare(left_doc, right_doc, DiffOptions(compare_mode="strict", fold_equal=False))
    assert result.identical is True
    assert result.stats.added == 0
    assert result.stats.removed == 0
    assert result.stats.changed == 0


def test_pdf_diagonal_watermark_chars_filtered() -> None:
    """Oblique rotated watermark characters (e.g. 45° NDA stamp) must be excluded, keeping horizontal & vertical text."""
    from diffanydoc.core.adapters.pdf import _keep_non_watermark_obj

    # Normal horizontal text
    assert _keep_non_watermark_obj({"object_type": "char", "matrix": (1.0, 0.0, 0.0, 1.0, 72.0, 700.0)}) is True
    # Sheared / italic horizontal text (c != 0, b == 0)
    assert _keep_non_watermark_obj({"object_type": "char", "matrix": (1.0, 0.0, 0.25, 1.0, 72.0, 700.0)}) is True
    # 90° vertical axis label inside page body is kept; 90° outer-margin NDA banner is filtered
    assert _keep_non_watermark_obj(
        {"object_type": "char", "matrix": (0.0, 1.0, -1.0, 0.0, 140.0, 400.0), "x0": 140.0, "x1": 152.0},
        crop_x0=0.0,
        crop_x1=595.0,
    ) is True
    assert _keep_non_watermark_obj(
        {"object_type": "char", "matrix": (0.0, 1.0, -1.0, 0.0, 575.0, 400.0), "x0": 570.0, "x1": 584.0},
        crop_x0=0.0,
        crop_x1=595.0,
    ) is False
    # 45° diagonal NDA watermark
    assert _keep_non_watermark_obj({"object_type": "char", "matrix": (0.707, 0.707, -0.707, 0.707, 200.0, 300.0)}) is False
    # Non-char objects (lines, rects, images) always kept
    assert _keep_non_watermark_obj({"object_type": "rect", "matrix": (0.707, 0.707, -0.707, 0.707, 0.0, 0.0)}) is True


def test_aligned_page_with_uniform_duplex_margin_offset_produces_no_shift_arrows() -> None:
    """When an inserted page shifts numbering (p.1 -> p.2) and odd/even margins shift uniformly, no arrows fire."""
    from diffanydoc.core.model import Block, Document, Page

    body_texts = [
        "4. Customer Recommendations",
        "4.1 MTD API Version",
        "The usage of MTD API is highly recommended.",
        "4.2 Short Preamble Support",
        "4.3 MDIO Preamble Suppress Mode",
    ]
    left_blocks = [
        Block(kind="text", text=t, bbox=(40.0, 80.0 + i * 32.0, 460.0, 94.0 + i * 32.0))
        for i, t in enumerate(body_texts)
    ]
    # Same content on page index 1 (p.2), uniformly shifted +28pt right (odd-page margin) & +14pt down
    right_body_blocks = [
        Block(kind="text", text=t, bbox=(68.0, 94.0 + i * 32.0, 488.0, 108.0 + i * 32.0))
        for i, t in enumerate(body_texts)
    ]
    left_doc = Document(
        path=Path("rev_a.pdf"),
        kind="pdf",
        pages=[Page(index=0, width=595.0, height=842.0, blocks=left_blocks)],
    )
    right_doc = Document(
        path=Path("rev_b.pdf"),
        kind="pdf",
        pages=[
            Page(
                index=0,
                width=595.0,
                height=842.0,
                blocks=[Block(kind="text", text="Revision History Cover Page", bbox=(68.0, 100.0, 320.0, 114.0))],
            ),
            Page(index=1, width=595.0, height=842.0, blocks=right_body_blocks),
        ],
    )
    result = compare(left_doc, right_doc, DiffOptions(compare_mode="strict", fold_equal=False))
    matched_body = [r for r in result.rows if r.left is not None and r.right is not None]
    assert len(matched_body) == len(body_texts)
    assert all(r.kind == "equal" for r in matched_body)
    assert all(r.right.style.get("position_shift") is None for r in matched_body if r.right)









