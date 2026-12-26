"""Local AI semantic document comparison engine powered by llamafile / GGUF.

Runs 100% offline on the user's machine using Mozilla's ``llamafile``
(Apache-2.0) and small instruction-tuned models such as Qwen (Apache-2.0), or
connects to any user-provided local OpenAI-compatible server (llamafile,
llama.cpp, Ollama, LM Studio) on ``127.0.0.1``.

No document content ever leaves the local machine unless the user explicitly
configures a custom endpoint.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import ProxyHandler, Request, build_opener, urlopen

from .model import DiffResult, Row

#: Built-in Apache-2.0 GGUF model presets optimised for fast CPU inference.
MODEL_PRESETS: dict[str, dict[str, Any]] = {
    "qwen-0.5b-q2": {
        "id": "qwen-0.5b-q2",
        "name": "Qwen2.5-0.5B-Instruct (Q2_K · Nano · ~215 MB)",
        "filename": "qwen2.5-0.5b-instruct-q2_k.gguf",
        "size_mb": 215,
        "license": "Apache-2.0",
        "url": (
            "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/"
            "qwen2.5-0.5b-instruct-q2_k.gguf"
        ),
    },
    "smollm2-135m": {
        "id": "smollm2-135m",
        "name": "SmolLM2-135M-Instruct (Q4_K_M · Tiny · ~105 MB)",
        "filename": "SmolLM2-135M-Instruct-Q4_K_M.gguf",
        "size_mb": 105,
        "license": "Apache-2.0",
        "url": (
            "https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF/resolve/main/"
            "SmolLM2-135M-Instruct-Q4_K_M.gguf"
        ),
    },
    "smollm2-360m": {
        "id": "smollm2-360m",
        "name": "SmolLM2-360M-Instruct (Q4_K_M · Featherweight · ~258 MB)",
        "filename": "SmolLM2-360M-Instruct-Q4_K_M.gguf",
        "size_mb": 258,
        "license": "Apache-2.0",
        "url": (
            "https://huggingface.co/bartowski/SmolLM2-360M-Instruct-GGUF/resolve/main/"
            "SmolLM2-360M-Instruct-Q4_K_M.gguf"
        ),
    },
    "lfm2-350m": {
        "id": "lfm2-350m",
        "name": "LiquidAI LFM2-350M (Q4_K_M · Ultra-Light · ~219 MB)",
        "filename": "LFM2-350M-Q4_K_M.gguf",
        "size_mb": 219,
        "license": "LFM-1.0",
        "url": (
            "https://huggingface.co/LiquidAI/LFM2-350M-GGUF/resolve/main/"
            "LFM2-350M-Q4_K_M.gguf"
        ),
    },
    "qwen-coder-0.5b": {
        "id": "qwen-coder-0.5b",
        "name": "Qwen2.5-Coder-0.5B-Instruct (Q4_K_M · Code & Specs · ~469 MB)",
        "filename": "qwen2.5-coder-0.5b-instruct-q4_k_m.gguf",
        "size_mb": 469,
        "license": "Apache-2.0",
        "url": (
            "https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct-GGUF/resolve/main/"
            "qwen2.5-coder-0.5b-instruct-q4_k_m.gguf"
        ),
    },
    "qwen-0.5b": {
        "id": "qwen-0.5b",
        "name": "Qwen2.5-0.5B-Instruct (Q4_K_M · Ultra-Fast · ~398 MB)",
        "filename": "qwen2.5-0.5b-instruct-q4_k_m.gguf",
        "size_mb": 398,
        "license": "Apache-2.0",
        "url": (
            "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/"
            "qwen2.5-0.5b-instruct-q4_k_m.gguf"
        ),
    },
    "qwen3-0.6b": {
        "id": "qwen3-0.6b",
        "name": "Qwen3-0.6B (Q4_K_M · Next-Gen Fast · ~395 MB)",
        "filename": "Qwen3-0.6B-Q4_K_M.gguf",
        "size_mb": 395,
        "license": "Apache-2.0",
        "url": (
            "https://huggingface.co/unsloth/Qwen3-0.6B-GGUF/resolve/main/"
            "Qwen3-0.6B-Q4_K_M.gguf"
        ),
    },
    "qwen-1.5b": {
        "id": "qwen-1.5b",
        "name": "Qwen2.5-1.5B-Instruct (Q4_K_M · Balanced · ~986 MB)",
        "filename": "qwen2.5-1.5b-instruct-q4_k_m.gguf",
        "size_mb": 986,
        "license": "Apache-2.0",
        "url": (
            "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/"
            "qwen2.5-1.5b-instruct-q4_k_m.gguf"
        ),
    },
    "smollm2-1.7b": {
        "id": "smollm2-1.7b",
        "name": "SmolLM2-1.7B-Instruct (Q4_K_M · Reasoning · ~1.0 GB)",
        "filename": "SmolLM2-1.7B-Instruct-Q4_K_M.gguf",
        "size_mb": 1007,
        "license": "Apache-2.0",
        "url": (
            "https://huggingface.co/bartowski/SmolLM2-1.7B-Instruct-GGUF/resolve/main/"
            "SmolLM2-1.7B-Instruct-Q4_K_M.gguf"
        ),
    },
    "qwen3-1.7b": {
        "id": "qwen3-1.7b",
        "name": "Qwen3-1.7B (Q4_K_M · Next-Gen Balanced · ~1.05 GB)",
        "filename": "Qwen3-1.7B-Q4_K_M.gguf",
        "size_mb": 1056,
        "license": "Apache-2.0",
        "url": (
            "https://huggingface.co/unsloth/Qwen3-1.7B-GGUF/resolve/main/"
            "Qwen3-1.7B-Q4_K_M.gguf"
        ),
    },
    "qwen3-4b": {
        "id": "qwen3-4b",
        "name": "Qwen3-4B (Q4_K_M · High Accuracy · ~2.4 GB)",
        "filename": "Qwen3-4B-Q4_K_M.gguf",
        "size_mb": 2382,
        "license": "Apache-2.0",
        "url": (
            "https://huggingface.co/unsloth/Qwen3-4B-GGUF/resolve/main/"
            "Qwen3-4B-Q4_K_M.gguf"
        ),
    },
}

#: Mozilla AI llamafile release binary (Apache-2.0, CPU-optimized thin APE binary, ~45 MB).
LLAMAFILE_VERSION = "0.10.7"
LLAMAFILE_URL = (
    f"https://github.com/mozilla-ai/llamafile/releases/download/"
    f"{LLAMAFILE_VERSION}/llamafile-{LLAMAFILE_VERSION}-thin"
)


#: Domain profiles that tailor both the recommended compact model and system prompt.
DOMAIN_PROFILES: dict[str, dict[str, str]] = {
    "general": {
        "id": "general",
        "recommended_preset": "qwen-0.5b-q2",
        "prompt_en": "",
        "prompt_tr": "",
    },
    "code": {
        "id": "code",
        "recommended_preset": "qwen-coder-0.5b",
        "prompt_en": "Focus on source code logic, API/function signatures, configuration keys/values, and behavioral impact.",
        "prompt_tr": "Kaynak kod mantığı, fonksiyon/API imzaları, yapılandırma anahtarları/değerleri ve davranışsal etkilere odaklan.",
    },
    "datasheet": {
        "id": "datasheet",
        "recommended_preset": "qwen3-0.6b",
        "prompt_en": "Focus on technical specifications, electrical/mechanical tolerances, pinouts, registers, timings, part numbers, and revision history.",
        "prompt_tr": "Teknik özellikler, elektriksel/mekanik toleranslar, pin düzeni, register adresleri, zamanlama değerleri, parça numaraları ve revizyon geçmişine odaklan.",
    },
    "legal": {
        "id": "legal",
        "recommended_preset": "qwen3-0.6b",
        "prompt_en": "Focus on legal obligations, liability, payment terms, amounts, deadlines, dates, SLA/termination clauses, and compliance impact.",
        "prompt_tr": "Hukuki yükümlülükler, sorumluluk sınırları, ödeme şartları, tutarlar, son tarihler ve fesih/SLA maddelerine odaklan.",
    },
    "marketing": {
        "id": "marketing",
        "recommended_preset": "lfm2-350m",
        "prompt_en": "Focus on messaging, tone of voice, product claims, pricing/offers, headlines, and calls to action.",
        "prompt_tr": "Mesajlaşma, dil tonu, ürün iddiaları, fiyat/kampanya ifadeleri, başlıklar ve harekete geçirici ifadelere odaklan.",
    },
}


class AiError(RuntimeError):
    """Local AI engine could not complete the request."""


@dataclass(slots=True)
class AiConfig:
    """User-configurable settings for the local AI engine."""

    #: Preset key in ``MODEL_PRESETS`` or ``"custom"``.
    preset: str = "qwen-0.5b-q2"
    #: Document domain profile in ``DOMAIN_PROFILES``.
    domain: str = "general"
    #: Optional OpenAI-compatible base URL (e.g. ``http://127.0.0.1:8080/v1``).
    custom_endpoint: str = ""
    #: Optional custom ``.gguf`` / ``.llamafile`` file path or remote model tag.
    custom_model: str = ""
    #: Max tokens generated by the semantic summary.
    max_tokens: int = 900
    #: Request timeout in seconds.
    timeout: float = 90.0


@dataclass(slots=True)
class AiFinding:
    """One numbered semantic finding produced by the AI comparison."""

    id: int
    category: str  # "content" | "rewording" | "layout"
    title: str
    explanation: str
    page: int = 1
    row: int = -1
    left_text: str = ""
    right_text: str = ""

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class AiAnalysisResult:
    """Structured result of an AI semantic document comparison."""

    summary: str
    verdict: str  # "identical_meaning" | "layout_only" | "minor_changes" | "major_changes"
    items: list[AiFinding] = field(default_factory=list)
    model: str = ""
    elapsed_ms: int = 0

    def as_dict(self) -> dict[str, Any]:
        return {
            "summary": self.summary,
            "verdict": self.verdict,
            "items": [item.as_dict() for item in self.items],
            "model": self.model,
            "elapsed_ms": self.elapsed_ms,
        }


# --------------------------------------------------------------------------- #
# Storage & Configuration
# --------------------------------------------------------------------------- #


def default_ai_dir() -> Path:
    """Directory where llamafile and downloaded GGUF models are stored."""
    override = os.environ.get("DIFFANYDOC_AI_DIR")
    if override:
        return Path(override).expanduser()
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local"))
        return base / "DiffAnyDoc" / "ai"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "DiffAnyDoc" / "ai"
    base = Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local" / "share"))
    return base / "diffanydoc" / "ai"


def _config_path(ai_dir: Path | None = None) -> Path:
    return (ai_dir or default_ai_dir()) / "config.json"


def load_config(ai_dir: Path | None = None) -> AiConfig:
    path = _config_path(ai_dir)
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            domain = str(raw.get("domain") or "general").strip().lower()
            if domain not in DOMAIN_PROFILES:
                domain = "general"
            return AiConfig(
                preset=str(raw.get("preset") or "qwen-0.5b-q2"),
                domain=domain,
                custom_endpoint=str(raw.get("custom_endpoint") or "").strip(),
                custom_model=str(raw.get("custom_model") or "").strip(),
                max_tokens=int(raw.get("max_tokens") or 900),
                timeout=float(raw.get("timeout") or 90.0),
            )
    except (OSError, ValueError, TypeError):
        pass
    return AiConfig()


def save_config(config: AiConfig, ai_dir: Path | None = None) -> AiConfig:
    path = _config_path(ai_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(config), ensure_ascii=False, indent=2), encoding="utf-8")
    return config


def llamafile_binary_path(ai_dir: Path | None = None) -> Path:
    root = ai_dir or default_ai_dir()
    # Versioned filename avoids Windows WinError 5 locks when upgrading from an older binary.
    name = f"llamafile-{LLAMAFILE_VERSION}.exe" if sys.platform == "win32" else f"llamafile-{LLAMAFILE_VERSION}"
    versioned = root / "bin" / name
    if versioned.is_file():
        return versioned
    legacy = root / "bin" / ("llamafile.exe" if sys.platform == "win32" else "llamafile")
    if legacy.is_file() and _is_llamafile_version_marker(root):
        return legacy
    return versioned


def _llamafile_version_path(ai_dir: Path | None = None) -> Path:
    return (ai_dir or default_ai_dir()) / "bin" / "llamafile.version"


def _is_llamafile_version_marker(ai_dir: Path | None = None) -> bool:
    ver_file = _llamafile_version_path(ai_dir)
    try:
        return ver_file.read_text(encoding="utf-8").strip() == LLAMAFILE_VERSION
    except OSError:
        return False


def _is_llamafile_current(ai_dir: Path | None = None) -> bool:
    bin_dest = llamafile_binary_path(ai_dir)
    return bin_dest.is_file() and bin_dest.stat().st_size > 1024 * 100 and _is_llamafile_version_marker(ai_dir)


def model_file_path(preset: str, ai_dir: Path | None = None) -> Path | None:
    root = ai_dir or default_ai_dir()
    info = MODEL_PRESETS.get(preset)
    if not info:
        return None
    return root / "models" / str(info["filename"])


def is_model_installed(config: AiConfig | None = None, ai_dir: Path | None = None) -> bool:
    cfg = config or load_config(ai_dir)
    if cfg.preset == "custom":
        if cfg.custom_endpoint:
            return True
        if cfg.custom_model:
            p = Path(cfg.custom_model).expanduser()
            if p.is_file():
                if p.suffix.lower() == ".llamafile":
                    return True
                return llamafile_binary_path(ai_dir).is_file() or bool(shutil.which("llamafile"))
        return False

    mpath = model_file_path(cfg.preset, ai_dir)
    if mpath is None or not mpath.is_file() or mpath.stat().st_size < 1024 * 1024:
        return False
    bin_path = llamafile_binary_path(ai_dir)
    return (bin_path.is_file() and bin_path.stat().st_size > 1024 * 100) or bool(
        shutil.which("llamafile")
    )


# --------------------------------------------------------------------------- #
# Background Downloader for llamafile + GGUF model
# --------------------------------------------------------------------------- #

_DOWNLOAD_LOCK = threading.Lock()
_DOWNLOAD_STATE: dict[str, Any] = {
    "status": "idle",  # "idle" | "downloading" | "completed" | "cancelled" | "error"
    "preset": "qwen-0.5b-q2",
    "stage": "",
    "downloaded_bytes": 0,
    "total_bytes": 0,
    "percent": 0.0,
    "error": None,
}
_CANCEL_EVENT = threading.Event()


def download_status() -> dict[str, Any]:
    with _DOWNLOAD_LOCK:
        return dict(_DOWNLOAD_STATE)


def cancel_download() -> dict[str, Any]:
    _CANCEL_EVENT.set()
    with _DOWNLOAD_LOCK:
        if _DOWNLOAD_STATE["status"] == "downloading":
            _DOWNLOAD_STATE["status"] = "cancelled"
        return dict(_DOWNLOAD_STATE)


def _download_file(url: str, dest: Path, stage_name: str, base_done: int, grand_total: int) -> int:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_file = dest.with_suffix(dest.suffix + ".part")
    req = Request(url, headers={"User-Agent": "DiffAnyDoc-LocalAI/1.0"})
    done = base_done
    with urlopen(req, timeout=30.0) as resp:
        content_len = int(resp.headers.get("Content-Length") or 0)
        total = grand_total if grand_total > 0 else content_len
        with tmp_file.open("wb") as out:
            while True:
                if _CANCEL_EVENT.is_set():
                    raise AiError("Download cancelled")
                chunk = resp.read(256 * 1024)
                if not chunk:
                    break
                out.write(chunk)
                done += len(chunk)
                with _DOWNLOAD_LOCK:
                    _DOWNLOAD_STATE["stage"] = stage_name
                    _DOWNLOAD_STATE["downloaded_bytes"] = done
                    if total > 0:
                        _DOWNLOAD_STATE["total_bytes"] = total
                        _DOWNLOAD_STATE["percent"] = round(min(99.9, (done * 100.0) / total), 1)
    for attempt in range(5):
        try:
            os.replace(tmp_file, dest)
            break
        except PermissionError:
            if attempt == 4:
                raise
            time.sleep(0.35 * (attempt + 1))
    return done


def start_download(preset: str = "qwen-0.5b-q2", ai_dir: Path | None = None) -> dict[str, Any]:
    """Start downloading llamafile and the requested GGUF preset in a background thread."""
    if preset not in MODEL_PRESETS:
        raise AiError(f"Unknown model preset: {preset}")

    with _DOWNLOAD_LOCK:
        if _DOWNLOAD_STATE["status"] == "downloading":
            return dict(_DOWNLOAD_STATE)
        _CANCEL_EVENT.clear()
        info = MODEL_PRESETS[preset]
        est_total = int(info["size_mb"]) * 1024 * 1024 + (45 * 1024 * 1024)
        _DOWNLOAD_STATE.update(
            {
                "status": "downloading",
                "preset": preset,
                "stage": "llamafile",
                "downloaded_bytes": 0,
                "total_bytes": est_total,
                "percent": 0.0,
                "error": None,
            }
        )

    def _worker() -> None:
        try:
            done_bytes = 0
            with _DOWNLOAD_LOCK:
                est = int(_DOWNLOAD_STATE["total_bytes"])
            bin_dest = llamafile_binary_path(ai_dir)
            if not _is_llamafile_current(ai_dir) and not shutil.which("llamafile"):
                stop_server()
                done_bytes = _download_file(LLAMAFILE_URL, bin_dest, "llamafile", done_bytes, est)
                if sys.platform != "win32":
                    current_mode = bin_dest.stat().st_mode
                    bin_dest.chmod(current_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
                _llamafile_version_path(ai_dir).write_text(LLAMAFILE_VERSION, encoding="utf-8")

            m_dest = model_file_path(preset, ai_dir)
            assert m_dest is not None
            info = MODEL_PRESETS[preset]
            if not (m_dest.is_file() and m_dest.stat().st_size > 1024 * 1024):
                done_bytes = _download_file(
                    str(info["url"]),
                    m_dest,
                    str(info["filename"]),
                    done_bytes,
                    est,
                )

            cfg = load_config(ai_dir)
            cfg.preset = preset
            save_config(cfg, ai_dir)

            with _DOWNLOAD_LOCK:
                _DOWNLOAD_STATE.update(
                    {
                        "status": "completed",
                        "stage": "ready",
                        "downloaded_bytes": done_bytes,
                        "percent": 100.0,
                        "error": None,
                    }
                )
        except Exception as exc:
            with _DOWNLOAD_LOCK:
                if _CANCEL_EVENT.is_set():
                    _DOWNLOAD_STATE["status"] = "cancelled"
                    _DOWNLOAD_STATE["error"] = None
                else:
                    _DOWNLOAD_STATE["status"] = "error"
                    _DOWNLOAD_STATE["error"] = str(exc)

    threading.Thread(target=_worker, daemon=True, name="diffanydoc-ai-dl").start()
    return download_status()


# --------------------------------------------------------------------------- #
# Managed llamafile Sidecar Process
# --------------------------------------------------------------------------- #

_SERVER_LOCK = threading.Lock()
_SERVER_PROC: subprocess.Popen[bytes] | None = None
_SERVER_PORT: int | None = None
_SERVER_MODEL_KEY: str | None = None


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _subprocess_flags() -> int:
    if sys.platform == "win32":
        return int(getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return 0


def _local_opener():
    return build_opener(ProxyHandler({}))


def _ping_endpoint(base_url: str, timeout: float = 1.5) -> bool:
    opener = _local_opener()
    trimmed = base_url.rstrip("/")
    root = trimmed[:-3] if trimmed.endswith("/v1") else trimmed
    urls = [f"{trimmed}/models", f"{root}/health", f"{trimmed}/health"]
    for url in urls:
        try:
            with opener.open(url, timeout=timeout) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            continue
    return False


def stop_server() -> None:
    """Stop the managed background llamafile server if running."""
    global _SERVER_PROC, _SERVER_PORT, _SERVER_MODEL_KEY
    with _SERVER_LOCK:
        if _SERVER_PROC is not None:
            try:
                _SERVER_PROC.terminate()
                _SERVER_PROC.wait(timeout=3.0)
            except Exception:
                try:
                    _SERVER_PROC.kill()
                except Exception:
                    pass
            _SERVER_PROC = None
            _SERVER_PORT = None
            _SERVER_MODEL_KEY = None


def ensure_server_running(
    config: AiConfig | None = None, ai_dir: Path | None = None
) -> tuple[str, str]:
    """Return ``(api_base_url, model_label)`` for the active AI engine, starting llamafile if needed."""
    global _SERVER_PROC, _SERVER_PORT, _SERVER_MODEL_KEY
    cfg = config or load_config(ai_dir)

    if cfg.preset == "custom" and cfg.custom_endpoint:
        endpoint = cfg.custom_endpoint.rstrip("/")
        if not endpoint.endswith("/v1"):
            endpoint = endpoint + "/v1"
        return endpoint, (cfg.custom_model or "local-model")

    # Determine binary and model path
    bin_path = llamafile_binary_path(ai_dir)
    if not bin_path.is_file():
        which_bin = shutil.which("llamafile")
        if which_bin:
            bin_path = Path(which_bin)

    if cfg.preset == "custom" and cfg.custom_model:
        custom_path = Path(cfg.custom_model).expanduser()
        if not custom_path.is_file():
            raise AiError(f"Model file not found: {custom_path}")
        if custom_path.suffix.lower() == ".llamafile":
            cmd_prefix = [str(custom_path)]
            model_key = str(custom_path)
            model_label = custom_path.name
        else:
            if not bin_path.is_file():
                raise AiError("llamafile binary is not installed yet.")
            cmd_prefix = [str(bin_path), "-m", str(custom_path)]
            model_key = f"{bin_path}:{custom_path}"
            model_label = custom_path.name
    else:
        mpath = model_file_path(cfg.preset, ai_dir)
        if mpath is None or not mpath.is_file():
            raise AiError(f"Model '{cfg.preset}' is not downloaded yet.")
        if not bin_path.is_file():
            raise AiError("llamafile binary is not installed yet.")
        cmd_prefix = [str(bin_path), "-m", str(mpath)]
        model_key = f"{bin_path}:{mpath}"
        model_label = str(MODEL_PRESETS[cfg.preset]["name"])

    with _SERVER_LOCK:
        if (
            _SERVER_PROC is not None
            and _SERVER_PROC.poll() is None
            and _SERVER_PORT is not None
            and _SERVER_MODEL_KEY == model_key
        ):
            base_url = f"http://127.0.0.1:{_SERVER_PORT}/v1"
            if _ping_endpoint(base_url, timeout=1.0):
                return base_url, model_label

    stop_server()

    with _SERVER_LOCK:
        port = _free_port()
        cpu_threads = max(1, min((os.cpu_count() or 4) - 1, 6))
        cmd = [
            *cmd_prefix,
            "--server",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "-c",
            "2048",
            "-t",
            str(cpu_threads),
        ]
        # On Unix, llamafile is an APE polyglot that can be invoked via sh if binfmt_misc blocks direct exec
        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                creationflags=_subprocess_flags(),
            )
        except OSError:
            if sys.platform != "win32":
                proc = subprocess.Popen(
                    ["/bin/sh", *cmd],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                )
            else:
                raise

        _SERVER_PROC = proc
        _SERVER_PORT = port
        _SERVER_MODEL_KEY = model_key
        base_url = f"http://127.0.0.1:{port}/v1"

    # Drain stderr continuously in a daemon thread so llamafile's GGUF startup logs
    # never fill Windows's 4 KB pipe buffer and deadlock the server before it binds.
    stderr_lines: list[str] = []

    def _drain_stderr(stream: Any) -> None:
        if stream is None:
            return
        try:
            for raw_line in iter(stream.readline, b""):
                text = raw_line.decode("utf-8", "replace").rstrip()
                if text:
                    stderr_lines.append(text)
                    if len(stderr_lines) > 40:
                        del stderr_lines[:-40]
        except Exception:
            pass
        finally:
            try:
                stream.close()
            except Exception:
                pass

    threading.Thread(
        target=_drain_stderr, args=(proc.stderr,), daemon=True, name="diffanydoc-ai-stderr"
    ).start()

    deadline = time.monotonic() + 30.0
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            time.sleep(0.05)
            err = " | ".join(stderr_lines[-6:])[-400:].strip()
            raise AiError(f"llamafile exited unexpectedly: {err or proc.returncode}")
        if _ping_endpoint(base_url, timeout=1.0):
            return base_url, model_label
        time.sleep(0.15)

    tail = " | ".join(stderr_lines[-4:])[-300:].strip()
    stop_server()
    detail = f" ({tail})" if tail else ""
    raise AiError(f"Timed out waiting for local llamafile server to become ready.{detail}")


def get_status(ai_dir: Path | None = None) -> dict[str, Any]:
    """Return full status dictionary for the UI and Settings dialog."""
    root = ai_dir or default_ai_dir()
    cfg = load_config(root)
    installed = is_model_installed(cfg, root)
    bin_path = llamafile_binary_path(root)
    llamafile_installed = (bin_path.is_file() and bin_path.stat().st_size > 1024 * 100) or bool(
        shutil.which("llamafile")
    )
    running = False
    with _SERVER_LOCK:
        if _SERVER_PROC is not None and _SERVER_PROC.poll() is None and _SERVER_PORT is not None:
            running = True
    presets = []
    for key, info in MODEL_PRESETS.items():
        mpath = model_file_path(key, root)
        presets.append(
            {
                **info,
                "installed": bool(mpath and mpath.is_file() and mpath.stat().st_size > 1024 * 1024),
            }
        )
    dl = download_status()
    dl["active"] = dl.get("status") == "downloading"
    if cfg.preset in MODEL_PRESETS:
        active_label = str(MODEL_PRESETS[cfg.preset]["name"])
    else:
        active_label = cfg.custom_model or cfg.custom_endpoint or "Custom Local Model"
    return {
        "config": asdict(cfg),
        "installed": installed,
        "available": installed,
        "llamafile_installed": llamafile_installed,
        "active_model_label": active_label,
        "ai_dir": str(root),
        "running": running,
        "presets": presets,
        "download": dl,
    }


# --------------------------------------------------------------------------- #
# Prompt Construction & Semantic Diff Analysis
# --------------------------------------------------------------------------- #


def _humanize_shift(shift_meta: dict[str, Any] | None, *, is_tr: bool) -> str:
    """Convert raw dx/dy coordinate shift metadata into a friendly human description."""
    if not shift_meta:
        return ""
    lp = shift_meta.get("left_page")
    rp = shift_meta.get("right_page")
    if lp is not None and rp is not None and lp != rp:
        return (
            f"Sayfa {int(lp) + 1} → Sayfa {int(rp) + 1}'e taşındı"
            if is_tr
            else f"Moved from Page {int(lp) + 1} to Page {int(rp) + 1}"
        )
    dx = float(shift_meta.get("dx") or 0.0)
    dy = float(shift_meta.get("dy") or 0.0)
    dirs_tr: list[str] = []
    dirs_en: list[str] = []
    if abs(dy) >= 12.0:
        dirs_tr.append("aşağı" if dy > 0 else "yukarı")
        dirs_en.append("down" if dy > 0 else "up")
    if abs(dx) >= 12.0:
        dirs_tr.append("sağa" if dx > 0 else "sola")
        dirs_en.append("to the right" if dx > 0 else "to the left")
    if dirs_tr:
        return (
            f"Sayfa içinde {' ve '.join(dirs_tr)} taşındı"
            if is_tr
            else f"Moved {' and '.join(dirs_en)} on the page"
        )
    return (
        "Sayfa düzenindeki konumu değişti"
        if is_tr
        else "Repositioned on the page"
    )


def _strip_technical_jargon(text: str) -> str:
    """Remove raw coordinate tokens like Δx/Δy/+80pt from LLM or fallback output."""
    cleaned = re.sub(r"[←→↑↓↕]?\s*Δ[xy]\s*[+-]?\d+(?:\.\d+)?\s*pt", "", text)
    cleaned = re.sub(r"\(\s*[·,\s]*\)", "", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip(" ·-")
    return cleaned


def build_comparison_digest(result: DiffResult, max_items: int = 12) -> list[dict[str, Any]]:
    """Extract a compact, numbered list of changed or shifted blocks from ``result``."""
    digest: list[dict[str, Any]] = []
    seq = 1
    for row_idx, row in enumerate(result.rows):
        a = row.left
        b = row.right
        shift_meta = (
            (b.style.get("position_shift") if b and b.style else None)
            or (a.style.get("position_shift") if a and a.style else None)
        )
        has_inline_diff = bool(
            (row.left_inline and any(s.kind != "equal" for s in row.left_inline))
            or (row.right_inline and any(s.kind != "equal" for s in row.right_inline))
        )
        left_txt = (a.text.strip()[:160] if a and a.text else "")
        right_txt = (b.text.strip()[:160] if b and b.text else "")
        if not left_txt and not right_txt:
            continue
        is_case_only = bool(left_txt and right_txt and left_txt.casefold() == right_txt.casefold())
        is_shift_only = bool(shift_meta and (not has_inline_diff or is_case_only) and a and b)

        if row.kind == "equal" and not shift_meta and not row.format_changes:
            continue

        page_num = (b.page + 1) if b is not None else ((a.page + 1) if a is not None else 1)

        kind_tag = (
            "position_shift_only"
            if is_shift_only
            else ("added" if row.kind == "insert" else ("removed" if row.kind == "delete" else "modified"))
        )
        item_id = int(shift_meta["id"]) if (shift_meta and shift_meta.get("id")) else seq
        seq = max(seq + 1, item_id + 1)

        entry: dict[str, Any] = {
            "id": item_id,
            "row": row_idx,
            "page": page_num,
            "type": kind_tag,
            "left": left_txt,
            "right": right_txt,
        }
        if shift_meta:
            entry["moved_on_page"] = True
            entry["shift_tr"] = _humanize_shift(shift_meta, is_tr=True)
            entry["shift_en"] = _humanize_shift(shift_meta, is_tr=False)
        digest.append(entry)
        if len(digest) >= max_items:
            break
    return digest


def _chat_completion(
    base_url: str,
    model_name: str,
    messages: list[dict[str, str]],
    *,
    max_tokens: int = 900,
    timeout: float = 90.0,
) -> str:
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model_name,
        "messages": messages,
        "temperature": 0.15,
        "repeat_penalty": 1.18,
        "frequency_penalty": 0.35,
        "max_tokens": max_tokens,
        "stream": False,
    }
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    parsed = urlparse(url)
    use_no_proxy = parsed.hostname in ("127.0.0.1", "localhost", "::1")
    opener = _local_opener() if use_no_proxy else build_opener()
    try:
        with opener.open(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode("utf-8", "replace"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:300]
        raise AiError(f"AI server HTTP {exc.code}: {detail}") from exc
    except (URLError, OSError, TimeoutError) as exc:
        raise AiError(f"Could not connect to local AI server ({url}): {exc}") from exc

    try:
        choices = body.get("choices") or []
        content = choices[0]["message"]["content"]
        return str(content or "").strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise AiError(f"Unexpected AI response format: {body}") from exc


def _extract_json_object(raw: str) -> dict[str, Any] | None:
    cleaned = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.DOTALL)
    if fence:
        cleaned = fence.group(1)
    else:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            cleaned = cleaned[start : end + 1]
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except ValueError:
        return None
    return None


def analyze_comparison(
    result: DiffResult,
    language: str = "tr",
    *,
    config: AiConfig | None = None,
    ai_dir: Path | None = None,
) -> AiAnalysisResult:
    """Run local AI semantic analysis on a ``DiffResult``."""
    started = time.monotonic()
    cfg = config or load_config(ai_dir)
    digest = build_comparison_digest(result)

    is_tr = str(language).lower().startswith("tr")
    if not digest:
        summary = (
            "İki belge arasında hiçbir metin veya konum farkı tespit edilmedi; belgeler anlamsal ve görsel olarak birebir aynıdır."
            if is_tr
            else "No text or layout differences were found between the two documents; they are semantically and visually identical."
        )
        return AiAnalysisResult(
            summary=summary,
            verdict="identical_meaning",
            items=[],
            model=cfg.preset,
            elapsed_ms=int((time.monotonic() - started) * 1000),
        )

    base_url, model_label = ensure_server_running(cfg, ai_dir)

    lang_instruction = (
        "Yanıtını tamamen TÜRKÇE, sade ve kullanıcı dostu bir dille ver. Asla Δx, Δy, pt, koordinat veya teknik terim kullanma."
        if is_tr
        else "Respond entirely in plain, user-friendly ENGLISH. Never mention technical coordinates like Δx, Δy, pt, or JSON keys."
    )
    domain_profile = DOMAIN_PROFILES.get(cfg.domain) or DOMAIN_PROFILES["general"]
    domain_hint = domain_profile["prompt_tr" if is_tr else "prompt_en"]
    domain_clause = f"{domain_hint} " if domain_hint else ""
    system_prompt = (
        "You are a clear, user-friendly document comparison assistant. "
        "Explain what actually changed between Document A (Left) and Document B (Right) in plain everyday language so a non-technical reader understands immediately. "
        "Clearly separate items whose text stayed the same and only moved on the page from real wording, title, date, or content edits. "
        f"{domain_clause}{lang_instruction} "
        "Return ONLY valid JSON matching this schema:\n"
        "{\n"
        '  "summary": "2-3 sentence clear summary of the main differences",\n'
        '  "verdict": "layout_only | minor_changes | major_changes | identical_meaning",\n'
        '  "items": [\n'
        "    {\n"
        '      "id": 1,\n'
        '      "category": "content | rewording | layout",\n'
        '      "title": "Short user-friendly title",\n'
        '      "explanation": "1-2 plain sentences explaining what changed"\n'
        "    }\n"
        "  ]\n"
        "}"
    )

    # Format differences as concise human-readable lines rather than raw JSON keys
    # ("left"/"right"/"type") so compact 0.1B-0.6B models focus on actual content
    # instead of echoing schema field names.
    diff_lines_for_llm: list[str] = []
    for d in digest:
        dtype = d.get("type")
        pnum = d.get("page", 1)
        lt = str(d.get("left") or "").strip()[:160]
        rt = str(d.get("right") or "").strip()[:160]
        if dtype == "position_shift_only":
            mv = d.get("shift_tr" if is_tr else "shift_en") or "moved"
            diff_lines_for_llm.append(f"#{d['id']} (p.{pnum}) MOVED ({mv}): \"{rt or lt}\"")
        elif dtype == "added":
            diff_lines_for_llm.append(f"#{d['id']} (p.{pnum}) ADDED in B: \"{rt}\"")
        elif dtype == "removed":
            diff_lines_for_llm.append(f"#{d['id']} (p.{pnum}) REMOVED from A: \"{lt}\"")
        else:
            diff_lines_for_llm.append(f"#{d['id']} (p.{pnum}) CHANGED: \"{lt}\" -> \"{rt}\"")

    user_text = (
        f"Document A: {Path(result.left_path).name}\n"
        f"Document B: {Path(result.right_path).name}\n"
        f"Text similarity: {round(result.stats.similarity * 100, 1)}%\n\n"
        "Differences:\n" + "\n".join(diff_lines_for_llm)
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_text},
    ]

    raw_reply = _chat_completion(
        base_url,
        cfg.custom_model or model_label,
        messages,
        max_tokens=min(cfg.max_tokens, 700),
        timeout=cfg.timeout,
    )

    def _clean_plain_summary(text: str, max_chars: int = 700) -> str:
        cleaned = re.sub(r"<think>.*?</think>", "", str(text or ""), flags=re.DOTALL).strip()
        cleaned = _strip_technical_jargon(cleaned)
        # Strip raw Markdown bold/heading markers so plain text never shows "**Tex"
        cleaned = re.sub(r"\*\*(.*?)\*\*", r"\1", cleaned)
        cleaned = re.sub(r"(?m)^\s*#{1,4}\s*", "", cleaned)
        cleaned = cleaned.replace("**", "").strip()
        if len(cleaned) > max_chars:
            cleaned = cleaned[:max_chars]
        # Never end mid-word or mid-sentence: trim to the last complete sentence boundary.
        if cleaned and cleaned[-1] not in ".!?":
            last_end = max(cleaned.rfind("."), cleaned.rfind("!"), cleaned.rfind("?"))
            if last_end >= 24:
                cleaned = cleaned[: last_end + 1].strip()
        return cleaned

    by_id = {int(d["id"]): d for d in digest}
    parsed = _extract_json_object(raw_reply)
    findings: list[AiFinding] = []
    seen_fids: set[int] = set()

    if parsed:
        summary = _clean_plain_summary(str(parsed.get("summary") or ""))
        verdict = str(parsed.get("verdict") or "minor_changes").strip()
        if verdict not in ("identical_meaning", "layout_only", "minor_changes", "major_changes"):
            verdict = "minor_changes"
        raw_items = parsed.get("items")
        if isinstance(raw_items, list):
            for idx, item in enumerate(raw_items, start=1):
                if not isinstance(item, dict):
                    continue
                fid = int(item.get("id") or idx)
                seen_fids.add(fid)
                src = by_id.get(fid) or (digest[idx - 1] if idx - 1 < len(digest) else {})
                cat = str(item.get("category") or "").strip().lower()
                if cat not in ("content", "rewording", "layout"):
                    cat = "layout" if src.get("type") == "position_shift_only" else "content"
                clean_title = _strip_technical_jargon(str(item.get("title") or f"#{fid}"))
                clean_expl = _strip_technical_jargon(str(item.get("explanation") or ""))
                findings.append(
                    AiFinding(
                        id=fid,
                        category=cat,
                        title=clean_title or f"#{fid}",
                        explanation=clean_expl,
                        page=int(src.get("page") or 1),
                        row=int(src.get("row") if src.get("row") is not None else -1),
                        left_text=str(src.get("left") or ""),
                        right_text=str(src.get("right") or ""),
                    )
                )
    else:
        summary = _clean_plain_summary(raw_reply)
        all_shifts = all(d.get("type") == "position_shift_only" for d in digest)
        verdict = "layout_only" if all_shifts else "minor_changes"

    for d in digest:
        fid = int(d["id"])
        if fid in seen_fids:
            continue
        dtype = d.get("type")
        l_txt = str(d.get("left") or "").strip()
        r_txt = str(d.get("right") or "").strip()
        move_desc = str(d.get("shift_tr" if is_tr else "shift_en") or "")
        preview = (r_txt or l_txt)[:42]
        if len(r_txt or l_txt) > 42:
            preview += "…"

        if dtype == "position_shift_only":
            title = (
                f"Konumu Değişen Bölüm: {preview}"
                if is_tr
                else f"Moved Section: {preview}"
            )
            if l_txt and r_txt and l_txt != r_txt and l_txt.casefold() == r_txt.casefold():
                expl = (
                    f"Metin içeriği korundu (yalnızca büyük/küçük harf biçimi değişti). {move_desc}."
                    if is_tr
                    else f"Text content is preserved (only letter case changed). {move_desc}."
                )
            else:
                expl = (
                    f"Metin her iki belgede de birebir aynı; yalnızca sayfa düzenindeki yeri değişti ({move_desc.lower()})."
                    if is_tr
                    else f"The text is identical in both documents; only its placement on the page changed ({move_desc.lower()})."
                )
            cat = "layout"
        elif dtype == "added":
            title = (
                f"Yeni Eklenen: {preview}"
                if is_tr
                else f"Newly Added: {preview}"
            )
            expl = (
                "Sol belgede (A) bulunmayan bu bilgi sağ belgeye (B) yeni eklenmiş."
                if is_tr
                else "This content was added in Document B and does not appear in Document A."
            )
            cat = "content"
        elif dtype == "removed":
            title = (
                f"Çıkarılan Bölüm: {preview}"
                if is_tr
                else f"Removed Section: {preview}"
            )
            expl = (
                "Sol belgede (A) yer alan bu metin sağ belgede (B) kaldırılmış."
                if is_tr
                else "This text was present in Document A but removed from Document B."
            )
            cat = "content"
        else:
            if l_txt.casefold() == r_txt.casefold():
                title = (
                    f"Yazım Biçimi Güncellendi: {preview}"
                    if is_tr
                    else f"Formatting / Case Updated: {preview}"
                )
                expl = (
                    "Metin içeriği aynı kalmış, yalnızca büyük/küçük harf yazılışı değiştirilmiş."
                    if is_tr
                    else "The wording is the same; only the capitalization changed."
                )
                cat = "rewording"
            else:
                title = (
                    f"Güncellenen Metin: {preview}"
                    if is_tr
                    else f"Updated Text: {preview}"
                )
                expl = (
                    "Bu satırdaki ifade veya bilgiler güncellenmiş."
                    + (f" Ayrıca sayfadaki konumu değişmiş ({move_desc.lower()})." if move_desc else "")
                    if is_tr
                    else "The wording or details in this section were updated."
                    + (f" Its position on the page also shifted ({move_desc.lower()})." if move_desc else "")
                )
                cat = "content"
        findings.append(
            AiFinding(
                id=fid,
                category=cat,
                title=title,
                explanation=expl,
                page=int(d.get("page") or 1),
                row=int(d.get("row") if d.get("row") is not None else -1),
                left_text=l_txt,
                right_text=r_txt,
            )
        )

    def _is_degenerate_summary(text: str) -> bool:
        if not text or len(text) < 12:
            return True
        low = text.casefold()
        # Reject hallucinated JSON-schema echoing or prompt-placeholder text.
        junk_phrases = (
            "modified left page",
            "modified right page",
            "2-3 sentence clear summary",
            "1-2 sentence plain explanation",
            "short user-friendly title",
        )
        if any(p in low for p in junk_phrases):
            return True
        # Reject repetition loops (e.g. same sentence repeated 3+ times).
        parts = [
            re.sub(r"^\d+\.\s*", "", p).strip().casefold()
            for p in re.split(r"(?:\n+|(?<=[.!?])\s+|\s+(?=\d+\.\s+))", text)
            if len(p.strip()) >= 12
        ]
        if len(parts) >= 4 and len(set(parts)) <= max(2, len(parts) // 2):
            return True
        return False

    if not summary or _is_degenerate_summary(summary):
        content_items = [f for f in findings if f.category != "layout"]
        layout_cnt = sum(1 for f in findings if f.category == "layout")
        content_cnt = len(content_items)
        if content_cnt == 0 and layout_cnt > 0:
            summary = (
                f"İki belgedeki metinler eşleşmektedir; incelenen {layout_cnt} noktada yalnızca sayfa düzeni ve konum değişikliği tespit edildi."
                if is_tr
                else f"The text across both documents matches; all {layout_cnt} highlighted items are layout or position changes only."
            )
        else:
            bullets: list[str] = []
            for f in content_items[:4]:
                snippet = f.title or (f.right_text or f.left_text)[:60]
                if snippet:
                    bullets.append(f"- {snippet}")
            header = (
                f"{content_cnt} içerik/ifade değişikliği"
                + (f" ve {layout_cnt} konum değişikliği" if layout_cnt else "")
                + " tespit edildi:"
                if is_tr
                else f"{content_cnt} content/wording change(s)"
                + (f" and {layout_cnt} layout shift(s)" if layout_cnt else "")
                + " detected:"
            )
            summary = header + ("\n" + "\n".join(bullets) if bullets else "")

    elapsed_ms = int((time.monotonic() - started) * 1000)
    analysis_res = AiAnalysisResult(
        summary=summary,
        verdict=verdict,
        items=findings,
        model=model_label,
        elapsed_ms=elapsed_ms,
    )
    result.ai_analysis = analysis_res.as_dict()
    return analysis_res


def explain_row_with_ai(
    result: DiffResult,
    row_index: int,
    language: str = "tr",
    *,
    config: AiConfig | None = None,
    ai_dir: Path | None = None,
) -> AiFinding:
    """Explain a single row difference or layout shift using the local AI engine."""
    if row_index < 0 or row_index >= len(result.rows):
        raise AiError(f"Row index out of range: {row_index}")

    row = result.rows[row_index]
    a = row.left
    b = row.right
    left_txt = (a.text.strip() if a and a.text else "")
    right_txt = (b.text.strip() if b and b.text else "")
    shift_meta = (
        (b.style.get("position_shift") if b and b.style else None)
        or (a.style.get("position_shift") if a and a.style else None)
    )
    page_num = (b.page + 1) if b is not None else ((a.page + 1) if a is not None else 1)
    item_id = int(shift_meta["id"]) if (shift_meta and shift_meta.get("id")) else (row_index + 1)

    cfg = config or load_config(ai_dir)
    base_url, model_label = ensure_server_running(cfg, ai_dir)
    is_tr = str(language).lower().startswith("tr")
    lang_instruction = (
        "Yanıtını tamamen TÜRKÇE, sade ve anlaşılır bir dille ver. Asla Δx, Δy, pt veya teknik koordinat yazma."
        if is_tr
        else "Respond entirely in plain, user-friendly ENGLISH. Never mention technical coordinates like Δx, Δy, or pt."
    )

    domain_profile = DOMAIN_PROFILES.get(cfg.domain) or DOMAIN_PROFILES["general"]
    domain_hint = domain_profile["prompt_tr" if is_tr else "prompt_en"]
    domain_clause = f"{domain_hint} " if domain_hint else ""
    system_prompt = (
        "You are a clear document comparison assistant. "
        "Explain what changed in this single line in 1-2 simple sentences for an everyday user. "
        f"{domain_clause}{lang_instruction} "
        "Return ONLY valid JSON:\n"
        "{\n"
        '  "category": "content | rewording | layout",\n'
        '  "title": "Short title",\n'
        '  "explanation": "1-2 sentence plain explanation"\n'
        "}"
    )
    user_payload = {
        "page": page_num,
        "kind": row.kind,
        "left": left_txt[:400],
        "right": right_txt[:400],
        "movement": _humanize_shift(shift_meta, is_tr=is_tr) if shift_meta else None,
    }
    raw_reply = _chat_completion(
        base_url,
        cfg.custom_model or model_label,
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": json.dumps(user_payload, ensure_ascii=False)},
        ],
        max_tokens=260,
        timeout=cfg.timeout,
    )
    parsed = _extract_json_object(raw_reply)
    if parsed:
        cat = str(parsed.get("category") or "").strip().lower()
        if cat not in ("content", "rewording", "layout"):
            cat = "layout" if (shift_meta and left_txt.casefold() == right_txt.casefold()) else "content"
        title = _strip_technical_jargon(str(parsed.get("title") or f"#{item_id}").strip())
        explanation = _strip_technical_jargon(str(parsed.get("explanation") or raw_reply[:240]).strip())
    else:
        cat = "layout" if (shift_meta and left_txt.casefold() == right_txt.casefold()) else "content"
        title = f"#{item_id}"
        explanation = _strip_technical_jargon(raw_reply.strip()[:280])

    finding = AiFinding(
        id=item_id,
        category=cat,
        title=title,
        explanation=explanation,
        page=page_num,
        row=row_index,
        left_text=left_txt[:220],
        right_text=right_txt[:220],
    )
    return finding
