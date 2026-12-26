from __future__ import annotations

import base64
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

from diffanydoc import licensing


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii")


def _make_pair() -> tuple[Ed25519PrivateKey, str]:
    priv = Ed25519PrivateKey.generate()
    pub_b64 = _b64url(priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw))
    return priv, pub_b64


def _sign(priv: Ed25519PrivateKey, payload: dict) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    sig = priv.sign(raw)
    return f"DADC-{_b64url(raw)}.{_b64url(sig)}"


def test_verify_valid_lifetime_and_annual_keys() -> None:
    priv, pub_b64 = _make_pair()
    mgr = licensing.LicenseManager(public_key_b64=pub_b64)

    life_key = _sign(priv, {"tier": "pro_lifetime", "seats": 1, "expires_at": None, "license_id": "id-1"})
    ok, _, info = mgr.verify_license(life_key)
    assert ok and info is not None
    assert info["is_pro"] is True
    assert info["is_lifetime"] is True
    assert info["tier"] == "pro_lifetime"

    future = (datetime.now(timezone.utc) + timedelta(days=30)).strftime("%Y-%m-%d")
    ann_key = _sign(priv, {"tier": "pro_annual", "seats": 1, "expires_at": future, "license_id": "id-2"})
    ok, _, info = mgr.verify_license(ann_key)
    assert ok and info is not None
    assert info["is_lifetime"] is False
    assert info["expires_at"] == future


def test_reject_tampered_wrong_key_and_expired() -> None:
    priv, pub_b64 = _make_pair()
    other_priv, _ = _make_pair()
    mgr = licensing.LicenseManager(public_key_b64=pub_b64)

    wrong_sig = _sign(other_priv, {"tier": "pro_lifetime", "seats": 1, "expires_at": None})
    ok, msg, _ = mgr.verify_license(wrong_sig)
    assert not ok and "signature" in msg.lower()

    past = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d")
    expired = _sign(priv, {"tier": "pro_annual", "seats": 1, "expires_at": past})
    ok, msg, _ = mgr.verify_license(expired)
    assert not ok and "expired" in msg.lower()

    ok, _, _ = mgr.verify_license("DADC-not-valid")
    assert not ok


def test_activate_status_and_deactivate(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    priv, pub_b64 = _make_pair()
    monkeypatch.setenv("DIFFANYDOC_CONFIG_DIR", str(tmp_path))
    monkeypatch.setattr(licensing, "_DEFAULT_MANAGER", licensing.LicenseManager(public_key_b64=pub_b64))

    assert licensing.get_license_status()["active"] is False
    assert licensing.is_pro_active() is False

    token = _sign(priv, {"tier": "b2b_team", "seats": 5, "org_name": "Test GmbH", "expires_at": None})
    ok, _, st = licensing.get_license_manager().activate(token)
    assert ok and st["active"] is True
    assert st["org_name"] == "Test GmbH"
    assert st["seats"] == 5
    assert st["is_b2b"] is True
    assert licensing.is_pro_active() is True

    after = licensing.get_license_manager().deactivate()
    assert after["active"] is False
    assert licensing.is_pro_active() is False


def test_license_api_roundtrip(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    pytest.importorskip("httpx")
    from fastapi.testclient import TestClient

    from diffanydoc.web.server import create_app

    priv, pub_b64 = _make_pair()
    monkeypatch.setenv("DIFFANYDOC_CONFIG_DIR", str(tmp_path))
    monkeypatch.setattr(licensing, "_DEFAULT_MANAGER", licensing.LicenseManager(public_key_b64=pub_b64))

    client = TestClient(create_app())
    assert client.get("/api/license/status").json()["active"] is False

    bad = client.post("/api/license/activate", json={"key": "DADC-bad.key"})
    assert bad.status_code == 400
    assert bad.json()["ok"] is False

    token = _sign(priv, {"tier": "pro_lifetime", "seats": 1, "expires_at": None})
    good = client.post("/api/license/activate", json={"key": token})
    assert good.status_code == 200
    assert good.json()["ok"] is True
    assert client.get("/api/license/status").json()["tier"] == "pro_lifetime"

    rem = client.delete("/api/license")
    assert rem.status_code == 200
    assert rem.json()["status"]["active"] is False


def test_pro_endpoints_return_402_on_free_plan(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    pytest.importorskip("httpx")
    from fastapi.testclient import TestClient

    from diffanydoc.web.server import create_app

    monkeypatch.setenv("DIFFANYDOC_CONFIG_DIR", str(tmp_path / "empty_cfg"))
    monkeypatch.setattr(licensing, "_DEFAULT_MANAGER", licensing.LicenseManager())

    a = tmp_path / "a.txt"
    b = tmp_path / "b.txt"
    a.write_text("alpha\n", encoding="utf-8")
    b.write_text("beta\n", encoding="utf-8")

    client = TestClient(create_app())
    comp = client.post("/api/compare-paths", json={"left": str(a), "right": str(b)}).json()
    cid = comp["id"]

    # Free endpoints stay open
    assert client.get(f"/api/compare/{cid}/report").status_code == 200

    # Pro endpoints return 402 Payment Required with code="pro_required"
    gated = [
        client.get(f"/api/compare/{cid}/report.pdf"),
        client.get(f"/api/compare/{cid}/export-redline"),
        client.get(f"/api/compare/{cid}/xray/0/0.png"),
        client.post(f"/api/compare/{cid}/ai", json={"language": "en"}),
        client.post(f"/api/compare/{cid}/ai/row", json={"row_index": 0}),
        client.post("/api/ai/config", json={"preset": "qwen-0.5b-q2"}),
        client.post("/api/ai/download", json={"preset": "qwen-0.5b-q2"}),
        client.post("/api/compare-three-way", json={"base": str(a), "left": str(a), "right": str(b)}),
        client.post("/api/compare-directories/csv", json={"left": str(tmp_path), "right": str(tmp_path)}),
    ]
    for resp in gated:
        assert resp.status_code == 402, f"{resp.request.url} returned {resp.status_code}"
        assert resp.json()["code"] == "pro_required"
