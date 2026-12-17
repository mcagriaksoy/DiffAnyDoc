"""Offline semantic paragraph matching via ONNX Runtime (multilingual-e5-small).

Pairs unmatched deleted and inserted paragraphs that express the same meaning
using different wording (e.g. "Payment within 30 days" <-> "Invoice due in one
month", or Turkish equivalents) across 100+ languages — 100% locally on CPU.

Runtime dependencies (``onnxruntime`` MIT, ``tokenizers`` Apache-2.0, ``numpy``
BSD-3) are strictly permissive and optional: if not installed or if the ONNX
model has not been downloaded yet, every check degrades gracefully to ``False``
without affecting standard diffing.
"""

from __future__ import annotations

import os
import threading
from collections import OrderedDict
from pathlib import Path
from typing import Any, Callable
from urllib.request import Request, urlopen

from .ai import default_ai_dir
from .model import Row

#: Pluggable ONNX embedding model registry (all permissive licenses).
EMBEDDING_PRESETS: dict[str, dict[str, Any]] = {
    "multilingual-e5-small": {
        "id": "multilingual-e5-small",
        "name": "🌐 Multilingual-E5-Small (Multi-language · ~129 MB)",
        "license": "MIT",
        "size_mb": 129,
        "prefix": "passage: ",
        "pad_id": 1,
        "pad_token": "<pad>",
        "max_length": 256,
        "model_filename": "model_quantized.onnx",
        "tokenizer_filename": "tokenizer.json",
        "model_url": (
            "https://huggingface.co/Xenova/multilingual-e5-small/resolve/main/"
            "onnx/model_quantized.onnx"
        ),
        "tokenizer_url": (
            "https://huggingface.co/intfloat/multilingual-e5-small/resolve/main/"
            "onnx/tokenizer.json"
        ),
    },
    "all-minilm-l6-v2": {
        "id": "all-minilm-l6-v2",
        "name": "[EN] all-MiniLM-L6-v2 (Fast English · ~23 MB)",
        "license": "Apache-2.0",
        "size_mb": 23,
        "prefix": "",
        "pad_id": 0,
        "pad_token": "[PAD]",
        "max_length": 256,
        "model_filename": "model_quantized.onnx",
        "tokenizer_filename": "tokenizer.json",
        "model_url": (
            "https://huggingface.co/Xenova/all-MiniLM-L6-v2/resolve/main/"
            "onnx/model_quantized.onnx"
        ),
        "tokenizer_url": (
            "https://huggingface.co/Xenova/all-MiniLM-L6-v2/resolve/main/"
            "tokenizer.json"
        ),
    },
    "bge-small-en-v1.5": {
        "id": "bge-small-en-v1.5",
        "name": "[EN] BGE-Small-EN v1.5 (Accurate English · ~33 MB)",
        "license": "MIT",
        "size_mb": 33,
        "prefix": "",
        "pad_id": 0,
        "pad_token": "[PAD]",
        "max_length": 256,
        "model_filename": "model_quantized.onnx",
        "tokenizer_filename": "tokenizer.json",
        "model_url": (
            "https://huggingface.co/Xenova/bge-small-en-v1.5/resolve/main/"
            "onnx/model_quantized.onnx"
        ),
        "tokenizer_url": (
            "https://huggingface.co/Xenova/bge-small-en-v1.5/resolve/main/"
            "tokenizer.json"
        ),
    },
    "paraphrase-multilingual-minilm": {
        "id": "paraphrase-multilingual-minilm",
        "name": "🌐 Paraphrase-Multilingual-MiniLM (Multi-language · ~129 MB)",
        "license": "Apache-2.0",
        "size_mb": 129,
        "prefix": "",
        "pad_id": 1,
        "pad_token": "<pad>",
        "max_length": 256,
        "model_filename": "model_quantized.onnx",
        "tokenizer_filename": "tokenizer.json",
        "model_url": (
            "https://huggingface.co/Xenova/paraphrase-multilingual-MiniLM-L12-v2/resolve/main/"
            "onnx/model_quantized.onnx"
        ),
        "tokenizer_url": (
            "https://huggingface.co/Xenova/paraphrase-multilingual-MiniLM-L12-v2/resolve/main/"
            "tokenizer.json"
        ),
    },
    "bilge-embedding-1b": {
        "id": "bilge-embedding-1b",
        "name": "[TR] TÜBİTAK BİLGEM · Bilge-embedding-1B (Türkçe · Manual)",
        "license": "bilge-community-1.0",
        "attribution": "Built with Bilge (TÜBİTAK BİLGEM)",
        "gated": True,
        "hf_url": "https://huggingface.co/BILGEM-AI/Bilge-embedding-1B",
        "size_mb": 650,
        "prefix": "",
        "pad_id": 0,
        "pad_token": "<pad>",
        "max_length": 512,
        "model_filename": "model_quantized.onnx",
        "tokenizer_filename": "tokenizer.json",
        "model_url": "",
        "tokenizer_url": "",
    },
}

DEFAULT_EMBEDDING_MODEL = "multilingual-e5-small"
DEFAULT_SIMILARITY_THRESHOLD = 0.78
_MAX_CANDIDATES_PER_SIDE = 120
_MAX_EMBED_CACHE = 2048

_ENGINE_LOCK = threading.Lock()
_SESSIONS: dict[str, tuple[Any, Any]] = {}
_EMBED_CACHE: "OrderedDict[tuple[str, str], Any]" = OrderedDict()

_DL_LOCK = threading.Lock()
_DL_CANCEL = threading.Event()
_DL_STATE: dict[str, Any] = {
    "status": "idle",  # idle | downloading | completed | cancelled | error
    "model": DEFAULT_EMBEDDING_MODEL,
    "stage": "",
    "downloaded_bytes": 0,
    "total_bytes": 0,
    "percent": 0.0,
    "error": None,
}


def has_onnx_runtime() -> bool:
    """Return True when ``onnxruntime``, ``tokenizers``, and ``numpy`` are importable."""
    try:
        import numpy  # noqa: F401
        import onnxruntime  # noqa: F401
        import tokenizers  # noqa: F401

        return True
    except ImportError:
        return False


def _semantic_config_path(ai_dir: Path | None = None) -> Path:
    return (ai_dir or default_ai_dir()) / "embeddings" / "config.json"


def load_semantic_config(ai_dir: Path | None = None) -> dict[str, Any]:
    import json

    path = _semantic_config_path(ai_dir)
    model_id = DEFAULT_EMBEDDING_MODEL
    enabled: bool | None = None
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            mid = str(raw.get("model_id") or "").strip()
            if mid in EMBEDDING_PRESETS:
                model_id = mid
            if "enabled" in raw:
                enabled = bool(raw["enabled"])
    except (OSError, ValueError, TypeError):
        pass
    if enabled is None:
        # Auto-enable by default once the selected ONNX model is installed.
        enabled = is_semantic_model_installed(model_id, ai_dir)
    return {"model_id": model_id, "enabled": enabled}


def save_semantic_config(
    *,
    model_id: str | None = None,
    enabled: bool | None = None,
    ai_dir: Path | None = None,
) -> dict[str, Any]:
    import json

    cur = load_semantic_config(ai_dir)
    next_model = cur["model_id"]
    if model_id is not None:
        if model_id not in EMBEDDING_PRESETS:
            raise ValueError(f"Unknown embedding model: {model_id}")
        next_model = model_id
    next_enabled = cur["enabled"] if enabled is None else bool(enabled)

    path = _semantic_config_path(ai_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"model_id": next_model, "enabled": next_enabled}
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    if next_model != cur["model_id"]:
        # Release previously loaded ONNX session (~130-250 MB RAM) when switching models.
        with _ENGINE_LOCK:
            _SESSIONS.clear()
    return data


def load_semantic_model_id(ai_dir: Path | None = None) -> str:
    return str(load_semantic_config(ai_dir)["model_id"])


def save_semantic_model_id(model_id: str, ai_dir: Path | None = None) -> str:
    return str(save_semantic_config(model_id=model_id, ai_dir=ai_dir)["model_id"])


def embedding_model_dir(
    model_id: str | None = None,
    ai_dir: Path | None = None,
) -> Path:
    root = ai_dir or default_ai_dir()
    resolved = model_id or load_semantic_model_id(ai_dir)
    return root / "embeddings" / resolved


def is_semantic_model_installed(
    model_id: str | None = None,
    ai_dir: Path | None = None,
) -> bool:
    resolved = model_id or load_semantic_model_id(ai_dir)
    info = EMBEDDING_PRESETS.get(resolved)
    if not info:
        return False
    mdir = embedding_model_dir(resolved, ai_dir)
    mfile = mdir / str(info["model_filename"])
    tfile = mdir / str(info["tokenizer_filename"])
    return (
        mfile.is_file()
        and mfile.stat().st_size > 1024 * 1024
        and tfile.is_file()
        and tfile.stat().st_size > 1024
    )


def is_semantic_available(
    model_id: str | None = None,
    ai_dir: Path | None = None,
) -> bool:
    """Whether semantic ONNX matching can run right now."""
    return has_onnx_runtime() and is_semantic_model_installed(model_id, ai_dir)


def semantic_download_status() -> dict[str, Any]:
    with _DL_LOCK:
        out = dict(_DL_STATE)
        out["active"] = out.get("status") == "downloading"
        return out


def cancel_semantic_download() -> dict[str, Any]:
    _DL_CANCEL.set()
    with _DL_LOCK:
        if _DL_STATE["status"] == "downloading":
            _DL_STATE["status"] = "cancelled"
        return dict(_DL_STATE)


def get_semantic_status(
    model_id: str | None = None,
    ai_dir: Path | None = None,
) -> dict[str, Any]:
    cfg = load_semantic_config(ai_dir)
    resolved = model_id or str(cfg["model_id"])
    info = EMBEDDING_PRESETS.get(resolved) or EMBEDDING_PRESETS[DEFAULT_EMBEDDING_MODEL]
    rt_ok = has_onnx_runtime()
    model_ok = is_semantic_model_installed(info["id"], ai_dir)
    presets = [
        {
            "id": p["id"],
            "name": p["name"],
            "size_mb": p["size_mb"],
            "license": p["license"],
            "gated": bool(p.get("gated", False)),
            "hf_url": p.get("hf_url") or "",
            "installed": is_semantic_model_installed(p["id"], ai_dir),
        }
        for p in EMBEDDING_PRESETS.values()
    ]
    return {
        "available": rt_ok and model_ok,
        "enabled": bool(cfg["enabled"]),
        "runtime_installed": rt_ok,
        "model_installed": model_ok,
        "model_id": info["id"],
        "model_name": info["name"],
        "size_mb": info["size_mb"],
        "license": info["license"],
        "gated": bool(info.get("gated", False)),
        "hf_url": info.get("hf_url") or "",
        "model_dir": str(embedding_model_dir(info["id"], ai_dir)),
        "presets": presets,
        "download": semantic_download_status(),
    }


def _download_one(url: str, dest: Path, stage: str, base_done: int, grand_total: int) -> int:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_file = dest.with_suffix(dest.suffix + ".part")
    req = Request(url, headers={"User-Agent": "DiffAnyDoc-Semantic/1.0"})
    done = base_done
    with urlopen(req, timeout=30.0) as resp:
        content_len = int(resp.headers.get("Content-Length") or 0)
        total = grand_total if grand_total > 0 else content_len
        with tmp_file.open("wb") as out:
            while True:
                if _DL_CANCEL.is_set():
                    raise RuntimeError("Download cancelled")
                chunk = resp.read(256 * 1024)
                if not chunk:
                    break
                out.write(chunk)
                done += len(chunk)
                with _DL_LOCK:
                    _DL_STATE["stage"] = stage
                    _DL_STATE["downloaded_bytes"] = done
                    if total > 0:
                        _DL_STATE["total_bytes"] = total
                        _DL_STATE["percent"] = round(min(99.9, (done * 100.0) / total), 1)
    import time

    for attempt in range(5):
        try:
            os.replace(tmp_file, dest)
            break
        except PermissionError:
            if attempt == 4:
                raise
            time.sleep(0.35 * (attempt + 1))
    return done


def start_semantic_download(
    model_id: str | None = None,
    ai_dir: Path | None = None,
) -> dict[str, Any]:
    """Download the ONNX semantic embedding model + tokenizer in a background thread."""
    resolved = model_id or load_semantic_model_id(ai_dir)
    info = EMBEDDING_PRESETS.get(resolved)
    if not info:
        raise ValueError(f"Unknown embedding model: {resolved}")
    if info.get("gated") or not info.get("model_url"):
        raise ValueError(
            f"{info['name']} requires manual download from Hugging Face ({info.get('hf_url', '')})."
        )
    model_id = resolved

    with _DL_LOCK:
        if _DL_STATE["status"] == "downloading":
            return semantic_download_status()
        _DL_CANCEL.clear()
        est_total = int(info["size_mb"]) * 1024 * 1024
        _DL_STATE.update(
            {
                "status": "downloading",
                "model": model_id,
                "stage": str(info["tokenizer_filename"]),
                "downloaded_bytes": 0,
                "total_bytes": est_total,
                "percent": 0.0,
                "error": None,
            }
        )

    def _worker() -> None:
        try:
            mdir = embedding_model_dir(model_id, ai_dir)
            t_dest = mdir / str(info["tokenizer_filename"])
            m_dest = mdir / str(info["model_filename"])
            est = int(info["size_mb"]) * 1024 * 1024
            done = 0
            if not (t_dest.is_file() and t_dest.stat().st_size > 1024):
                done = _download_one(
                    str(info["tokenizer_url"]),
                    t_dest,
                    str(info["tokenizer_filename"]),
                    done,
                    est,
                )
            if not (m_dest.is_file() and m_dest.stat().st_size > 1024 * 1024):
                done = _download_one(
                    str(info["model_url"]),
                    m_dest,
                    str(info["model_filename"]),
                    done,
                    est,
                )
            with _DL_LOCK:
                _DL_STATE.update(
                    {
                        "status": "completed",
                        "stage": "ready",
                        "downloaded_bytes": done,
                        "percent": 100.0,
                        "error": None,
                    }
                )
        except Exception as exc:
            with _DL_LOCK:
                if _DL_CANCEL.is_set():
                    _DL_STATE["status"] = "cancelled"
                    _DL_STATE["error"] = None
                else:
                    _DL_STATE["status"] = "error"
                    _DL_STATE["error"] = str(exc)

    threading.Thread(target=_worker, daemon=True, name="diffanydoc-semantic-dl").start()
    return semantic_download_status()


def _load_session(
    model_id: str = DEFAULT_EMBEDDING_MODEL,
    ai_dir: Path | None = None,
) -> tuple[Any, Any]:
    key = f"{model_id}:{ai_dir or ''}"
    with _ENGINE_LOCK:
        cached = _SESSIONS.get(key)
        if cached is not None:
            return cached
        # Keep at most 1 active ONNX session in memory to avoid multi-hundred-MB RAM growth.
        _SESSIONS.clear()

        import onnxruntime as ort
        from tokenizers import Tokenizer

        info = EMBEDDING_PRESETS[model_id]
        mdir = embedding_model_dir(model_id, ai_dir)
        tokenizer = Tokenizer.from_file(str(mdir / str(info["tokenizer_filename"])))
        tokenizer.enable_truncation(max_length=int(info.get("max_length", 256)))
        tokenizer.enable_padding(
            pad_id=int(info.get("pad_id", 1)),
            pad_token=str(info.get("pad_token", "<pad>")),
        )

        sess_opts = ort.SessionOptions()
        sess_opts.intra_op_num_threads = max(1, min((os.cpu_count() or 4) - 1, 4))
        sess_opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        session = ort.InferenceSession(
            str(mdir / str(info["model_filename"])),
            sess_options=sess_opts,
            providers=["CPUExecutionProvider"],
        )
        _SESSIONS[key] = (tokenizer, session)
        return tokenizer, session


def embed_texts(
    texts: list[str],
    *,
    model_id: str = DEFAULT_EMBEDDING_MODEL,
    ai_dir: Path | None = None,
) -> Any:
    """Return L2-normalized float32 embeddings ``(N, D)`` for ``texts`` via ONNX Runtime."""
    import numpy as np

    if not texts:
        return np.zeros((0, 0), dtype=np.float32)

    info = EMBEDDING_PRESETS[model_id]
    prefix = str(info.get("prefix") or "")

    # Reuse cached vectors where possible
    results: list[Any] = [None] * len(texts)
    missing_indices: list[int] = []
    missing_inputs: list[str] = []
    with _ENGINE_LOCK:
        for i, txt in enumerate(texts):
            ck = (model_id, txt)
            vec = _EMBED_CACHE.get(ck)
            if vec is not None:
                _EMBED_CACHE.move_to_end(ck)
                results[i] = vec
            else:
                missing_indices.append(i)
                missing_inputs.append(prefix + txt)

    if missing_inputs:
        tokenizer, session = _load_session(model_id, ai_dir)
        input_names = {inp.name for inp in session.get_inputs()}
        batch_size = 32
        computed: list[Any] = []

        for start in range(0, len(missing_inputs), batch_size):
            batch = missing_inputs[start : start + batch_size]
            encoded = tokenizer.encode_batch(batch)
            input_ids = np.array([e.ids for e in encoded], dtype=np.int64)
            attention_mask = np.array([e.attention_mask for e in encoded], dtype=np.int64)
            feeds: dict[str, Any] = {
                "input_ids": input_ids,
                "attention_mask": attention_mask,
            }
            if "token_type_ids" in input_names:
                feeds["token_type_ids"] = np.zeros_like(input_ids, dtype=np.int64)

            outputs = session.run(None, feeds)
            token_embs = outputs[0].astype(np.float32)  # (B, L, D)
            mask_exp = attention_mask[:, :, None].astype(np.float32)
            summed = (token_embs * mask_exp).sum(axis=1)
            denom = np.clip(mask_exp.sum(axis=1), a_min=1e-9, a_max=None)
            pooled = summed / denom
            norms = np.linalg.norm(pooled, axis=1, keepdims=True)
            normed = pooled / np.clip(norms, a_min=1e-12, a_max=None)
            for row_vec in normed:
                computed.append(row_vec)

        with _ENGINE_LOCK:
            for idx, vec in zip(missing_indices, computed):
                results[idx] = vec
                ck = (model_id, texts[idx])
                _EMBED_CACHE[ck] = vec
                _EMBED_CACHE.move_to_end(ck)
                while len(_EMBED_CACHE) > _MAX_EMBED_CACHE:
                    _EMBED_CACHE.popitem(last=False)

    return np.stack(results, axis=0)


def _cosine_matrix(left_vecs: Any, right_vecs: Any) -> list[list[float]]:
    """Compute cosine similarity matrix without assuming numpy when a test injects plain lists."""
    try:
        mat = left_vecs @ right_vecs.T
        return mat.tolist()
    except Exception:
        import math

        out: list[list[float]] = []
        for lv in left_vecs:
            ln = math.sqrt(sum(x * x for x in lv)) or 1.0
            row_scores: list[float] = []
            for rv in right_vecs:
                rn = math.sqrt(sum(x * x for x in rv)) or 1.0
                dot = sum(a * b for a, b in zip(lv, rv))
                row_scores.append(dot / (ln * rn))
            out.append(row_scores)
        return out


def _lexical_jaccard(a: str, b: str) -> float:
    import re

    wa = {w for w in re.findall(r"\w+", a.casefold()) if len(w) >= 2}
    wb = {w for w in re.findall(r"\w+", b.casefold()) if len(w) >= 2}
    if not wa or not wb:
        return 0.0
    return len(wa & wb) / len(wa | wb)


def pair_semantic_rows(
    rows: list[Row],
    *,
    threshold: float = DEFAULT_SIMILARITY_THRESHOLD,
    model_id: str | None = None,
    ai_dir: Path | None = None,
    embed_fn: Callable[[list[str]], Any] | None = None,
) -> list[Row]:
    """Detect semantically equivalent rewritten rows and pair unmatched delete/insert rows.

    Handles two real-world cases:
    1. Existing ``replace`` rows where wording changed significantly (low lexical
       overlap) but meaning stayed the same (e.g. ``"7 days"`` <-> ``"1 week"``).
    2. Unmatched ``delete`` + ``insert`` rows (e.g. moved & rewritten clauses)
       that express the same meaning across 100+ languages.

    Annotated rows receive ``style["semantic_match"] = {"score": 0.92, "pct": 92}``.
    """
    from .diff.lines import inline_diff

    del_indices: list[int] = []
    ins_indices: list[int] = []
    replace_indices: list[int] = []

    for idx, row in enumerate(rows):
        if row.kind == "delete" and row.left is not None and row.right is None:
            if len(row.left.text.strip()) >= 8:
                del_indices.append(idx)
        elif row.kind == "insert" and row.right is not None and row.left is None:
            if len(row.right.text.strip()) >= 8:
                ins_indices.append(idx)
        elif row.kind == "replace" and row.left is not None and row.right is not None:
            lt = row.left.text.strip()
            rt = row.right.text.strip()
            if len(lt) >= 8 and len(rt) >= 8 and lt.casefold() != rt.casefold():
                # Only score meaningfully reworded rows (not tiny 1-char typos)
                if _lexical_jaccard(lt, rt) < 0.72:
                    replace_indices.append(idx)

    has_unmatched = bool(del_indices and ins_indices)
    if not has_unmatched and not replace_indices:
        return rows

    resolved_model = model_id or load_semantic_model_id(ai_dir)
    if embed_fn is None:
        if not is_semantic_available(resolved_model, ai_dir):
            return rows
        embed_fn = lambda batch: embed_texts(batch, model_id=resolved_model, ai_dir=ai_dir)

    # 1) Score already-aligned replace rows with low lexical overlap
    if replace_indices:
        rep_slice = replace_indices[:_MAX_CANDIDATES_PER_SIDE]
        rep_left = [rows[i].left.text.strip() for i in rep_slice if rows[i].left is not None]
        rep_right = [rows[i].right.text.strip() for i in rep_slice if rows[i].right is not None]
        try:
            lv = embed_fn(rep_left)
            rv = embed_fn(rep_right)
            mat = _cosine_matrix(lv, rv)
            for k, r_idx in enumerate(rep_slice):
                score = float(mat[k][k])
                if score >= threshold:
                    pct = max(1, min(99, round(score * 100)))
                    meta = {"score": round(score, 3), "pct": pct, "mode": "equivalent"}
                    row = rows[r_idx]
                    if row.left is not None:
                        row.left.style = {**row.left.style, "semantic_match": meta}
                    if row.right is not None:
                        row.right.style = {**row.right.style, "semantic_match": meta}
        except Exception:
            pass

    if not has_unmatched:
        return rows

    # 2) Pair unmatched deleted & inserted rows
    del_indices = del_indices[:_MAX_CANDIDATES_PER_SIDE]
    ins_indices = ins_indices[:_MAX_CANDIDATES_PER_SIDE]

    left_texts = [rows[i].left.text.strip() for i in del_indices if rows[i].left is not None]
    right_texts = [rows[i].right.text.strip() for i in ins_indices if rows[i].right is not None]

    try:
        left_vecs = embed_fn(left_texts)
        right_vecs = embed_fn(right_texts)
        sim_mat = _cosine_matrix(left_vecs, right_vecs)
    except Exception:
        return rows

    candidates: list[tuple[float, int, int]] = []
    for li, row_scores in enumerate(sim_mat):
        for ri, score in enumerate(row_scores):
            if score >= threshold:
                candidates.append((float(score), del_indices[li], ins_indices[ri]))

    if not candidates:
        return rows

    candidates.sort(key=lambda item: item[0], reverse=True)
    matched_del: dict[int, tuple[int, float]] = {}
    consumed_ins: set[int] = set()

    for score, d_idx, i_idx in candidates:
        if d_idx in matched_del or i_idx in consumed_ins:
            continue
        matched_del[d_idx] = (i_idx, score)
        consumed_ins.add(i_idx)

    if not matched_del:
        return rows

    out: list[Row] = []
    for idx, row in enumerate(rows):
        if idx in consumed_ins:
            continue
        if idx in matched_del:
            i_idx, score = matched_del[idx]
            ins_row = rows[i_idx]
            assert row.left is not None and ins_row.right is not None
            left_inline, right_inline = inline_diff(row.left.text, ins_row.right.text)
            pct = max(1, min(99, round(score * 100)))
            meta = {"score": round(score, 3), "pct": pct, "mode": "paired"}
            row.left.style = {**row.left.style, "semantic_match": meta}
            ins_row.right.style = {**ins_row.right.style, "semantic_match": meta}
            out.append(
                Row(
                    kind="replace",
                    left=row.left,
                    right=ins_row.right,
                    left_inline=left_inline,
                    right_inline=right_inline,
                    moved=False,
                )
            )
            continue
        out.append(row)
    return out
