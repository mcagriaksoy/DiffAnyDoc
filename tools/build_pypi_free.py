"""Build a Free-only PyPI package (sdist + wheel) without Pro source code.

Usage:
    python tools/build_pypi_free.py
    # -> dist/pypi-free/diffanydoc-<version>-py3-none-any.whl
    # -> dist/pypi-free/diffanydoc-<version>.tar.gz

Copies the project into ``build/pypi-free/`` and replaces Pro-only modules
(license verifier, PDF audit report, DOCX Track Changes redline, and local AI
runner) with minimal Free-edition stubs before running ``python -m build``.
Your working tree in ``src/`` is never modified.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGING = ROOT / "build" / "pypi-free"
OUTDIR = ROOT / "dist" / "pypi-free"

COPY_FILES = ("pyproject.toml", "README.md", "LICENSE", "EULA.md", "PRIVACY.md", "NOTICE")

FREE_LICENSING_STUB = '''"""Free-edition stub for PyPI builds (Pro features live in the desktop installer)."""

from __future__ import annotations

from typing import Any

KEY_PREFIX = "DADC-"
VALID_TIERS: tuple[str, ...] = ()
TIER_LABELS = {"free": "Free"}


class ProRequiredError(PermissionError):
    """Raised when a Pro feature is requested in the PyPI Free edition."""

    def __init__(self, feature: str) -> None:
        self.feature = feature
        super().__init__(
            f"{feature} is available in DiffAnyDoc Pro. "
            "Download the desktop app at https://diffanydoc.com/#pricing"
        )


class _FreeLicenseManager:
    def status(self) -> dict[str, Any]:
        return {
            "active": False,
            "is_pro": False,
            "tier": "free",
            "tier_label": "Free",
            "edition": "pypi-free",
        }

    def activate(self, raw: str) -> tuple[bool, str, dict[str, Any]]:
        return (
            False,
            "Pro licenses are activated in the DiffAnyDoc desktop app "
            "(https://diffanydoc.com/#pricing).",
            self.status(),
        )

    def remove(self) -> dict[str, Any]:
        return self.status()


_MANAGER = _FreeLicenseManager()


def get_license_manager() -> _FreeLicenseManager:
    return _MANAGER


def get_license_status() -> dict[str, Any]:
    return _MANAGER.status()


def is_pro() -> bool:
    return False


def require_pro(feature: str) -> None:
    raise ProRequiredError(feature)
'''

FREE_PDF_STUB = '''"""PDF audit report stub for the PyPI Free edition."""

from __future__ import annotations

from typing import Any

from ...licensing import ProRequiredError


def render_pdf(*args: Any, **kwargs: Any) -> bytes:
    raise ProRequiredError("pdf_report")


def write_pdf_report(*args: Any, **kwargs: Any) -> Any:
    raise ProRequiredError("pdf_report")
'''

FREE_REDLINE_STUB = '''"""Word Track Changes (.docx) redline stub for the PyPI Free edition."""

from __future__ import annotations

from typing import Any

from ...licensing import ProRequiredError


def render_redline_docx(*args: Any, **kwargs: Any) -> bytes:
    raise ProRequiredError("docx_redline")
'''

FREE_AI_STUB = '''"""Local AI stub for the PyPI Free edition."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..licensing import ProRequiredError

DOMAIN_PROFILES: dict[str, Any] = {}


class AiError(RuntimeError):
    pass


@dataclass
class AiConfig:
    preset: str = "qwen-0.5b-q2"
    domain: str = "general"
    custom_url: str = ""
    custom_model: str = ""


def load_config() -> AiConfig:
    return AiConfig()


def save_config(cfg: AiConfig) -> AiConfig:
    return cfg


def is_available() -> bool:
    return False


def get_status() -> dict[str, Any]:
    return {
        "available": False,
        "presets": [],
        "config": {"preset": "qwen-0.5b-q2", "domain": "general"},
        "download": {"active": False},
    }


def start_download(*args: Any, **kwargs: Any) -> dict[str, Any]:
    raise ProRequiredError("local_ai")


def cancel_download() -> None:
    return None


def stop_server() -> None:
    return None


def analyze_comparison(*args: Any, **kwargs: Any) -> dict[str, Any]:
    raise ProRequiredError("local_ai")


def explain_row_with_ai(*args: Any, **kwargs: Any) -> dict[str, Any]:
    raise ProRequiredError("local_ai")
'''


def stage_free_tree() -> Path:
    if STAGING.exists():
        shutil.rmtree(STAGING)
    STAGING.mkdir(parents=True, exist_ok=True)
    for name in COPY_FILES:
        src = ROOT / name
        if src.is_file():
            shutil.copy2(src, STAGING / name)
    shutil.copytree(
        ROOT / "src",
        STAGING / "src",
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )

    pkg = STAGING / "src" / "diffanydoc"
    (pkg / "licensing.py").write_text(FREE_LICENSING_STUB, encoding="utf-8")
    (pkg / "core" / "report" / "pdf.py").write_text(FREE_PDF_STUB, encoding="utf-8")
    (pkg / "core" / "report" / "docx_redline.py").write_text(FREE_REDLINE_STUB, encoding="utf-8")
    (pkg / "core" / "ai.py").write_text(FREE_AI_STUB, encoding="utf-8")
    return STAGING


def main() -> int:
    staging = stage_free_tree()
    OUTDIR.mkdir(parents=True, exist_ok=True)
    for old in OUTDIR.glob("*"):
        if old.is_file():
            old.unlink()
    cmd = [sys.executable, "-m", "build", "--outdir", str(OUTDIR)]
    print(f"Building Free PyPI package in {staging} ...")
    subprocess.run(cmd, cwd=staging, check=True)
    print(f"Done. Artifacts written to {OUTDIR}:")
    for item in sorted(OUTDIR.iterdir()):
        print(f"  - {item.name} ({item.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
