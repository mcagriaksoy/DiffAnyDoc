from __future__ import annotations

from pathlib import Path

import pytest

from diffanydoc import history


@pytest.fixture(autouse=True)
def _isolated(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DIFFANYDOC_HISTORY_FILE", str(tmp_path / "h.json"))


def test_history_add_dedupe_limit_remove_clear() -> None:
    for i in range(8):
        history.add(f"a{i}.txt", f"b{i}.txt", f"/x/a{i}.txt", f"/x/b{i}.txt", 0.5)
    entries = history.load()
    assert len(entries) == history.MAX_ENTRIES
    assert entries[0]["left_name"] == "a7.txt"

    history.add("a7.txt", "b7.txt", "/x/a7.txt", "/x/b7.txt", 0.9)
    assert len(history.load()) == history.MAX_ENTRIES
    assert history.load()[0]["similarity"] == 0.9

    first = history.load()[0]["id"]
    assert all(e["id"] != first for e in history.remove(first))
    assert history.clear() == [] and history.load() == []


def test_history_stores_no_contents_and_survives_corrupt_file(tmp_path: Path) -> None:
    history.add("a.txt", "b.txt", None, None, None)
    assert set(history.load()[0]) == {
        "id", "left_name", "right_name", "left_path", "right_path", "similarity", "ts",
    }
    (tmp_path / "h.json").write_text("{not json", encoding="utf-8")
    assert history.load() == []


def test_history_api_roundtrip() -> None:
    pytest.importorskip("httpx")
    from fastapi.testclient import TestClient

    from diffanydoc.web.server import create_app

    client = TestClient(create_app())
    r = client.post("/api/history", json={"left_name": "a", "right_name": "b", "similarity": 0.8})
    entry = r.json()["entries"][0]
    assert client.get("/api/history").json()["entries"][0]["id"] == entry["id"]
    assert client.delete(f"/api/history/{entry['id']}").json()["entries"] == []
    client.post("/api/history", json={"left_name": "c", "right_name": "d"})
    assert client.delete("/api/history").json()["entries"] == []


def test_splash_contains_icon() -> None:
    from diffanydoc.desktop.app import splash_html

    assert "data:image/png;base64," in splash_html("en")
