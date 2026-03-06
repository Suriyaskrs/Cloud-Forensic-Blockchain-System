"""
Verify Evidence Page — verify forensic evidence integrity + tamper simulation demo
"""
import streamlit as st
import json
import copy
import hashlib

from api.evidence_api import verify_by_hash, verify_from_text, get_all_evidence
from evidence.hashing_service import hash_evidence
from blockchain.ledger_manager import get_ledger
from utils.helpers import truncate_hash


def _render_result(result: dict):
    """Render verification result as a visual card."""
    tampered = result.get("tampered", True)
    msg = result.get("message", "")
    hash_match = result.get("hash_match", False)
    found_chain = result.get("found_on_chain", False)
    found_storage = result.get("found_in_storage", False)

    if not tampered:
        st.markdown("""
        <div style="background:linear-gradient(135deg,#1b5e20,#2e7d32);border-radius:12px;padding:24px;text-align:center;border:1px solid #4caf50;">
            <div style="font-size:3rem">🟢</div>
            <div style="font-size:1.4rem;font-weight:700;color:#a5d6a7;margin-top:8px">Evidence Verified</div>
            <div style="color:#c8e6c9;margin-top:4px">Hashes Match — Blockchain Record Found</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,#b71c1c,#c62828);border-radius:12px;padding:24px;text-align:center;border:1px solid #ef5350;">
            <div style="font-size:3rem">🔴</div>
            <div style="font-size:1.4rem;font-weight:700;color:#ffcdd2;margin-top:8px">{'Evidence Tampered' if not hash_match else 'Verification Failed'}</div>
            <div style="color:#ef9a9a;margin-top:4px">{msg}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("### 🔍 Verification Details")
    col1, col2, col3 = st.columns(3)
    col1.metric("Off-Chain Storage", "✅ Found" if found_storage else "❌ Not Found")
    col2.metric("Hash Integrity", "✅ Match" if hash_match else "❌ Mismatch")
    col3.metric("Blockchain Record", "✅ On-Chain" if found_chain else "❌ Missing")

    if result.get("chain_block_index") is not None:
        st.info(f"📦 Blockchain Block Index: **{result['chain_block_index']}** | Incident Type: **{result.get('incident_type', 'N/A')}**")


def _render_tamper_demo():
    """
    Tamper Simulation Tab — lets user pick real evidence, modify a field,
    then shows side-by-side hash comparison and tamper detection result.
    """
    st.markdown("### 🧪 How Tamper Detection Works")
    st.markdown(
        "This demo lets you **modify a real evidence field**, then shows how the "
        "SHA-256 hash changes and how the system detects the tampering against the blockchain record."
    )

    st.info(
        "💡 **What happens under the hood:** When evidence is first created, its SHA-256 hash is "
        "computed and locked on the blockchain. If anyone changes even a single character in the "
        "evidence, the hash completely changes — and it no longer matches the on-chain record.",
        icon=None,
    )
    st.divider()

    all_ev = get_all_evidence()
    registered_ev = [
        e for e in all_ev
        if e.get("registered_on_chain") or _is_on_chain(e.get("evidence_hash", ""))
    ]

    if not registered_ev:
        st.warning(
            "⚠️ No blockchain-registered evidence found. "
            "Go to **Simulate Logs** → generate an incident → then go to **Incidents** → Register on Chain first."
        )
        return

    # ── Step 1: Select evidence ───────────────────────────────────────────────
    st.markdown("#### Step 1 — Select Registered Evidence")
    ev_options = {
        f"{e['incident_type']} — {e['evidence_id']}": e
        for e in registered_ev
    }
    selected_label = st.selectbox(
        "Choose evidence to tamper with",
        list(ev_options.keys()),
        key="tamper_select"
    )
    original_ev = ev_options[selected_label]

    # Show original
    with st.expander("📂 Original Evidence (as stored on-chain)", expanded=True):
        # Only show the hashable fields clearly
        hashable_fields = {
            k: original_ev.get(k, "")
            for k in ["evidence_id", "incident_type", "user_id", "timestamp", "description", "details", "case_id"]
        }
        st.json(hashable_fields)

    original_hash = original_ev.get("evidence_hash", "")
    st.markdown(f"**Original SHA-256 Hash (stored on blockchain):**")
    st.code(original_hash, language=None)

    st.divider()

    # ── Step 2: Choose what to tamper ─────────────────────────────────────────
    st.markdown("#### Step 2 — Modify the Evidence")
    st.markdown("Pick a field to change. Even a tiny edit will produce a completely different hash.")

    tamper_field = st.selectbox(
        "Field to tamper with",
        ["description", "user_id", "incident_type", "timestamp", "case_id"],
        key="tamper_field"
    )

    current_value = str(original_ev.get(tamper_field, ""))
    st.markdown(f"**Current value of `{tamper_field}`:**")
    st.code(current_value, language=None)

    tampered_value = st.text_input(
        f"✏️ Enter new (tampered) value for `{tamper_field}`",
        value=current_value + " [MODIFIED]",
        key="tamper_value"
    )

    st.divider()

    # ── Step 3: Run detection ─────────────────────────────────────────────────
    st.markdown("#### Step 3 — Run Tamper Detection")

    if st.button("🔬 Simulate Tampering & Detect", type="primary", use_container_width=True, key="tamper_run_btn"):

        # Build tampered evidence (in memory only — never written to disk)
        tampered_ev = copy.deepcopy(original_ev)
        tampered_ev[tamper_field] = tampered_value

        # Recompute hash on tampered version
        tampered_hashable = {
            k: tampered_ev.get(k, "")
            for k in ["evidence_id", "incident_type", "user_id", "timestamp", "description", "details", "case_id"]
        }
        tampered_hash = hash_evidence(tampered_hashable)

        # Check blockchain for original hash
        ledger = get_ledger()
        block = ledger.get_block_by_evidence_hash(original_hash)
        on_chain_hash = block.evidence_hash if block else None

        hash_match = tampered_hash == original_hash
        on_chain = on_chain_hash == original_hash

        # ── Results display ───────────────────────────────────────────────────
        st.markdown("---")
        st.markdown("## 🔬 Tamper Detection Results")

        # Big verdict banner
        if not hash_match:
            st.markdown("""
            <div style="
                background: linear-gradient(135deg, #b71c1c, #c62828);
                border: 2px solid #ef5350;
                border-radius: 14px;
                padding: 28px;
                text-align: center;
                margin-bottom: 20px;
            ">
                <div style="font-size: 3.5rem">🚨</div>
                <div style="font-size: 1.6rem; font-weight: 800; color: #ffcdd2; margin-top: 8px">
                    TAMPERING DETECTED
                </div>
                <div style="color: #ef9a9a; margin-top: 6px; font-size: 0.95rem">
                    Evidence hash does not match the blockchain record
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.success("No change detected — the value you entered is identical to the original.")

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Side-by-side hash comparison ──────────────────────────────────────
        st.markdown("### 🔑 Hash Comparison")
        col_orig, col_tamp = st.columns(2)

        with col_orig:
            st.markdown("""
            <div style="background:#1b5e20;border-radius:10px;padding:16px;border:1px solid #4caf50;">
                <div style="color:#a5d6a7;font-weight:700;font-size:0.9rem;margin-bottom:8px">
                    ✅ ORIGINAL HASH (On Blockchain)
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.code(original_hash, language=None)

        with col_tamp:
            st.markdown("""
            <div style="background:#b71c1c;border-radius:10px;padding:16px;border:1px solid #ef5350;">
                <div style="color:#ffcdd2;font-weight:700;font-size:0.9rem;margin-bottom:8px">
                    🔴 TAMPERED HASH (Recomputed)
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.code(tampered_hash, language=None)

        # Show character-level diff of the two hashes
        st.markdown("### 🔎 Character-by-Character Hash Diff")
        _render_hash_diff(original_hash, tampered_hash)

        # ── Field comparison ──────────────────────────────────────────────────
        st.markdown("### 📝 What Changed in the Evidence")
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            st.markdown(f"**Original `{tamper_field}`:**")
            st.markdown(
                f'<div style="background:#1b5e20;padding:10px;border-radius:8px;color:#c8e6c9;font-family:monospace;word-break:break-all">{current_value}</div>',
                unsafe_allow_html=True
            )
        with col_f2:
            st.markdown(f"**Tampered `{tamper_field}`:**")
            st.markdown(
                f'<div style="background:#b71c1c;padding:10px;border-radius:8px;color:#ffcdd2;font-family:monospace;word-break:break-all">{tampered_value}</div>',
                unsafe_allow_html=True
            )

        # ── Blockchain cross-check ────────────────────────────────────────────
        st.markdown("### ⛓️ Blockchain Cross-Check")
        if block:
            st.markdown(f"""
            <div style="background:#161b22;border:1px solid #21262d;border-radius:10px;padding:16px;font-size:0.85rem;color:#c9d1d9">
                <div>📦 <b>Block found on chain:</b> Index #{block.index}</div>
                <div style="margin-top:6px">🔒 <b>Hash stored on blockchain:</b>
                    <code style="color:#79c0ff">{on_chain_hash}</code>
                </div>
                <div style="margin-top:6px">🔴 <b>Recomputed hash from tampered evidence:</b>
                    <code style="color:#f85149">{tampered_hash}</code>
                </div>
                <div style="margin-top:10px;color:#f85149;font-weight:700">
                    ❌ Hashes do NOT match — tampering confirmed.
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.warning("Evidence hash not found on blockchain.")

        # ── Explanation ───────────────────────────────────────────────────────
        st.markdown("---")
        st.markdown("### 💡 Why This Proves Tamper Detection Works")
        st.markdown(f"""
        You changed **one field** (`{tamper_field}`) from:

        > `{current_value}`

        to:

        > `{tampered_value}`

        SHA-256 is a **deterministic, one-way cryptographic function**. Even changing a single
        character produces a completely different 64-character hash. The original hash was
        computed at the moment of evidence collection and permanently locked on the blockchain.

        No matter how small the change — a space, a letter, a digit — the recomputed hash
        will never match the on-chain record. **This is why blockchain-anchored hashing
        provides cryptographic proof of evidence integrity.**
        """)


def _render_hash_diff(hash_a: str, hash_b: str):
    """Render a visual character-level diff between two hashes."""
    if len(hash_a) != len(hash_b):
        st.code(f"Original : {hash_a}\nTampered : {hash_b}", language=None)
        return

    diff_count = sum(1 for a, b in zip(hash_a, hash_b) if a != b)

    # Build colored HTML for the diff
    orig_html = ""
    tamp_html = ""
    for a, b in zip(hash_a, hash_b):
        if a == b:
            orig_html += f'<span style="color:#6e7681">{a}</span>'
            tamp_html += f'<span style="color:#6e7681">{b}</span>'
        else:
            orig_html += f'<span style="background:#1b5e20;color:#a5d6a7;font-weight:700">{a}</span>'
            tamp_html += f'<span style="background:#b71c1c;color:#ffcdd2;font-weight:700">{b}</span>'

    st.markdown(f"""
    <div style="background:#0d1117;border:1px solid #21262d;border-radius:10px;padding:16px;font-family:monospace;font-size:0.8rem;line-height:2;">
        <div style="color:#6e7681;margin-bottom:4px;font-size:0.75rem">ORIGINAL &nbsp;→</div>
        <div style="word-break:break-all;letter-spacing:1px">{orig_html}</div>
        <div style="color:#6e7681;margin-top:12px;margin-bottom:4px;font-size:0.75rem">TAMPERED →</div>
        <div style="word-break:break-all;letter-spacing:1px">{tamp_html}</div>
    </div>
    <div style="color:#8b949e;font-size:0.78rem;margin-top:8px">
        🔴 <b>{diff_count} out of 64 characters changed</b> — highlighted above
    </div>
    """, unsafe_allow_html=True)


def _is_on_chain(evidence_hash: str) -> bool:
    """Check if an evidence hash exists on the blockchain."""
    if not evidence_hash:
        return False
    ledger = get_ledger()
    return ledger.get_block_by_evidence_hash(evidence_hash) is not None


def render():
    st.markdown("## 🔍 Evidence Verification")
    st.markdown("Verify the integrity of forensic evidence against the blockchain record.")
    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs([
        "🔑 Verify by Hash",
        "📄 Verify from JSON",
        "📋 Verify from Evidence List",
        "🧪 Tamper Simulation"
    ])

    # ── Tab 1: By Hash ────────────────────────────────────────────────────────
    with tab1:
        st.markdown("**Enter the SHA-256 hash of the evidence to verify:**")
        hash_input = st.text_input(
            "Evidence Hash",
            placeholder="e.g. a3f9b2c1d4e8...",
            label_visibility="collapsed"
        )
        actor_1 = st.text_input("Investigator ID", value="investigator_01", key="actor_1")

        if st.button("🔍 Verify by Hash", type="primary", key="verify_hash_btn", use_container_width=True):
            if not hash_input.strip():
                st.warning("Please enter an evidence hash.")
            else:
                with st.spinner("Verifying evidence..."):
                    result = verify_by_hash(hash_input.strip(), actor=actor_1)
                _render_result(result)

    # ── Tab 2: From JSON Text ─────────────────────────────────────────────────
    with tab2:
        st.markdown("**Paste evidence JSON to verify (e.g. from exported evidence file):**")
        json_input = st.text_area(
            "Evidence JSON",
            height=250,
            placeholder='{"evidence_id": "EVD-...", "incident_type": "...", ...}',
            label_visibility="collapsed"
        )
        actor_2 = st.text_input("Investigator ID", value="investigator_01", key="actor_2")

        if st.button("🔍 Verify from JSON", type="primary", key="verify_json_btn", use_container_width=True):
            if not json_input.strip():
                st.warning("Please paste evidence JSON.")
            else:
                with st.spinner("Verifying evidence..."):
                    result = verify_from_text(json_input.strip(), actor=actor_2)
                _render_result(result)

    # ── Tab 3: From Evidence List ─────────────────────────────────────────────
    with tab3:
        st.markdown("**Select evidence from the off-chain store:**")
        all_ev = get_all_evidence()
        if not all_ev:
            st.info("No evidence stored yet.")
        else:
            ev_options = {
                f"{e['incident_type']} — {e['evidence_id']}": e
                for e in all_ev
            }
            selected_label = st.selectbox("Select Evidence", list(ev_options.keys()))
            actor_3 = st.text_input("Investigator ID", value="investigator_01", key="actor_3")

            selected_ev = ev_options[selected_label]

            with st.expander("📂 View Evidence Details"):
                st.json(selected_ev)

            if st.button("🔍 Verify Selected Evidence", type="primary", key="verify_sel_btn", use_container_width=True):
                ev_hash = selected_ev.get("evidence_hash", "")
                if not ev_hash:
                    st.error("Selected evidence has no hash.")
                else:
                    with st.spinner("Verifying..."):
                        result = verify_by_hash(ev_hash, actor=actor_3)
                    _render_result(result)

    # ── Tab 4: Tamper Simulation ──────────────────────────────────────────────
    with tab4:
        _render_tamper_demo()
