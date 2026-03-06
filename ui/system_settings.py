"""
System Settings Page — view config, system status, reset options
"""
import streamlit as st
import os
import json

from config.system_config import (
    CONSENSUS_OPTIONS, DEFAULT_CONSENSUS,
    POA_VALIDATORS, RAFT_NODES, PBFT_NODES,
    INCIDENT_TYPES, EVIDENCE_STORE_DIR, BLOCKCHAIN_FILE,
    FAILED_LOGIN_THRESHOLD,
)
from evidence.evidence_storage import evidence_count
from blockchain.ledger_manager import get_ledger, reset_ledger
from services.incident_service import incident_count, clear_incidents
from utils.logger import clear_audit_logs


def render():
    st.markdown("## ⚙️ System Settings")
    st.markdown("System configuration, status, and administrative controls.")
    st.divider()

    # ── System Status ─────────────────────────────────────────────────────────
    st.markdown("### 📊 System Status")

    col1, col2 = st.columns(2)
    with col1:
        ledger = get_ledger()
        st.markdown(f"- **Blockchain Blocks:** {ledger.length()}")
        st.markdown(f"- **Evidence Records:** {evidence_count()}")
        st.markdown(f"- **Incidents:** {incident_count()}")
        st.markdown(f"- **Failed Login Threshold:** {FAILED_LOGIN_THRESHOLD} attempts")

    with col2:
        st.markdown(f"- **Evidence Store Path:** `{EVIDENCE_STORE_DIR}`")
        st.markdown(f"- **Blockchain File:** `{BLOCKCHAIN_FILE}`")
        ev_exists = os.path.exists(EVIDENCE_STORE_DIR)
        bc_exists = os.path.exists(BLOCKCHAIN_FILE)
        st.markdown(f"- **Storage Status:** {'✅ Active' if ev_exists else '❌ Missing'}")
        st.markdown(f"- **Blockchain File:** {'✅ Active' if bc_exists else '❌ Not created yet'}")

    st.divider()

    # ── Consensus Mechanisms ──────────────────────────────────────────────────
    st.markdown("### 🔧 Consensus Mechanisms")

    tab1, tab2, tab3 = st.tabs(["Proof of Authority", "Raft Consensus", "PBFT"])

    with tab1:
        st.markdown("**Proof of Authority (PoA)** — Permissioned network with trusted validators.")
        st.markdown("Validators:")
        for v in POA_VALIDATORS:
            st.markdown(f"  - `{v}`")
        st.info("Majority of validators must approve each block.")

    with tab2:
        st.markdown("**Raft Consensus** — Leader-based enterprise consensus simulation.")
        st.markdown("Nodes:")
        for n in RAFT_NODES:
            st.markdown(f"  - `{n}`")
        st.info("Leader is elected randomly. Majority must commit.")

    with tab3:
        st.markdown("**PBFT** — Byzantine Fault Tolerant consensus.")
        st.markdown("Nodes:")
        for n in PBFT_NODES:
            st.markdown(f"  - `{n}`")
        st.info("Requires 2f+1 approvals where f = max faulty nodes.")

    st.divider()

    # ── Incident Types ─────────────────────────────────────────────────────────
    st.markdown("### 🚨 Supported Incident Types")
    for it in INCIDENT_TYPES:
        st.markdown(f"- `{it}`")

    st.divider()

    # ── Danger Zone ────────────────────────────────────────────────────────────
    st.markdown("### ⚠️ Administrative Reset (Testing Only)")
    st.error("These actions are irreversible and should only be used during development/testing.")

    col_a, col_b, col_c = st.columns(3)

    with col_a:
        if st.button("🗑️ Clear Incidents", type="secondary", use_container_width=True):
            clear_incidents()
            st.success("Incidents cleared.")

    with col_b:
        if st.button("🗑️ Clear Audit Logs", type="secondary", use_container_width=True):
            clear_audit_logs()
            st.success("Audit logs cleared.")

    with col_c:
        if st.button("🔄 Reset Blockchain", type="secondary", use_container_width=True):
            if os.path.exists(BLOCKCHAIN_FILE):
                os.remove(BLOCKCHAIN_FILE)
            reset_ledger()
            # Clear evidence store
            for f in os.listdir(EVIDENCE_STORE_DIR):
                if f.endswith(".json"):
                    os.remove(os.path.join(EVIDENCE_STORE_DIR, f))
            st.success("Blockchain and evidence store reset.")
            st.rerun()

    st.divider()
    st.markdown("### 📘 About")
    st.markdown("""
    **Blockchain-Assisted Cloud Forensic Evidence System**
    
    Designed for hospital cloud environments to ensure tamper-proof forensic evidence management.
    
    - Architecture: Modular, append-only, off-chain evidence storage with on-chain hash anchoring
    - Consensus: Pluggable (PoA, Raft, PBFT)
    - Hashing: SHA-256
    - Interface: Streamlit
    """)
