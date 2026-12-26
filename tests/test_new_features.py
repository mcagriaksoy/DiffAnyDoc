"""Tests for 500 error handling, metadata/hidden diff, DOCX redline export, 3-way diff, and detailed folder CSV."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from diffanydoc.core.diff import compare
from diffanydoc.core.diff.three_way import compare_three_way
from diffanydoc.core.inspect_meta import compare_metadata_and_hidden
from diffanydoc.core.report.docx_redline import render_redline_docx
from diffanydoc.web.server import create_app


@pytest.fixture()
def client() -> TestClient:
    return TestClient(create_app())


def test_corrupt_files_return_422_not_500(client: TestClient, tmp_path: Path) -> None:
    corrupt_docx = tmp_path / "broken.docx"
    corrupt_docx.write_bytes(b"not a zip file")
    good_txt = tmp_path / "good.txt"
    good_txt.write_text("hello world\n", encoding="utf-8")

    with corrupt_docx.open("rb") as f_bad, good_txt.open("rb") as f_good:
        resp = client.post(
            "/api/compare",
            files={
                "left": ("broken.docx", f_bad, "application/octet-stream"),
                "right": ("good.txt", f_good, "text/plain"),
            },
        )
    assert resp.status_code == 422
    assert "detail" in resp.json()

    corrupt_pdf = tmp_path / "broken.pdf"
    corrupt_pdf.write_bytes(b"%PDF-broken")
    with corrupt_pdf.open("rb") as f_pdf:
        pre = client.post(
            "/api/preload",
            files={"file": ("broken.pdf", f_pdf, "application/pdf")},
        )
    assert pre.status_code == 422


def test_metadata_and_hidden_chars_endpoint(client: TestClient, tmp_path: Path) -> None:
    a = tmp_path / "a.txt"
    b = tmp_path / "b.txt"
    a.write_text("Payment in 30 days.\n", encoding="utf-8")
    b.write_text("Payment\u200b in 30 days.\n", encoding="utf-8")

    with a.open("rb") as fa, b.open("rb") as fb:
        cmp_resp = client.post(
            "/api/compare",
            files={"left": ("a.txt", fa, "text/plain"), "right": ("b.txt", fb, "text/plain")},
        )
    assert cmp_resp.status_code == 200
    comp_id = cmp_resp.json()["id"]

    meta_resp = client.get(f"/api/compare/{comp_id}/metadata")
    assert meta_resp.status_code == 200
    data = meta_resp.json()
    assert data["hidden_characters"]["right_total"] == 1
    assert data["hidden_characters"]["left_total"] == 0

    direct = compare_metadata_and_hidden(a, b, "abc", "a\u202ebc")
    assert direct["hidden_characters"]["right_total"] == 1


def test_docx_redline_export(client: TestClient, tmp_path: Path, pro_license: str) -> None:
    a = tmp_path / "v1.txt"
    b = tmp_path / "v2.txt"
    a.write_text("Line one\nPay 30 days\n", encoding="utf-8")
    b.write_text("Line one\nPay 15 days\nExtra clause\n", encoding="utf-8")

    res = compare(a, b)
    docx_bytes = render_redline_docx(res)
    with zipfile.ZipFile(io.BytesIO(docx_bytes), "r") as zf:
        doc_xml = zf.read("word/document.xml").decode("utf-8")
        settings_xml = zf.read("word/settings.xml").decode("utf-8")
    assert "<w:trackRevisions/>" in settings_xml
    assert "<w:del " in doc_xml
    assert "<w:ins " in doc_xml

    with a.open("rb") as fa, b.open("rb") as fb:
        cmp_resp = client.post(
            "/api/compare",
            files={"left": ("v1.txt", fa, "text/plain"), "right": ("v2.txt", fb, "text/plain")},
        )
    comp_id = cmp_resp.json()["id"]
    dl = client.get(f"/api/compare/{comp_id}/export-redline")
    assert dl.status_code == 200
    assert dl.headers["content-type"].startswith(
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )


def test_three_way_compare_and_endpoint(client: TestClient, tmp_path: Path, pro_license: str) -> None:
    base = tmp_path / "base.txt"
    left = tmp_path / "left.txt"
    right = tmp_path / "right.txt"
    base.write_text("Alpha\nBeta\nGamma\nDelta\n", encoding="utf-8")
    left.write_text("Alpha\nBeta-A\nGamma\nDelta-A\n", encoding="utf-8")
    right.write_text("Alpha\nBeta\nGamma-B\nDelta-B\n", encoding="utf-8")

    res = compare_three_way(base, left, right)
    assert res.stats["unchanged"] == 1
    assert res.stats["left_only"] == 1
    assert res.stats["right_only"] == 1
    assert res.stats["conflicts"] == 1

    resp = client.post(
        "/api/compare-three-way",
        json={"base": str(base), "left": str(left), "right": str(right)},
    )
    assert resp.status_code == 200
    assert resp.json()["stats"]["conflicts"] == 1


def test_detailed_folder_csv_summary(client: TestClient, tmp_path: Path, pro_license: str) -> None:
    d1 = tmp_path / "dir_a"
    d2 = tmp_path / "dir_b"
    d1.mkdir()
    d2.mkdir()
    (d1 / "same.txt").write_text("identical\n", encoding="utf-8")
    (d2 / "same.txt").write_text("identical\n", encoding="utf-8")
    (d1 / "changed.txt").write_text("line 1\nline 2\n", encoding="utf-8")
    (d2 / "changed.txt").write_text("line 1\nline 2 edited\n", encoding="utf-8")

    resp = client.post(
        "/api/compare-directories/csv",
        json={"left": str(d1), "right": str(d2), "detailed": True},
    )
    assert resp.status_code == 200
    csv_text = resp.text
    assert "similarity_pct" in csv_text
    assert "changed.txt" in csv_text
    assert "100.0" in csv_text
