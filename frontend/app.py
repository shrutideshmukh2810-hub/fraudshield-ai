import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="FraudShield AI", layout="wide")
st.title("FraudShield AI - Real-Time Risk Dashboard")
st.caption("The Bug Syndicate | FITCS | Nirmaan AI Industry Challenge Prototype")

if "history" not in st.session_state:
    st.session_state.history = []

st.sidebar.header("Simulate Transaction")
tx_id = st.sidebar.text_input("Transaction ID", f"TXN-{1001 + len(st.session_state.history)}")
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
        res.raise_for_status()
        data = res.json()

        record = {
            "transaction_id": data["transaction_id"],
            "amount_inr": amount,
            "hour": hour,
            "tx_count_last_hour": freq,
            "new_location": new_loc,
            "risk_score": data["risk_score"],
            "risk_level": data["risk_level"],
            "reasons": " | ".join(data["reasons"]),
        }
        st.session_state.history.append(record)

        col1, col2, col3 = st.columns(3)
        col1.metric("Latest Risk Score", f"{data['risk_score']} / 100")
        col2.metric("Risk Level", data["risk_level"])
        high_count = sum(1 for r in st.session_state.history if r["risk_level"] == "High")
        col3.metric("High-Risk Alerts", high_count)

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

if st.session_state.history:
    df = pd.DataFrame(st.session_state.history)

    st.divider()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Transactions Scanned", len(df))
    c2.metric("High Risk", int((df["risk_level"] == "High").sum()))
    c3.metric("Medium Risk", int((df["risk_level"] == "Medium").sum()))
    c4.metric("Low Risk", int((df["risk_level"] == "Low").sum()))

    st.subheader("Risk Score Trend")
    st.bar_chart(df.set_index("transaction_id")["risk_score"])

    st.subheader("Recent Transaction Log")
    st.dataframe(df, use_container_width=True)
