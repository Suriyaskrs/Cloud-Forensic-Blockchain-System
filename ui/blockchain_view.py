"""
Blockchain Ledger Page — visual chain of blocks
"""
import streamlit as st
import pandas as pd

from blockchain.ledger_manager import get_ledger
from services.blockchain_service import verify_chain_integrity


INCIDENT_COLORS = {
    "UNAUTHORIZED_LOGIN": "#ef5350",
    "PATIENT_RECORD_ACCESS": "#ff9800",
    "RECORD_MODIFICATION": "#42a5f5",
    "PRIVILEGE_ESCALATION": "#ab47bc",
    "LOG_DELETION": "#26a69a",
    "GENESIS": "#546e7a",
}


def render():
    st.markdown("## ⛓️ Blockchain Ledger")
    st.markdown("Immutable forensic evidence ledger — append-only, tamper-proof.")
    st.divider()

    ledger = get_ledger()
    blocks = ledger.to_list()

    # ── Chain Integrity Check ────────────────────────────────────────────────
    valid, issues = verify_chain_integrity()
    if valid:
        st.success(f"✅ Chain integrity verified — {len(blocks)} blocks, no tampering detected.")
    else:
        st.error("🔴 Chain integrity compromised!")
        for issue in issues:
            st.warning(f"⚠️ {issue}")

    st.divider()

    # ── Stats ─────────────────────────────────────────────────────────────────
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Blocks", len(blocks))
    forensic_blocks = [b for b in blocks if b.get("incident_type") != "GENESIS"]
    col2.metric("Forensic Evidence Blocks", len(forensic_blocks))
    consensuses = list(set(b.get("consensus_mechanism", "") for b in forensic_blocks))
    col3.metric("Consensus Mechanisms Used", len(consensuses))

    st.divider()

    # ── Block Table View ──────────────────────────────────────────────────────
    view_mode = st.radio("View Mode", ["Card View", "Table View"], horizontal=True)

    if view_mode == "Table View":
        rows = []
        for b in blocks:
            h = b.get("evidence_hash", "")
            ph = b.get("previous_hash", "")
            bh = b.get("block_hash", "")
            rows.append({
                "Index": b["index"],
                "Timestamp": b["timestamp"][:19],
                "Incident Type": b["incident_type"],
                "Evidence Hash": h[:20] + "..." if h else "",
                "Previous Hash": ph[:20] + "..." if ph else "",
                "Block Hash": bh[:20] + "..." if bh else "",
                "Consensus": b.get("consensus_mechanism", ""),
                "Validators": len(b.get("validators", [])),
            })
        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True, hide_index=True)

    else:
        # Card View — visual chain
        st.markdown("### 🔗 Block Chain")

        for idx, b in enumerate(blocks):
            inc_type = b.get("incident_type", "UNKNOWN")
            color = INCIDENT_COLORS.get(inc_type, "#37474f")
            ev_hash = b.get("evidence_hash", "")
            prev_hash = b.get("previous_hash", "")
            block_hash = b.get("block_hash", "")
            validators = b.get("validators", [])
            consensus = b.get("consensus_mechanism", "N/A")

            st.markdown(f"""
            <div style="
                border-left: 4px solid {color};
                background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
                border-radius: 10px;
                padding: 16px 20px;
                margin-bottom: 4px;
            ">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
                    <span style="font-size:1.1rem;font-weight:700;color:{color}">
                        {'🧱 GENESIS' if inc_type == 'GENESIS' else f'🔒 Block #{b["index"]}'}
                    </span>
                    <span style="background:{color};color:white;padding:3px 10px;border-radius:12px;font-size:0.75rem;">
                        {inc_type}
                    </span>
                </div>
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:0.82rem;color:#b0bec5;">
                    <div><b style="color:#78909c">Timestamp:</b> {b['timestamp'][:19]}</div>
                    <div><b style="color:#78909c">Consensus:</b> {consensus}</div>
                    <div><b style="color:#78909c">Validators:</b> {', '.join(validators[:2])}{'...' if len(validators) > 2 else ''}</div>
                    <div><b style="color:#78909c">Evidence ID:</b> {b.get('evidence_id', 'N/A')}</div>
                </div>
                <div style="margin-top:10px;font-size:0.78rem;color:#546e7a;">
                    <div><b style="color:#78909c">Evidence Hash:</b> <code style="color:#80cbc4">{ev_hash}</code></div>
                    <div style="margin-top:4px"><b style="color:#78909c">Prev Hash:</b> <code style="color:#9e9e9e">{prev_hash[:32]}...</code></div>
                    <div style="margin-top:4px"><b style="color:#78909c">Block Hash:</b> <code style="color:#ce93d8">{block_hash[:32]}...</code></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Chain connector arrow (not after last)
            if idx < len(blocks) - 1:
                st.markdown(
                    '<div style="text-align:center;color:#546e7a;font-size:1.3rem;margin:2px 0;">↓</div>',
                    unsafe_allow_html=True
                )
