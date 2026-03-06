"""
Verification Service — verifies forensic evidence integrity
"""
from typing import Tuple, Optional, Dict, Any

from blockchain.ledger_manager import get_ledger
from evidence.hashing_service import hash_evidence
from evidence.evidence_storage import get_evidence_by_hash, get_evidence
from utils.logger import log_action


def verify_evidence_by_hash(evidence_hash: str, actor: str = "investigator") -> Dict[str, Any]:
    """
    Full verification:
    1. Find evidence in off-chain storage
    2. Recompute hash
    3. Compare with blockchain record
    """
    result = {
        "evidence_hash_input": evidence_hash,
        "found_in_storage": False,
        "found_on_chain": False,
        "hash_match": False,
        "tampered": True,
        "chain_block_index": None,
        "incident_type": None,
        "message": "",
    }

    # Step 1: Find evidence in storage
    evidence_data = get_evidence_by_hash(evidence_hash)
    if not evidence_data:
        result["message"] = "Evidence not found in off-chain storage."
        log_action("VERIFICATION_FAILED", result["message"], actor=actor, level="WARNING")
        return result

    result["found_in_storage"] = True

    # Step 2: Recompute hash
    hashable = {
        k: evidence_data[k]
        for k in ["evidence_id", "incident_type", "user_id", "timestamp", "description", "details", "case_id"]
        if k in evidence_data
    }
    recomputed_hash = hash_evidence(hashable)

    # Step 3: Compare
    result["hash_match"] = recomputed_hash == evidence_hash

    # Step 4: Check blockchain
    ledger = get_ledger()
    block = ledger.get_block_by_evidence_hash(evidence_hash)
    if block:
        result["found_on_chain"] = True
        result["chain_block_index"] = block.index
        result["incident_type"] = block.incident_type

    if result["hash_match"] and result["found_on_chain"]:
        result["tampered"] = False
        result["message"] = "✅ Evidence is authentic. Hashes match and blockchain record found."
        log_action("VERIFICATION_SUCCESS", result["message"], actor=actor, level="INFO")
    elif not result["hash_match"]:
        result["message"] = "🔴 Evidence TAMPERED. Recomputed hash does not match stored hash."
        log_action("VERIFICATION_TAMPERED", result["message"], actor=actor, level="CRITICAL")
    elif not result["found_on_chain"]:
        result["message"] = "⚠️ Evidence hash matches but no blockchain record found."
        log_action("VERIFICATION_NO_CHAIN", result["message"], actor=actor, level="WARNING")

    return result


def verify_evidence_from_text(evidence_json_str: str, actor: str = "investigator") -> Dict[str, Any]:
    """Verify evidence provided as raw JSON text by recomputing and checking chain."""
    import json

    try:
        evidence_data = json.loads(evidence_json_str)
    except Exception as e:
        return {"tampered": True, "message": f"Invalid JSON: {e}", "hash_match": False}

    hashable = {
        k: evidence_data[k]
        for k in ["evidence_id", "incident_type", "user_id", "timestamp", "description", "details", "case_id"]
        if k in evidence_data
    }
    computed_hash = hash_evidence(hashable)
    stored_hash = evidence_data.get("evidence_hash", "")

    ledger = get_ledger()
    block = ledger.get_block_by_evidence_hash(stored_hash)

    hash_match = computed_hash == stored_hash
    on_chain = block is not None

    result = {
        "evidence_hash_input": stored_hash,
        "computed_hash": computed_hash,
        "found_in_storage": True,
        "found_on_chain": on_chain,
        "hash_match": hash_match,
        "tampered": not (hash_match and on_chain),
        "chain_block_index": block.index if block else None,
        "incident_type": evidence_data.get("incident_type"),
        "message": "",
    }

    if not hash_match:
        result["message"] = "🔴 Evidence TAMPERED. Hash mismatch detected."
        log_action("VERIFICATION_TAMPERED", result["message"], actor=actor, level="CRITICAL")
    elif not on_chain:
        result["message"] = "⚠️ Hash matches but no blockchain record found."
        log_action("VERIFICATION_NO_CHAIN", result["message"], actor=actor, level="WARNING")
    else:
        result["message"] = "✅ Evidence verified. Authentic and on-chain."
        log_action("VERIFICATION_SUCCESS", result["message"], actor=actor, level="INFO")

    return result
