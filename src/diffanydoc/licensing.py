"""Offline Ed25519 license verification for DiffAnyDoc (`DADC-...`).

Verifies signed license keys and `.key`/`.lic` files 100% offline using an
embedded Ed25519 public key. Zero network calls, zero telemetry.
"""

from __future__ import annotations

import base64
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

# Embedded Production Ed25519 Public Key (raw 32 bytes, URL-safe base64).
# Private key is stored offline outside this repository; never ship it in the app.
EMBEDDED_PUBLIC_KEY_B64 = "je1k4AL3XR5iHWij-I7sPOuAlBbW1WF2rXwtUFTRkBU="

KEY_PREFIX = "DADC-"
VALID_TIERS = ("pro_annual", "pro_lifetime", "b2b_team", "b2b_enterprise")
B2B_TIERS = ("b2b_team", "b2b_enterprise")
LIFETIME_TIERS = ("pro_lifetime", "b2b_enterprise")

TIER_LABELS = {
    "free": "Free",
    "pro_annual": "Pro Annual",
    "pro_lifetime": "Pro Lifetime",
    "b2b_team": "Team / Business",
    "b2b_enterprise": "Enterprise",
}


def _b64url_decode(data: str) -> bytes:
    cleaned = data.strip()
    return base64.urlsafe_b64decode(cleaned + "=" * (-len(cleaned) % 4))


def _canonical_json(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def get_user_config_dir() -> Path:
    """Return the primary per-user DiffAnyDoc config directory."""
    override = os.environ.get("DIFFANYDOC_CONFIG_DIR")
    if override:
        return Path(override)
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA")
        if appdata:
            return Path(appdata) / "DiffAnyDoc"
    return Path.home() / ".diffanydoc"


def get_saved_license_path() -> Path:
    return get_user_config_dir() / "license.key"


def get_license_search_paths() -> list[Path]:
    """Ordered candidate license file paths for silent activation (per-user then system-wide)."""
    candidates: list[Path] = []
    user_dir = get_user_config_dir()
    candidates.append(user_dir / "license.key")

    if user_dir.is_dir():
        try:
            for item in sorted(user_dir.iterdir()):
                if item.is_file() and item.suffix.lower() == ".lic":
                    candidates.append(item)
        except OSError:
            pass

    if not os.environ.get("DIFFANYDOC_CONFIG_DIR"):
        if sys.platform == "win32":
            sys_dir = Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData")) / "DiffAnyDoc"
        else:
            sys_dir = Path("/etc/diffanydoc")
        candidates.append(sys_dir / "license.key")
        if sys_dir.is_dir():
            try:
                for item in sorted(sys_dir.iterdir()):
                    if item.is_file() and item.suffix.lower() == ".lic":
                        candidates.append(item)
            except OSError:
                pass

    seen: set[str] = set()
    unique: list[Path] = []
    for path in candidates:
        norm = os.path.normpath(str(path))
        if norm not in seen:
            seen.add(norm)
            unique.append(path)
    return unique


class LicenseManager:
    """Verifies DiffAnyDoc Pro and B2B licenses completely offline."""

    def __init__(self, public_key_b64: str | None = None) -> None:
        raw_pub = _b64url_decode(public_key_b64 or EMBEDDED_PUBLIC_KEY_B64)
        self._public_key = Ed25519PublicKey.from_public_bytes(raw_pub)

    def verify_license(self, file_or_key: str) -> tuple[bool, str, dict[str, Any] | None]:
        if not file_or_key or not isinstance(file_or_key, str):
            return False, "Empty license input.", None
        stripped = file_or_key.strip()
        try:
            path = Path(stripped)
            if path.is_file():
                return self.verify_file(path)
        except OSError:
            pass
        return self.verify_key_string(stripped)

    def verify_file(self, file_path: Path | str) -> tuple[bool, str, dict[str, Any] | None]:
        target = Path(file_path)
        if not target.is_file():
            return False, "License file not found.", None
        try:
            content = target.read_text(encoding="utf-8").strip()
        except OSError as exc:
            return False, f"Failed to read license file: {exc}", None
        return self.verify_key_string(content)

    def verify_key_string(self, content: str) -> tuple[bool, str, dict[str, Any] | None]:
        if not content:
            return False, "Empty license key.", None
        raw = content.strip()

        # Format 1: Signed JSON object {"payload": {...}, "signature": "..."}
        if raw.startswith("{"):
            try:
                obj = json.loads(raw)
                payload = obj.get("payload")
                sig_b64 = obj.get("signature")
                if not isinstance(payload, dict) or not isinstance(sig_b64, str):
                    return False, "Invalid license JSON structure.", None
                payload_bytes = _canonical_json(payload)
                sig_bytes = _b64url_decode(sig_b64)
                return self._verify_claims(payload_bytes, sig_bytes, payload)
            except Exception as exc:
                return False, f"Malformed license JSON: {exc}", None

        # Format 2: Compact token DADC-<b64_payload>.<b64_sig>
        match = re.search(
            r"DADC-([A-Za-z0-9_=+\-.]+(?:\r?\n[A-Za-z0-9_=+\-.]+)*)",
            raw,
            re.IGNORECASE,
        )
        if match:
            compact = "".join(match.group(1).split()).rstrip(".,;:\"'")
        else:
            compact = "".join(raw.split())
            if compact.upper().startswith(KEY_PREFIX):
                compact = compact[len(KEY_PREFIX):]

        if "." not in compact:
            return False, "Invalid license key format.", None

        p_b64, s_b64 = compact.split(".", 1)
        if not p_b64 or not s_b64:
            return False, "Invalid license token segments.", None

        try:
            payload_bytes = _b64url_decode(p_b64)
            sig_bytes = _b64url_decode(s_b64)
            payload = json.loads(payload_bytes.decode("utf-8"))
            if not isinstance(payload, dict):
                return False, "Invalid license payload.", None
        except Exception as exc:
            return False, f"Invalid license encoding: {exc}", None

        return self._verify_claims(payload_bytes, sig_bytes, payload)

    def _verify_claims(
        self, payload_bytes: bytes, sig_bytes: bytes, payload: dict[str, Any]
    ) -> tuple[bool, str, dict[str, Any] | None]:
        try:
            self._public_key.verify(sig_bytes, payload_bytes)
        except InvalidSignature:
            return False, "Invalid cryptographic signature.", None
        except Exception as exc:
            return False, f"Signature verification error: {exc}", None

        tier = str(payload.get("tier") or "")
        if tier not in VALID_TIERS:
            return False, f"Unknown license tier: {tier!r}.", None

        is_lifetime = tier in LIFETIME_TIERS
        expires_at = payload.get("expires_at")
        if not is_lifetime and expires_at:
            try:
                exp_date = datetime.strptime(str(expires_at)[:10], "%Y-%m-%d").date()
            except ValueError:
                return False, "Invalid license expiry date.", None
            today = datetime.now(timezone.utc).date()
            if today > exp_date:
                return False, f"License expired on {exp_date.isoformat()}.", None

        seats = int(payload.get("seats") or 1)
        info: dict[str, Any] = {
            "license_id": str(payload.get("license_id") or ""),
            "tier": tier,
            "tier_label": TIER_LABELS.get(tier, tier),
            "is_pro": True,
            "is_lifetime": is_lifetime,
            "is_b2b": tier in B2B_TIERS,
            "seats": max(1, seats),
            "org_name": payload.get("org_name") or None,
            "issued_at": payload.get("issued_at") or None,
            "expires_at": None if is_lifetime else (str(expires_at)[:10] if expires_at else None),
        }
        return True, "License verified.", info

    def status(self) -> dict[str, Any]:
        """Return active license status from saved/system license files (offline)."""
        for path in get_license_search_paths():
            if not path.is_file():
                continue
            ok, msg, info = self.verify_file(path)
            if ok and info is not None:
                return {**info, "active": True, "source": str(path), "message": msg}
        return {
            "active": False,
            "tier": "free",
            "tier_label": TIER_LABELS["free"],
            "is_pro": False,
            "is_lifetime": False,
            "is_b2b": False,
            "seats": 1,
            "org_name": None,
            "issued_at": None,
            "expires_at": None,
            "license_id": None,
            "source": None,
            "message": "Free plan",
        }

    def activate(self, file_or_key: str) -> tuple[bool, str, dict[str, Any]]:
        """Verify and persist a license key to the per-user license file."""
        ok, msg, info = self.verify_license(file_or_key)
        if not ok or info is None:
            return False, msg, self.status()

        raw = file_or_key.strip()
        try:
            p = Path(raw)
            content = p.read_text(encoding="utf-8").strip() if p.is_file() else raw
        except OSError:
            content = raw

        target = get_saved_license_path()
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content + "\n", encoding="utf-8")
        except OSError as exc:
            return False, f"Could not save license: {exc}", self.status()

        return True, msg, {**info, "active": True, "source": str(target), "message": msg}

    def deactivate(self) -> dict[str, Any]:
        """Remove the per-user saved license file."""
        target = get_saved_license_path()
        try:
            if target.is_file():
                target.unlink()
        except OSError:
            pass
        return self.status()


_DEFAULT_MANAGER: LicenseManager | None = None


def get_license_manager() -> LicenseManager:
    global _DEFAULT_MANAGER
    if _DEFAULT_MANAGER is None:
        _DEFAULT_MANAGER = LicenseManager()
    return _DEFAULT_MANAGER


def get_license_status() -> dict[str, Any]:
    return get_license_manager().status()


PRO_FEATURES = (
    "pdf_report",
    "docx_redline",
    "xray",
    "three_way",
    "folder_csv",
    "local_ai",
)


class ProRequiredError(PermissionError):
    """Raised when a Pro feature is requested without an active license."""

    def __init__(self, feature: str) -> None:
        self.feature = feature
        super().__init__(
            f"This feature ({feature}) requires a DiffAnyDoc Pro license. "
            "Activate your key offline in Settings → License."
        )


def is_pro_active() -> bool:
    return bool(get_license_status().get("is_pro"))


def require_pro(feature: str) -> None:
    if not is_pro_active():
        raise ProRequiredError(feature)
