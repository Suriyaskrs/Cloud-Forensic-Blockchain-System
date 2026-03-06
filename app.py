"""
app.py — Main Streamlit Entry Point
Blockchain-Assisted Cloud Forensic Evidence System
"""
import streamlit as st
import sys
import os

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CloudForensic Chain",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Dark sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1117 0%, #161b22 100%) !important;
    border-right: 1px solid #21262d;
}

[data-testid="stSidebar"] .stRadio label {
    color: #c9d1d9 !important;
}

/* Main background */
.main .block-container {
    background: #0d1117;
    padding-top: 1.5rem;
}

/* Metric cards */
[data-testid="metric-container"] {
    background: #161b22;
    border: 1px solid #21262d;
    border-radius: 10px;
    padding: 12px;
}

/* Tables */
[data-testid="stDataFrame"] {
    border: 1px solid #21262d;
    border-radius: 8px;
}

/* Buttons */
.stButton > button {
    border-radius: 8px;
    font-weight: 600;
    transition: all 0.2s ease;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #1f4e79, #2980b9);
    border: none;
    color: white;
}
.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #2980b9, #1f4e79);
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(41, 128, 185, 0.4);
}

/* Expanders */
[data-testid="stExpander"] {
    border: 1px solid #21262d;
    border-radius: 8px;
    background: #161b22;
}

/* Info/success/warning */
[data-testid="stAlert"] {
    border-radius: 8px;
}

/* Dividers */
hr {
    border-color: #21262d;
}

/* Code blocks */
code {
    background: #21262d !important;
    color: #79c0ff !important;
    border-radius: 4px;
    padding: 2px 6px;
}

/* Tabs */
[data-baseweb="tab-list"] {
    background: #161b22;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

# ── Import UI Modules ─────────────────────────────────────────────────────────
from ui import dashboard, simulate_logs, incidents, blockchain_view, verify_evidence, audit_logs, system_settings

# ── Session State Init ────────────────────────────────────────────────────────
if "total_logs_generated" not in st.session_state:
    st.session_state["total_logs_generated"] = 0

# ── Sidebar Navigation ────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:16px 0 8px 0;">
        <div style="font-size:2rem">🛡️</div>
        <div style="font-size:1rem;font-weight:700;color:#58a6ff;margin-top:4px">CloudForensic Chain</div>
        <div style="font-size:0.7rem;color:#6e7681;margin-top:2px">Hospital Cloud Security</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown('<div style="color:#6e7681;font-size:0.75rem;font-weight:600;letter-spacing:0.08em;margin-bottom:6px">NAVIGATION</div>', unsafe_allow_html=True)

    pages = {
        "🏠 Dashboard": "dashboard",
        "📋 Simulate Logs": "simulate_logs",
        "🚨 Incidents": "incidents",
        "⛓️ Blockchain Ledger": "blockchain_ledger",
        "🔍 Verify Evidence": "verify_evidence",
        "📜 Audit Logs": "audit_logs",
        "⚙️ System Settings": "system_settings",
    }

    selected_page = st.radio(
        "Navigation",
        list(pages.keys()),
        label_visibility="collapsed"
    )

    st.divider()

    # Quick stats in sidebar
    from services.incident_service import incident_count
    from evidence.evidence_storage import evidence_count
    from blockchain.ledger_manager import get_ledger

    ledger = get_ledger()
    st.markdown(f"""
    <div style="font-size:0.75rem;color:#6e7681">
        <div style="margin-bottom:4px">⛓️ Blocks: <b style="color:#c9d1d9">{ledger.length()}</b></div>
        <div style="margin-bottom:4px">🚨 Incidents: <b style="color:#c9d1d9">{incident_count()}</b></div>
        <div>🔒 Evidence: <b style="color:#c9d1d9">{evidence_count()}</b></div>
    </div>
    """, unsafe_allow_html=True)

# ── Page Router ────────────────────────────────────────────────────────────────
page_key = pages[selected_page]

if page_key == "dashboard":
    dashboard.render()
elif page_key == "simulate_logs":
    simulate_logs.render()
elif page_key == "incidents":
    incidents.render()
elif page_key == "blockchain_ledger":
    blockchain_view.render()
elif page_key == "verify_evidence":
    verify_evidence.render()
elif page_key == "audit_logs":
    audit_logs.render()
elif page_key == "system_settings":
    system_settings.render()
