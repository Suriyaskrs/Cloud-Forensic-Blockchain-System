"""
Simulate Logs Page — generate logs, detect incidents, extract evidence
"""
import streamlit as st
import pandas as pd
import json

from config.system_config import INCIDENT_LABELS
from api.incident_api import run_incident_pipeline


INCIDENT_OPTIONS = {v: k for k, v in INCIDENT_LABELS.items()}


def render():
    st.markdown("## 📋 Log Simulation")
    st.markdown("Generate realistic hospital cloud system logs and automatically detect security incidents.")
    st.divider()

    col1, col2 = st.columns([2, 1])

    with col1:
        selected_label = st.selectbox(
            "🎯 Select Incident Type",
            list(INCIDENT_OPTIONS.keys()),
            help="Choose the type of security incident to simulate"
        )
        incident_type = INCIDENT_OPTIONS[selected_label]

    with col2:
        log_count = st.number_input(
            "📊 Number of Logs",
            min_value=4, max_value=50, value=5,
            help="Minimum 4 required for login threshold detection"
        )

    st.markdown("**ℹ️ Incident Descriptions:**")
    descriptions = {
        "UNAUTHORIZED_LOGIN": "Simulates multiple failed login attempts from suspicious IPs.",
        "PATIENT_RECORD_ACCESS": "Simulates unauthorized access to patient EHR records.",
        "RECORD_MODIFICATION": "Simulates suspicious modification of medical records.",
        "PRIVILEGE_ESCALATION": "Simulates staff account escalating to admin role.",
        "LOG_DELETION": "Simulates attempts to delete or overwrite audit logs.",
    }
    st.info(descriptions.get(incident_type, ""))

    st.divider()

    if st.button("⚡ Generate Logs & Detect Incident", type="primary", use_container_width=True):
        with st.spinner("Simulating cloud logs and running incident detection..."):
            result = run_incident_pipeline(incident_type, log_count)

        # Update session total log counter
        st.session_state["total_logs_generated"] = (
            st.session_state.get("total_logs_generated", 0) + len(result["logs"])
        )

        if result["success"]:
            st.success(f"✅ {result['message']}")
            st.session_state["last_evidence"] = result["evidence"]
        else:
            st.warning(f"⚠️ {result['message']}")

        # ── Show Generated Logs ────────────────────────────────────────────
        st.markdown("### 📋 Generated Logs")
        logs = result["logs"]
        log_rows = []
        for log in logs:
            log_rows.append({
                "Timestamp": log.get("timestamp", "")[:19],
                "User ID": log.get("user_id", ""),
                "Source IP": log.get("source_ip", ""),
                "Event Type": log.get("event_type", ""),
                "Status": log.get("status", ""),
                "Component": log.get("component", ""),
            })
        df_logs = pd.DataFrame(log_rows)
        st.dataframe(df_logs, use_container_width=True, hide_index=True)

        # ── Show Evidence if Detected ──────────────────────────────────────
        if result["success"] and result.get("evidence"):
            ev = result["evidence"]
            st.markdown("---")
            st.markdown("### 🔒 Evidence Extracted")

            badge_color = "#ef5350"
            st.markdown(
                f'<span style="background:{badge_color};color:white;padding:4px 10px;border-radius:6px;font-size:0.85rem">🚨 {ev["incident_type"]}</span>',
                unsafe_allow_html=True
            )
            st.markdown("<br>", unsafe_allow_html=True)

            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown(f"**Evidence ID:** `{ev['evidence_id']}`")
                st.markdown(f"**Case ID:** `{ev['case_id']}`")
                st.markdown(f"**User:** `{ev['user_id']}`")
                st.markdown(f"**Timestamp:** `{ev['timestamp'][:19]}`")
            with col_b:
                st.markdown(f"**Description:** {ev['description']}")
                h = ev.get("evidence_hash", "")
                st.markdown(f"**SHA-256 Hash:**")
                st.code(h, language=None)

            with st.expander("📂 Full Evidence Details (JSON)"):
                st.json(ev)

            st.info("💡 Go to **Incidents** page to register this evidence on the blockchain.")

    # ── Previously generated evidence shortcut ──────────────────────────────
    if st.session_state.get("last_evidence") and not st.session_state.get("_showing_sim"):
        with st.expander("🕐 Last Generated Evidence (from this session)"):
            st.json(st.session_state["last_evidence"])
