import time
import random
import requests
import pandas as pd
import streamlit as st

API_URL = "http://127.0.0.1:8000/score"

st.set_page_config(
    page_title="FraudShield AI | Command Center",
    page_icon="🛡️",
    layout="wide",
)

# Dark FinTech Custom CSS
st.markdown(
    """
    <style>
    .stApp {
        background-color: #0b0f19;
        color: #f1f5f9;
    }
    .metric-card {
        background: #131b2e;
        border: 1px solid #1e293b;
        border-radius: 12px;
        padding: 16px 20px;
        text-align: left;
    }
    .badge-high {
        background-color: #7f1d1d;
        color: #fecaca;
        padding: 4px 10px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.85rem;
    }
    .badge-medium {
        background-color: #78350f;
        color: #fde68a;
        padding: 4px 10px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.85rem;
    }
    .badge-low {
        background-color: #064e3b;
        color: #a7f3d0;
        padding: 4px 10px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.85rem;
    }
    .txn-card {
        background: #131b2e;
        border: 1px solid #26324d;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Session State
if "history" not in st.session_state:
    st.session_state.history = []
if "decisions" not in st.session_state:
    st.session_state.decisions = {}

SAMPLE_MERCHANTS = [
    ("Swiggy Food", 450, 13, 1, False),
    ("Amazon India", 3200, 19, 2, False),
    ("Metro Transit", 120, 9, 1, False),
    ("CryptoEx Global", 68000, 2, 6, True),
    ("Foreign ATM Wire", 52000, 3, 5, True),
    ("Reliance Digital", 18500, 21, 3, False),
    ("Unknown VPN Merchant", 41000, 1, 7, True),
    ("Uber Rides", 680, 18, 2, False),
    ("Luxury Watch Store", 75000, 4, 4, True),
    ("Zomato Gold", 890, 20, 1, False),
]


def call_score_api(payload):
    try:
        res = requests.post(API_URL, json=payload, timeout=5)
        res.raise_for_status()
        return res.json()
    except Exception as e:
        st.error(f"Backend connect nahi ho paya ({API_URL}): {e}")
        return None


def get_action_label(level):
    if level == "High":
        return "BLOCK", "badge-high"
    if level == "Medium":
        return "REVIEW", "badge-medium"
    return "ALLOW", "badge-low"


# Header
st.markdown("## 🛡️ FraudShield AI — Live Command Center")
st.caption("Real-time Hybrid Fraud Engine • Rule Layer + IsolationForest ML • Audit-Ready")

# Sidebar Controls
with st.sidebar:
    st.header("⚡ Simulation Controls")
    if st.button("🚀 Simulate Live Traffic (5 Txns)", use_container_width=True, type="primary"):
        picks = random.sample(SAMPLE_MERCHANTS, 5)
        with st.spinner("Streaming transactions through /score..."):
            for merchant, amt, hr, cnt, new_loc in picks:
                txn_id = f"TXN-{random.randint(10000, 99999)}"
                payload = {
                    "transaction_id": txn_id,
                    "amount": float(amt),
                    "hour": int(hr),
                    "tx_count_last_hour": int(cnt),
                    "is_new_location": bool(new_loc),
                }
                result = call_score_api(payload)
                if result:
                    result["merchant"] = merchant
                    result["amount"] = amt
                    result["hour"] = hr
                    result["is_new_location"] = new_loc
                    st.session_state.history.insert(0, result)
                time.sleep(0.35)
        st.rerun()

    st.divider()
    st.subheader("🧪 Manual Transaction Test")
    with st.form("manual_txn"):
        m_name = st.text_input("Merchant", "Custom Transfer")
        amount = st.number_input("Amount (INR)", min_value=1.0, value=65000.0, step=500.0)
        hour = st.slider("Hour of Day", 0, 23, 2)
        tx_count = st.slider("Txns in Last Hour", 0, 15, 6)
        new_loc = st.checkbox("New / Unrecognized Location", value=True)
        submitted = st.form_submit_button("Analyze Transaction", use_container_width=True)

        if submitted:
            txn_id = f"TXN-{random.randint(10000, 99999)}"
            payload = {
                "transaction_id": txn_id,
                "amount": float(amount),
                "hour": int(hour),
                "tx_count_last_hour": int(tx_count),
                "is_new_location": bool(new_loc),
            }
            result = call_score_api(payload)
            if result:
                result["merchant"] = m_name
                result["amount"] = amount
                result["hour"] = hour
                result["is_new_location"] = new_loc
                st.session_state.history.insert(0, result)
                st.rerun()

    if st.button("Clear Feed", use_container_width=True):
        st.session_state.history = []
        st.session_state.decisions = {}
        st.rerun()

# Top KPIs
history = st.session_state.history
total = len(history)
high_cnt = sum(1 for x in history if x.get("risk_level") == "High")
med_cnt = sum(1 for x in history if x.get("risk_level") == "Medium")
low_cnt = sum(1 for x in history if x.get("risk_level") == "Low")

c1, c2, c3, c4 = st.columns(4)
c1.markdown(f"<div class='metric-card'><div style='color:#94a3b8'>Total Screened</div><h2 style='margin:0'>{total}</h2></div>", unsafe_allow_html=True)
c2.markdown(f"<div class='metric-card'><div style='color:#fca5a5'>Blocked (High)</div><h2 style='margin:0;color:#f87171'>{high_cnt}</h2></div>", unsafe_allow_html=True)
c3.markdown(f"<div class='metric-card'><div style='color:#fde68a'>In Review (Med)</div><h2 style='margin:0;color:#fbbf24'>{med_cnt}</h2></div>", unsafe_allow_html=True)
c4.markdown(f"<div class='metric-card'><div style='color:#6ee7b7'>Allowed (Low)</div><h2 style='margin:0;color:#34d399'>{low_cnt}</h2></div>", unsafe_allow_html=True)

st.write("")

# Main Layout
left_col, right_col = st.columns([1.45, 1])

with left_col:
    st.subheader("📡 Live Transaction Feed & Analyst Actions")
    if not history:
        st.info("Sidebar se **Simulate Live Traffic (5 Txns)** button dabao live demo dekhne ke liye.")
    else:
        for item in history[:8]:
            tid = item["transaction_id"]
            score = item.get("risk_score", 0)
            level = item.get("risk_level", "Low")
            action, badge_cls = get_action_label(level)
            ml_info = item.get("ml_anomaly", {})
            is_anom = ml_info.get("is_anomaly", False)
            anom_score = ml_info.get("anomaly_score", 0.0)
            reasons = item.get("reasons", [])

            # Approximate visual split between Rules vs ML
            ml_weight = 25 if is_anom else 0
            rule_weight = max(0, score - ml_weight)
            decision = st.session_state.decisions.get(tid)

            with st.container():
                st.markdown(
                    f"""
                    <div class='txn-card'>
                        <div style='display:flex;justify-content:space-between;align-items:center;'>
                            <div>
                                <strong style='font-size:1.05rem'>{item.get('merchant', 'Merchant')}</strong>
                                <span style='color:#94a3b8;font-size:0.85rem'> • {tid}</span>
                            </div>
                            <span class='{badge_cls}'>{action} • {score}/100</span>
                        </div>
                        <div style='color:#cbd5e1;font-size:0.9rem;margin-top:6px'>
                            INR {item.get('amount', 0):,.2f} &nbsp;|&nbsp; Hour: {item.get('hour', 0)}:00 &nbsp;|&nbsp;
                            ML Anomaly: <strong>{'YES' if is_anom else 'NO'}</strong> ({anom_score})
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                # Progress Bar + Reasons
                st.progress(min(max(int(score), 0), 100), text=f"Risk Breakdown → Rules: {rule_weight}% | ML Boost: {ml_weight}%")
                if reasons:
                    st.caption("Reasons: " + " • ".join(reasons))

                # Human-in-the-Loop Buttons
                b1, b2, b3 = st.columns([1, 1, 2])
                if b1.button("✅ Approve", key=f"app_{tid}", use_container_width=True):
                    st.session_state.decisions[tid] = "Approved by Analyst"
                    st.rerun()
                if b2.button("🚫 Confirm Fraud", key=f"blk_{tid}", use_container_width=True):
                    st.session_state.decisions[tid] = "Confirmed Fraud"
                    st.rerun()
                if decision:
                    b3.success(f"Status: {decision}")

with right_col:
    st.subheader("📊 Risk Distribution")
    if history:
        df = pd.DataFrame(history)
        counts = df["risk_level"].value_counts().reindex(["Low", "Medium", "High"], fill_value=0)
        st.bar_chart(counts)

        st.subheader("🗂️ Recent Audit Log Preview")
        show_cols = [c for c in ["transaction_id", "merchant", "amount", "risk_score", "risk_level"] if c in df.columns]
        st.dataframe(df[show_cols], use_container_width=True, hide_index=True)
    else:
        st.caption("Transactions aane ke baad yahan live risk chart dikhega.")