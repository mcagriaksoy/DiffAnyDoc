"""Local-only "recent comparisons" list.

Privacy: only file names, local paths, a similarity figure and a timestamp are
stored, in a small JSON file on this machine. Document contents are never
written and nothing is ever sent over the network. Entries can be deleted one
by one or all at once.
"""

from __future__ import annotations

import json
import os
import sys
import time
import uuid
from pathlib import Path
from typing import Any

MAX_ENTRIES = 5


def history_path() -> Path:
    override = os.environ.get("DIFFANYDOC_HISTORY_FILE")
    if override:
        return Path(override)
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local" / "share"))
    return base / "DiffAnyDoc" / "history.json"


def load() -> list[dict[str, Any]]:
    try:
        data = json.loads(history_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(data, list):
        return []
    return [e for e in data if isinstance(e, dict) and e.get("id")][:MAX_ENTRIES]


def _save(entries: list[dict[str, Any]]) -> None:
    path = history_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(entries, ensure_ascii=False, indent=1), encoding="utf-8")
    except OSError:
        pass


def add(
    left_name: str,
    right_name: str,
    left_path: str | None = None,
    right_path: str | None = None,
    similarity: float | None = None,
) -> list[dict[str, Any]]:
    entry = {
        "id": uuid.uuid4().hex,
        "left_name": str(left_name)[:200],
        "right_name": str(right_name)[:200],
        "left_path": str(left_path) if left_path else None,
        "right_path": str(right_path) if right_path else None,
        "similarity": round(float(similarity), 4) if similarity is not None else None,
        "ts": int(time.time()),
    }
    same = lambda e: (  # noqa: E731
        e.get("left_name") == entry["left_name"]
        and e.get("right_name") == entry["right_name"]
        and e.get("left_path") == entry["left_path"]
        and e.get("right_path") == entry["right_path"]
    )
    entries = [entry] + [e for e in load() if not same(e)]
    entries = entries[:MAX_ENTRIES]
    _save(entries)
    return entries


def remove(entry_id: str) -> list[dict[str, Any]]:
    entries = [e for e in load() if e.get("id") != entry_id]
    _save(entries)
    return entries


def clear() -> list[dict[str, Any]]:
    _save([])
    return []
