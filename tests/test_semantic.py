"""Unit tests for ONNX semantic paragraph matching (multilingual-e5-small)."""

from __future__ import annotations

from pathlib import Path

from diffanydoc.core.model import Line, Row
from diffanydoc.core.semantic import (
    DEFAULT_EMBEDDING_MODEL,
    get_semantic_status,
    pair_semantic_rows,
)


def _line(text: str, num: int) -> Line:
    return Line(text=text, norm=text.lower(), page=0, number=num, style={})


def test_pair_semantic_rows_merges_rewritten_paragraphs() -> None:
    rows = [
        Row(kind="equal", left=_line("1. Genel Hükümler", 1), right=_line("1. Genel Hükümler", 1)),
        Row(
            kind="delete",
            left=_line("Ödeme fatura tarihinden itibaren 30 takvim günü içinde yapılır.", 2),
        ),
        Row(
            kind="delete",
            left=_line("Bu madde yalnızca gizlilik kurallarına dair eski bir nottur.", 3),
        ),
        Row(
            kind="insert",
            right=_line("Fatura bedelinin vadesi bir aydır ve havale ile ödenir.", 2),
        ),
        Row(
            kind="insert",
            right=_line("Tamamen farklı yeni bir teslimat adresi eklendi.", 3),
        ),
    ]

    # Deterministic mock embeddings: payment clauses point in the same direction (cos ~ 0.96),
    # unrelated clauses are orthogonal.
    def fake_embed(texts: list[str]) -> list[list[float]]:
        vecs: list[list[float]] = []
        for t in texts:
            if "Ödeme" in t or "vadesi" in t:
                vecs.append([0.96, 0.28, 0.0])
            elif "gizlilik" in t:
                vecs.append([0.0, 0.0, 1.0])
            else:
                vecs.append([0.0, 1.0, 0.0])
        return vecs

    paired = pair_semantic_rows(rows, threshold=0.78, embed_fn=fake_embed)
    # The two payment rows merged into 1 replace row; the 2 unrelated rows stayed separate.
    assert len(paired) == 4
    payment_row = paired[1]
    assert payment_row.kind == "replace"
    assert payment_row.left is not None and payment_row.right is not None
    assert "semantic_match" in payment_row.left.style
    assert "semantic_match" in payment_row.right.style
    assert payment_row.right.style["semantic_match"]["pct"] >= 90
    # Unrelated delete & insert remain untouched
    assert paired[2].kind == "delete"
    assert paired[3].kind == "insert"


def test_semantic_status_and_graceful_fallback(tmp_path: Path) -> None:
    status = get_semantic_status(ai_dir=tmp_path)
    assert status["model_id"] == DEFAULT_EMBEDDING_MODEL
    assert status["license"] == "MIT"
    assert status["size_mb"] == 129
    assert status["model_installed"] is False
    assert status["available"] is False

    rows = [
        Row(kind="delete", left=_line("Old wording that was removed completely.", 1)),
        Row(kind="insert", right=_line("New wording that replaced the old text.", 1)),
    ]
    # Without an installed model, pair_semantic_rows is a safe no-op.
    assert pair_semantic_rows(rows, ai_dir=tmp_path) == rows
