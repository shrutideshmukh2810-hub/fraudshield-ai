def score_transaction(tx: dict) -> dict:
    score = 0
    reasons = []

    amount = tx.get("amount", 0)
    hour = tx.get("hour", 12)
    tx_count_last_hour = tx.get("tx_count_last_hour", 1)
    is_new_location = tx.get("is_new_location", False)

    if amount > 50000:
        score += 45
        reasons.append(f"Unusually high transaction amount (INR {amount:,.2f}).")
    elif amount > 20000:
        score += 20
        reasons.append(f"Elevated transaction amount (INR {amount:,.2f}).")

    if tx_count_last_hour >= 5:
        score += 35
        reasons.append(f"High frequency: {tx_count_last_hour} transactions in the last hour.")

    if 0 <= hour <= 5:
        score += 15
        reasons.append(f"Transaction occurred at an unusual hour ({hour}:00).")

    if is_new_location:
        score += 20
        reasons.append("Transaction initiated from a new or unrecognized location.")

    score = min(score, 100)

    if score >= 70:
        risk_level = "High"
    elif score >= 35:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    if not reasons:
        reasons.append("Transaction matches normal spending behavior.")

    return {
        "risk_score": score,
        "risk_level": risk_level,
        "reasons": reasons,
    }
