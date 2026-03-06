"""
Incidents Page — manage detected incidents and register on blockchain
"""
import streamlit as st
import pandas as pd
import json

from services.incident_service import get_all_incidents
from evidence.evidence_storage import get_evidence
from api.blockchain_api import register_on_chain
from config.system_config import CONSENSUS_OPTIONS, DEFAULT_CONSENSUS


def render():
    st.markdown("## 🚨 Incident Management")
    st.markdown("Review detected incidents, view evidence, and register on the blockchain.")
    st.divider()

    incidents = get_all_incidents()

    if not incidents:
        st.info("No incidents detected yet. Go to **Simulate Logs** to generate incidents.")
        return

    # ── Summary Stats ────────────────────────────────────────────────────────
    total = len(incidents)
    registered = sum(1 for i in incidents if i.get("registered_on_chain"))
    pending = total - registered

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Incidents", total)
    col2.metric("Registered on Chain", registered, delta=None)
    col3.metric("Pending Registration", pending, delta=f"-{pending}" if pending else None, delta_color="inverse")

    st.divider()

    # ── Consensus Selection ──────────────────────────────────────────────────
    consensus_choice = st.selectbox(
        "⚙️ Consensus Mechanism",
        CONSENSUS_OPTIONS,
        index=CONSENSUS_OPTIONS.index(DEFAULT_CONSENSUS),
        help="Select the consensus algorithm for blockchain registration"
    )
    investigator_id = st.text_input("🕵️ Investigator ID", value="investigator_01")

    st.divider()

    # ── Incident Table & Actions ──────────────────────────────────────────────
    st.markdown("### 📋 All Incidents")

    for i, inc in enumerate(reversed(incidents)):
        inc_id = inc.get("incident_id", "")
        inc_type = inc.get("incident_type", "")
        user = inc.get("user_id", "")
        ts = inc.get("timestamp", "")[:19]
        ev_hash = inc.get("evidence_hash", "")
        on_chain = inc.get("registered_on_chain", False)
        status = inc.get("status", "DETECTED")

        status_badge = "✅ Registered" if on_chain else "⏳ Pending"
        badge_color = "#2e7d32" if on_chain else "#e65100"

        with st.expander(
            f"{'✅' if on_chain else '🔴'} [{ts}] {inc_type} — {user} | {status_badge}",
            expanded=(not on_chain and i == 0)
        ):
            col_info, col_action = st.columns([3, 1])

            with col_info:
                st.markdown(f"**Incident ID:** `{inc_id}`")
                st.markdown(f"**Type:** `{inc_type}`")
                st.markdown(f"**User:** `{user}`")
                st.markdown(f"**Timestamp:** `{ts}`")
                st.markdown(f"**Case ID:** `{inc.get('case_id', '')}`")
                st.markdown(f"**Description:** {inc.get('description', '')}")
                if ev_hash:
                    st.markdown("**Evidence Hash (SHA-256):**")
                    st.code(ev_hash, language=None)

            with col_action:
                # View evidence
                ev_data = get_evidence(inc_id)
                if ev_data:
                    if st.button("📂 View Evidence", key=f"view_{inc_id}_{i}"):
                        st.session_state[f"show_ev_{inc_id}"] = not st.session_state.get(f"show_ev_{inc_id}", False)

                # Register on chain
                if not on_chain:
                    if st.button(
                        "⛓️ Register on Chain",
                        key=f"reg_{inc_id}_{i}",
                        type="primary",
                        help=f"Register using {consensus_choice}"
                    ):
                        with st.spinner("Running consensus and adding block..."):
                            result = register_on_chain(inc_id, consensus_choice, investigator_id)
                        if result["success"]:
                            st.success(result["message"])
                            st.rerun()
                        else:
                            st.error(result["message"])
                else:
                    st.markdown(
                        f'<div style="background:#1b5e20;padding:8px;border-radius:6px;color:#a5d6a7;font-size:0.8rem;text-align:center">✅ On Blockchain</div>',
                        unsafe_allow_html=True
                    )

            # Show evidence details
            if st.session_state.get(f"show_ev_{inc_id}"):
                if ev_data:
                    st.markdown("**📂 Full Evidence Record:**")
                    st.json(ev_data)
