from fastapi import FastAPI
from pydantic import BaseModel, Field
from ml_engine.anomaly import get_anomaly_signal, log_audit_event
from ml_engine.rules import score_transaction

app = FastAPI(title="FraudShield AI API")

class Transaction(BaseModel):
    transaction_id: str
    amount: float = Field(gt=0)
    hour: int = Field(ge=0, le=23)
    tx_count_last_hour: int = Field(ge=1)
    is_new_location: bool = False

@app.get("/")
def health_check():
    return {"status": "FraudShield AI is running"}

@app.post("/score")
def score_tx(tx: Transaction):
    payload = tx.model_dump()
    result = score_transaction(payload)

    ml = get_anomaly_signal(tx.amount, tx.hour, tx.tx_count_last_hour, tx.is_new_location)
    score = min(100, result["risk_score"] + (15 if ml["is_anomaly"] else 0))
    reasons = list(result["reasons"])
    if ml["is_anomaly"]:
        reasons.append(f"ML anomaly detected (score: {ml['anomaly_score']})")

    level = "High" if score >= 70 else "Medium" if score >= 40 else "Low"
    response = {
        "transaction_id": tx.transaction_id,
        "risk_score": score,
        "risk_level": level,
        "reasons": reasons,
        "ml_anomaly": ml,
    }
    log_audit_event(payload, response)
    return response
