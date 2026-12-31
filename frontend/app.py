import streamlit as st
import requests

st.set_page_config(page_title="FraudShield AI", layout="wide")
st.title("FraudShield AI - Real-Time Risk Dashboard")

st.sidebar.header("Simulate Transaction")
tx_id = st.sidebar.text_input("Transaction ID", "TXN-1001")
amount = st.sidebar.number_input("Amount (INR)", min_value=1.0, value=65000.0)
hour = st.sidebar.slider("Hour of Day", 0, 23, 2)
freq = st.sidebar.number_input("Transactions in Last Hour", min_value=1, value=6)
new_loc = st.sidebar.checkbox("New Location?", value=True)

if st.sidebar.button("Analyze Transaction"):
    payload = {
        "transaction_id": tx_id,
        "amount": amount,
        "hour": hour,
        "tx_count_last_hour": freq,
        "is_new_location": new_loc,
    }
    try:
        res = requests.post("http://127.0.0.1:8000/score", json=payload, timeout=5)
        data = res.json()

        col1, col2 = st.columns(2)
        col1.metric("Risk Score", f"{data['risk_score']} / 100")
        col2.metric("Risk Level", data["risk_level"])

        if data["risk_level"] == "High":
            st.error("High-Risk Fraud Alert Triggered")
        elif data["risk_level"] == "Medium":
            st.warning("Medium Risk - Review Recommended")
        else:
            st.success("Low Risk - Transaction Looks Normal")

        st.subheader("Why was it flagged?")
        for r in data["reasons"]:
            st.write(f"- {r}")

    except Exception as e:
        st.error(f"Could not connect to backend API: {e}")
