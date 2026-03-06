"""
Incident API — orchestrates the full forensic pipeline
"""
from typing import Tuple, Optional, Dict, Any

from logs.log_simulator import generate_logs
from logs.log_parser import parse_logs
from logs.incident_detector import detect_incidents
from evidence.hashing_service import hash_evidence
from evidence.evidence_storage import store_evidence
from evidence.evidence_model import Evidence
from services.incident_service import save_incident
from utils.logger import log_action


def run_incident_pipeline(
    incident_type: str,
    log_count: int = 5,
) -> Dict[str, Any]:
    """
    Full pipeline:
    1. Generate logs
    2. Parse logs
    3. Detect incident
    4. Hash evidence
    5. Store off-chain
    6. Save incident record
    Returns dict with all pipeline results.
    """
    # Step 1 & 2 — Generate & Parse
    raw_logs = generate_logs(incident_type, log_count)
    parsed_logs = parse_logs(raw_logs)

    log_action("LOG_SIMULATION", f"Generated {len(parsed_logs)} logs for {incident_type}")

    # Step 3 — Detect incident
    evidence: Optional[Evidence] = detect_incidents(parsed_logs, incident_type)

    if not evidence:
        return {
            "success": False,
            "logs": parsed_logs,
            "evidence": None,
            "message": "No incident detected from generated logs.",
        }

    log_action("INCIDENT_DETECTED", f"Incident: {incident_type} | User: {evidence.user_id}")

    # Step 4 — Hash
    hashable = evidence.to_hashable_dict()
    evidence.evidence_hash = hash_evidence(hashable)

    # Step 5 — Store off-chain
    stored = store_evidence(evidence.to_dict())
    log_action("EVIDENCE_STORED", f"Evidence {evidence.evidence_id} stored off-chain. Hash: {evidence.evidence_hash[:16]}...")

    # Step 6 — Save incident record
    incident_record = save_incident(evidence)

    return {
        "success": True,
        "logs": parsed_logs,
        "evidence": evidence.to_dict(),
        "incident": incident_record,
        "message": f"Incident detected and evidence recorded. ID: {evidence.evidence_id}",
    }
