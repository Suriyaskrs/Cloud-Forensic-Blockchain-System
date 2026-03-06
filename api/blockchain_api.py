"""
Blockchain API — interface for blockchain operations
"""
from blockchain.ledger_manager import get_ledger
from services.blockchain_service import register_evidence_on_chain, verify_chain_integrity
from evidence.evidence_storage import get_evidence
from evidence.evidence_model import Evidence
from services.incident_service import mark_registered


def register_on_chain(evidence_id: str, consensus_name: str, investigator_id: str = "investigator_01"):
    """Load evidence and register on blockchain."""
    evidence_data = get_evidence(evidence_id)
    if not evidence_data:
        return {"success": False, "message": f"Evidence {evidence_id} not found."}

    evidence = Evidence.from_dict(evidence_data)
    success, block, message = register_evidence_on_chain(evidence, consensus_name, investigator_id)

    if success:
        mark_registered(evidence_id)

    return {
        "success": success,
        "block": block.to_dict() if block else None,
        "message": message,
    }


def get_chain():
    return get_ledger().to_list()


def get_chain_length():
    return get_ledger().length()


def validate_chain():
    valid, issues = verify_chain_integrity()
    return {"valid": valid, "issues": issues}
