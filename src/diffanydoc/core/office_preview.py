"""Optional local Office-to-PDF preview renderer (LibreOffice / MS Word).

Converts ``.docx``, ``.doc``, ``.odt``, and ``.rtf`` files to a cached PDF
strictly for visual page preview when the user already has LibreOffice or
Microsoft Word installed locally. Never bundles copyleft software and never
replaces native OOXML/OLE2 semantic parsing.

If no local Office suite is installed (or conversion fails/times out), every
function returns ``None`` quickly and DiffAnyDoc falls back to its built-in
font-metric sheet renderer.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from collections import OrderedDict
from pathlib import Path

OFFICE_PREVIEW_SUFFIXES: frozenset[str] = frozenset({".docx", ".doc", ".odt", ".rtf"})

_CONVERTER_LOCK = threading.Lock()
_CONVERTER_CHECKED = False
_LIBREOFFICE_BIN: Path | None = None
_HAS_MS_WORD = False

_RESULT_LOCK = threading.Lock()
_RESULT_CACHE: OrderedDict[tuple[str, int, int], Path | None] = OrderedDict()
_REJECTED_KEYS: set[tuple[str, int, int]] = set()
_MAX_CACHE_ENTRIES = 64

_CONVERT_TIMEOUT_S = 20.0


def is_office_preview_enabled() -> bool:
    """Return True unless explicitly disabled via ``DIFFANYDOC_OFFICE_PDF_PREVIEW=0``."""
    raw = os.environ.get("DIFFANYDOC_OFFICE_PDF_PREVIEW", "1").strip().lower()
    return raw not in ("0", "false", "no", "off")


def _detect_converters() -> tuple[Path | None, bool]:
    """Detect locally installed LibreOffice or Microsoft Word (cached once)."""
    global _CONVERTER_CHECKED, _LIBREOFFICE_BIN, _HAS_MS_WORD
    if _CONVERTER_CHECKED:
        return _LIBREOFFICE_BIN, _HAS_MS_WORD

    with _CONVERTER_LOCK:
        if _CONVERTER_CHECKED:
            return _LIBREOFFICE_BIN, _HAS_MS_WORD

        lo_bin: Path | None = None
        for cmd in ("soffice", "libreoffice"):
            found = shutil.which(cmd)
            if found:
                lo_bin = Path(found)
                break

        if lo_bin is None:
            candidates: list[Path] = []
            if sys.platform == "win32":
                candidates = [
                    Path(r"C:\Program Files\LibreOffice\program\soffice.exe"),
                    Path(r"C:\Program Files (x86)\LibreOffice\program\soffice.exe"),
                ]
            elif sys.platform == "darwin":
                candidates = [
                    Path("/Applications/LibreOffice.app/Contents/MacOS/soffice"),
                ]
            for cand in candidates:
                if cand.is_file():
                    lo_bin = cand
                    break

        word_ok = False
        if sys.platform == "win32":
            try:
                import winreg

                with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, "Word.Application"):
                    word_ok = True
            except OSError:
                word_ok = False

        _LIBREOFFICE_BIN = lo_bin
        _HAS_MS_WORD = word_ok
        _CONVERTER_CHECKED = True
        return _LIBREOFFICE_BIN, _HAS_MS_WORD


def available_office_converter() -> str | None:
    """Return ``'libreoffice'``, ``'word'``, or ``None`` if neither is installed."""
    if not is_office_preview_enabled():
        return None
    lo_bin, word_ok = _detect_converters()
    if lo_bin is not None:
        return "libreoffice"
    if word_ok:
        return "word"
    return None


def _cache_dir() -> Path:
    d = Path(tempfile.gettempdir()) / "diffanydoc_office_preview"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _creation_flags() -> int:
    if sys.platform == "win32":
        return getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
    return 0


def _convert_via_libreoffice(src: Path, dst_pdf: Path, lo_bin: Path) -> bool:
    """Convert ``src`` to ``dst_pdf`` via headless LibreOffice with an isolated profile."""
    with tempfile.TemporaryDirectory(prefix="diffanydoc_lo_") as tmp:
        tmp_path = Path(tmp)
        profile_dir = tmp_path / "profile"
        out_dir = tmp_path / "out"
        profile_dir.mkdir()
        out_dir.mkdir()

        cmd = [
            str(lo_bin),
            "--headless",
            "--nologo",
            "--nodefault",
            "--nofirststartwizard",
            "--norestore",
            f"-env:UserInstallation={profile_dir.as_uri()}",
            "--convert-to",
            "pdf",
            "--outdir",
            str(out_dir),
            str(src),
        ]
        try:
            proc = subprocess.run(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=_CONVERT_TIMEOUT_S,
                creationflags=_creation_flags(),
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            return False

        if proc.returncode != 0:
            return False

        produced = out_dir / f"{src.stem}.pdf"
        if not produced.is_file() or produced.stat().st_size == 0:
            pdfs = list(out_dir.glob("*.pdf"))
            if not pdfs or pdfs[0].stat().st_size == 0:
                return False
            produced = pdfs[0]

        tmp_dst = dst_pdf.with_suffix(".pdf.tmp")
        try:
            shutil.copyfile(produced, tmp_dst)
            tmp_dst.replace(dst_pdf)
            return dst_pdf.is_file() and dst_pdf.stat().st_size > 0
        except OSError:
            try:
                tmp_dst.unlink(missing_ok=True)
            except OSError:
                pass
            return False


def _prune_cache_dir(cache_dir: Path, max_files: int = 40) -> None:
    """Keep the temporary Office preview PDF cache bounded on disk."""
    try:
        pdfs = sorted(
            cache_dir.glob("*.pdf"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        for stale in pdfs[max_files:]:
            try:
                stale.unlink(missing_ok=True)
            except OSError:
                pass
    except OSError:
        pass


def _convert_via_ms_word(src: Path, dst_pdf: Path) -> bool:
    """Convert ``src`` to ``dst_pdf`` via Windows Microsoft Word COM (PowerShell)."""
    if sys.platform != "win32":
        return False

    tmp_dst = dst_pdf.with_suffix(".pdf.tmp")
    # Pass paths via environment variables (never string-interpolated into PowerShell).
    ps_script = (
        "$ErrorActionPreference = 'Stop';"
        "$word = $null; $doc = $null;"
        "try {"
        "  $word = New-Object -ComObject Word.Application;"
        "  $word.Visible = $false;"
        "  $word.DisplayAlerts = 0;"
        "  $doc = $word.Documents.Open($env:DIFFANYDOC_SRC, $false, $true);"
        "  $doc.ExportAsFixedFormat($env:DIFFANYDOC_DST, 17);"
        "} finally {"
        "  if ($doc -ne $null) { try { $doc.Close($false) } catch {} };"
        "  if ($word -ne $null) { try { $word.Quit() } catch {} };"
        "}"
    )
    env = dict(os.environ)
    env["DIFFANYDOC_SRC"] = str(src.resolve())
    env["DIFFANYDOC_DST"] = str(tmp_dst.resolve())
    try:
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps_script],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=_CONVERT_TIMEOUT_S,
            creationflags=_creation_flags(),
            env=env,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        try:
            tmp_dst.unlink(missing_ok=True)
        except OSError:
            pass
        return False

    if proc.returncode != 0 or not tmp_dst.is_file() or tmp_dst.stat().st_size == 0:
        try:
            tmp_dst.unlink(missing_ok=True)
        except OSError:
            pass
        return False

    try:
        tmp_dst.replace(dst_pdf)
        return dst_pdf.is_file() and dst_pdf.stat().st_size > 0
    except OSError:
        try:
            tmp_dst.unlink(missing_ok=True)
        except OSError:
            pass
        return False


def office_preview_pdf(path: str | Path) -> Path | None:
    """Return a cached PDF path for an Office document if a local converter is available."""
    if not is_office_preview_enabled():
        return None

    target = Path(path)
    if target.suffix.lower() not in OFFICE_PREVIEW_SUFFIXES:
        return None
    try:
        st = target.stat()
    except OSError:
        return None
    if not target.is_file() or st.st_size == 0:
        return None

    lo_bin, word_ok = _detect_converters()
    if lo_bin is None and not word_ok:
        return None

    cache_key = (str(target.resolve()), st.st_mtime_ns, st.st_size)
    with _RESULT_LOCK:
        if cache_key in _REJECTED_KEYS:
            return None
        if cache_key in _RESULT_CACHE:
            _RESULT_CACHE.move_to_end(cache_key)
            cached_path = _RESULT_CACHE[cache_key]
            if cached_path is None or cached_path.is_file():
                return cached_path

    try:
        digest = _sha256_file(target)
        dst_pdf = _cache_dir() / f"{digest}.pdf"
    except OSError:
        return None

    result: Path | None = None
    if dst_pdf.is_file() and dst_pdf.stat().st_size > 0:
        result = dst_pdf
    else:
        ok = False
        if lo_bin is not None:
            ok = _convert_via_libreoffice(target, dst_pdf, lo_bin)
        if not ok and word_ok:
            ok = _convert_via_ms_word(target, dst_pdf)
        if ok:
            result = dst_pdf
            _prune_cache_dir(dst_pdf.parent)

    with _RESULT_LOCK:
        _RESULT_CACHE[cache_key] = result
        _RESULT_CACHE.move_to_end(cache_key)
        while len(_RESULT_CACHE) > _MAX_CACHE_ENTRIES:
            _RESULT_CACHE.popitem(last=False)
    return result


def reject_office_preview(path: str | Path) -> None:
    """Disable Office PDF preview for ``path`` (e.g. if geometry projection failed)."""
    target = Path(path)
    try:
        st = target.stat()
    except OSError:
        return
    cache_key = (str(target.resolve()), st.st_mtime_ns, st.st_size)
    with _RESULT_LOCK:
        if len(_REJECTED_KEYS) > 128:
            _REJECTED_KEYS.clear()
        _REJECTED_KEYS.add(cache_key)


def clear_preview_cache() -> None:
    """Clear the in-memory preview lookup cache (used in tests)."""
    with _RESULT_LOCK:
        _RESULT_CACHE.clear()
        _REJECTED_KEYS.clear()
