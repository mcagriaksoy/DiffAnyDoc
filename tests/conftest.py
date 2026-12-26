"""Tests import from the src layout; make the package importable in-place."""

from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).parent.parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


@pytest.fixture()
def pro_license(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    """Activate a temporary Ed25519 Pro Lifetime license for tests of Pro endpoints."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

    from diffanydoc import licensing

    priv = Ed25519PrivateKey.generate()
    pub_b64 = base64.urlsafe_b64encode(
        priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    ).decode("ascii")
    payload = {"expires_at": None, "license_id": "test-pro", "seats": 1, "tier": "pro_lifetime"}
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    sig = priv.sign(raw)
    token = (
        f"DADC-{base64.urlsafe_b64encode(raw).decode('ascii')}."
        f"{base64.urlsafe_b64encode(sig).decode('ascii')}"
    )
    cfg_dir = tmp_path / "lic_cfg"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("DIFFANYDOC_CONFIG_DIR", str(cfg_dir))
    mgr = licensing.LicenseManager(public_key_b64=pub_b64)
    monkeypatch.setattr(licensing, "_DEFAULT_MANAGER", mgr)
    ok, msg, _ = mgr.activate(token)
    assert ok, msg
    return token
