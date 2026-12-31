import json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from sklearn.ensemble import IsolationForest

# Synthetic baseline of normal transactions: [amount, hour, tx_count_last_hour, is_new_location]
_BASELINE = np.array([
    [500, 11, 1, 0], [1200, 14, 1, 0], [2500, 16, 2, 0], [800, 10, 1, 0],
    [3000, 18, 2, 0], [1500, 13, 1, 0], [4000, 15, 2, 0], [600, 9, 1, 0],
    [2200, 17, 1, 0], [1800, 12, 2, 0], [950, 19, 1, 0], [3500, 20, 2, 0],
])

_model = IsolationForest(contamination=0.1, random_state=42).fit(_BASELINE)
_LOG_FILE = Path("logs/audit.jsonl")

def get_anomaly_signal(amount: float, hour: int, tx_count: int, is_new_loc: bool) -> dict:
    x = np.array([[amount, hour, tx_count, int(is_new_loc)]])
    is_anomaly = _model.predict(x)[0] == -1
    raw_score = float(_model.decision_function(x)[0])
    return {"is_anomaly": bool(is_anomaly), "anomaly_score": round(raw_score, 3)}

def log_audit_event(payload: dict, result: dict) -> None:
    _LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "input": payload,
        "output": result,
    }
    with _LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
