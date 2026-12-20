from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


GENESIS_HASH = "0" * 64


def _digest(entry: dict[str, Any]) -> str:
    payload = json.dumps(entry, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def write_audit(path: Path, actions: list[tuple[str, str, dict[str, Any]]]) -> None:
    previous_hash = GENESIS_HASH
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for action, subject_id, details in actions:
            entry = {
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "actor": "bizqa-pipeline",
                "action": action,
                "subject_id": subject_id,
                "details": details,
                "previous_hash": previous_hash,
            }
            entry["entry_hash"] = _digest(entry)
            handle.write(json.dumps(entry, sort_keys=True, ensure_ascii=True) + "\n")
            previous_hash = entry["entry_hash"]


def verify_audit(path: Path) -> tuple[bool, int, str | None]:
    previous_hash = GENESIS_HASH
    count = 0
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            entry = json.loads(line)
            actual = entry.pop("entry_hash", None)
            if entry.get("previous_hash") != previous_hash:
                return False, count, f"Broken previous_hash at line {line_number}"
            expected = _digest(entry)
            if actual != expected:
                return False, count, f"Invalid entry_hash at line {line_number}"
            previous_hash = str(actual)
            count += 1
    return True, count, None

