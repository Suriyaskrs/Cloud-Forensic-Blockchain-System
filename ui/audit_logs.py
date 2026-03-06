"""
Audit Logs Page — forensic transparency, chronological action log
"""
import streamlit as st
import pandas as pd
from utils.logger import get_audit_logs, clear_audit_logs


LEVEL_COLORS = {
    "INFO": "#42a5f5",
    "WARNING": "#ff9800",
    "CRITICAL": "#ef5350",
    "ERROR": "#ef5350",
}

LEVEL_ICONS = {
    "INFO": "ℹ️",
    "WARNING": "⚠️",
    "CRITICAL": "🔴",
    "ERROR": "❌",
}


def render():
    st.markdown("## 📜 Audit Logs")
    st.markdown("Chronological forensic action trail — all system events and investigator actions.")
    st.divider()

    logs = get_audit_logs()

    if not logs:
        st.info("No audit log entries yet. Audit trail will populate as you use the system.")
        return

    # ── Filters ───────────────────────────────────────────────────────────────
    col1, col2 = st.columns(2)
    with col1:
        level_filter = st.multiselect(
            "Filter by Level",
            ["INFO", "WARNING", "CRITICAL", "ERROR"],
            default=["INFO", "WARNING", "CRITICAL", "ERROR"]
        )
    with col2:
        search_term = st.text_input("🔍 Search actions/details", placeholder="e.g. BLOCK_ADDED, tampered...")

    # ── Apply Filters ─────────────────────────────────────────────────────────
    filtered = [l for l in logs if l.get("level", "INFO") in level_filter]
    if search_term:
        term = search_term.lower()
        filtered = [
            l for l in filtered
            if term in l.get("action", "").lower() or term in l.get("details", "").lower()
        ]

    st.markdown(f"**Showing {len(filtered)} of {len(logs)} entries**")

    # ── Summary Metrics ───────────────────────────────────────────────────────
    level_counts = {}
    for l in logs:
        level = l.get("level", "INFO")
        level_counts[level] = level_counts.get(level, 0) + 1

    cols = st.columns(4)
    for i, (level, icon) in enumerate(LEVEL_ICONS.items()):
        cols[i].metric(f"{icon} {level}", level_counts.get(level, 0))

    st.divider()

    # ── Log Viewer ────────────────────────────────────────────────────────────
    view_mode = st.radio("Display Mode", ["Timeline View", "Table View"], horizontal=True)

    if view_mode == "Table View":
        rows = []
        for log in reversed(filtered):
            rows.append({
                "Timestamp": log.get("timestamp", "")[:19],
                "Level": log.get("level", "INFO"),
                "Actor": log.get("actor", "system"),
                "Action": log.get("action", ""),
                "Details": log.get("details", "")[:80] + ("..." if len(log.get("details", "")) > 80 else ""),
            })
        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        for log in reversed(filtered[-50:]):
            level = log.get("level", "INFO")
            color = LEVEL_COLORS.get(level, "#42a5f5")
            icon = LEVEL_ICONS.get(level, "ℹ️")
            ts = log.get("timestamp", "")[:19]
            actor = log.get("actor", "system")
            action = log.get("action", "")
            details = log.get("details", "")

            st.markdown(f"""
            <div style="
                border-left: 3px solid {color};
                background: #1a1a2e;
                border-radius: 6px;
                padding: 10px 14px;
                margin-bottom: 6px;
                font-size: 0.85rem;
            ">
                <span style="color:{color};font-weight:600">{icon} {action}</span>
                <span style="color:#546e7a;margin-left:12px">{ts}</span>
                <span style="color:#78909c;margin-left:12px">👤 {actor}</span>
                <div style="color:#90a4ae;margin-top:4px">{details}</div>
            </div>
            """, unsafe_allow_html=True)

    # ── Danger Zone ───────────────────────────────────────────────────────────
    st.divider()
    with st.expander("⚠️ Admin Actions"):
        st.warning("Clearing audit logs removes forensic transparency. Use only for testing.")
        if st.button("🗑️ Clear Audit Logs (Testing Only)", type="secondary"):
            clear_audit_logs()
            st.success("Audit logs cleared.")
            st.rerun()
