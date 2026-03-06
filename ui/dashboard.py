"""
Dashboard Page — system overview with metrics, charts, recent incidents
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

from services.incident_service import get_all_incidents, incident_count
from evidence.evidence_storage import evidence_count
from blockchain.ledger_manager import get_ledger
from utils.logger import get_audit_logs
from logs.log_simulator import generate_logs  # just for total count via session


def render():
    st.markdown("""
    <style>
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid #0f3460;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        color: white;
    }
    .metric-value { font-size: 2.5rem; font-weight: 700; color: #4fc3f7; }
    .metric-label { font-size: 0.9rem; color: #90a4ae; margin-top: 4px; }
    .incident-badge-UNAUTHORIZED_LOGIN { color: #ef5350; }
    .incident-badge-PATIENT_RECORD_ACCESS { color: #ff9800; }
    .section-header {
        font-size: 1.1rem;
        font-weight: 600;
        color: #4fc3f7;
        border-bottom: 1px solid #0f3460;
        padding-bottom: 6px;
        margin-bottom: 12px;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("## 🛡️ Forensic Evidence System — Dashboard")
    st.markdown("*Hospital Cloud Security Monitoring*")
    st.divider()

    # ── Metric Cards ─────────────────────────────────────────────────────────
    total_logs = st.session_state.get("total_logs_generated", 0)
    incidents = get_all_incidents()
    evidence_cnt = evidence_count()
    ledger = get_ledger()
    chain_len = ledger.length()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{total_logs}</div>
            <div class="metric-label">📋 Total Logs Generated</div>
        </div>""", unsafe_allow_html=True)

    with col2:
        color = "#ef5350" if len(incidents) > 0 else "#4fc3f7"
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color:{color}">{len(incidents)}</div>
            <div class="metric-label">🚨 Incidents Detected</div>
        </div>""", unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color:#66bb6a">{evidence_cnt}</div>
            <div class="metric-label">🔒 Evidence Entries</div>
        </div>""", unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color:#ab47bc">{chain_len}</div>
            <div class="metric-label">⛓️ Blockchain Blocks</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Incident Alert Banner ─────────────────────────────────────────────────
    unregistered = [i for i in incidents if not i.get("registered_on_chain")]
    if unregistered:
        st.error(f"🔴 **{len(unregistered)} unregistered incident(s) pending blockchain registration**")

    # ── Charts ────────────────────────────────────────────────────────────────
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown('<div class="section-header">📊 Incident Type Distribution</div>', unsafe_allow_html=True)
        if incidents:
            type_counts = {}
            for inc in incidents:
                t = inc.get("incident_type", "UNKNOWN")
                type_counts[t] = type_counts.get(t, 0) + 1
            df_types = pd.DataFrame(list(type_counts.items()), columns=["Incident Type", "Count"])
            fig = px.bar(
                df_types, x="Incident Type", y="Count",
                color="Incident Type",
                color_discrete_sequence=["#ef5350", "#ff9800", "#42a5f5", "#ab47bc", "#26a69a"],
                template="plotly_dark",
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False, height=280, margin=dict(t=10, b=10, l=10, r=10),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No incidents recorded yet. Simulate logs to begin.")

    with col_right:
        st.markdown('<div class="section-header">⛓️ Blockchain Growth</div>', unsafe_allow_html=True)
        blocks = ledger.to_list()
        if len(blocks) > 1:
            chain_data = [
                {"Block": b["index"], "Timestamp": b["timestamp"][:19]}
                for b in blocks
            ]
            df_chain = pd.DataFrame(chain_data)
            df_chain["Block"] = df_chain["Block"].astype(int)
            fig2 = px.line(
                df_chain, x="Timestamp", y="Block",
                markers=True, template="plotly_dark",
                color_discrete_sequence=["#ab47bc"],
            )
            fig2.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                height=280, margin=dict(t=10, b=10, l=10, r=10),
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No blockchain blocks yet.")

    # ── Recent Incidents Table ─────────────────────────────────────────────────
    st.markdown('<div class="section-header">🕵️ Recent Incidents</div>', unsafe_allow_html=True)
    if incidents:
        display = []
        for inc in reversed(incidents[-10:]):
            h = inc.get("evidence_hash", "")
            display.append({
                "Timestamp": inc.get("timestamp", "")[:19],
                "Incident Type": inc.get("incident_type", ""),
                "User": inc.get("user_id", ""),
                "Evidence Hash": h[:20] + "..." if h and len(h) > 20 else h,
                "Status": "✅ On-Chain" if inc.get("registered_on_chain") else "⏳ Pending",
            })
        st.dataframe(pd.DataFrame(display), use_container_width=True, hide_index=True)
    else:
        st.info("No incidents yet. Navigate to **Simulate Logs** to begin.")

    # ── Chain Integrity Status ────────────────────────────────────────────────
    st.markdown('<div class="section-header">🔗 Chain Integrity Status</div>', unsafe_allow_html=True)
    from services.blockchain_service import verify_chain_integrity
    valid, issues = verify_chain_integrity()
    if valid:
        st.success(f"✅ Blockchain integrity verified — {chain_len} blocks, no tampering detected.")
    else:
        st.error("🔴 Chain integrity compromised!")
        for issue in issues:
            st.warning(issue)
