"""
Evidence API — retrieve and verify evidence
"""
from evidence.evidence_storage import list_all_evidence, get_evidence, get_evidence_by_hash, evidence_count
from services.verification_service import verify_evidence_by_hash, verify_evidence_from_text


def get_all_evidence():
    return list_all_evidence()


def get_evidence_record(evidence_id: str):
    return get_evidence(evidence_id)


def verify_by_hash(evidence_hash: str, actor: str = "investigator"):
    return verify_evidence_by_hash(evidence_hash, actor)


def verify_from_text(json_text: str, actor: str = "investigator"):
    return verify_evidence_from_text(json_text, actor)
