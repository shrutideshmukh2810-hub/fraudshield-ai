import hashlib
import json
from pathlib import Path

AUDIT_PATH = Path("logs/audit.jsonl")

def append_chained_audit(record: dict) -> dict:
    AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prev_hash = "GENESIS"
    if AUDIT_PATH.exists():
        lines = [ln for ln in AUDIT_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if lines:
            try:
                prev_hash = json.loads(lines[-1]).get("entry_hash", "GENESIS")
            except Exception:
                prev_hash = "GENESIS"

    payload = {**record, "prev_hash": prev_hash}
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()
    payload["entry_hash"] = digest

    with AUDIT_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(payload) + "\n")
    return payload
