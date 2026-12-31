from fastapi import FastAPI
from pydantic import BaseModel, Field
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
    result = score_transaction(tx.model_dump())
    return {
        "transaction_id": tx.transaction_id,
        **result
    }
