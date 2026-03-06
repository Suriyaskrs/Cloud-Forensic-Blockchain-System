"""
Incident Detector — identifies security incidents from parsed logs
and extracts structured forensic evidence.
"""
from typing import List, Optional, Dict, Any
from datetime import datetime

from config.system_config import FAILED_LOGIN_THRESHOLD
from evidence.evidence_model import Evidence
from utils.helpers import generate_id


def detect_incidents(logs: List[dict], incident_type: str) -> Optional[Evidence]:
    """
    Analyze logs for a given incident type and return Evidence if incident detected.
    Returns None if no incident detected.
    """
    if not logs:
        return None

    handlers = {
        "UNAUTHORIZED_LOGIN": _detect_unauthorized_login,
        "PATIENT_RECORD_ACCESS": _detect_patient_record_access,
        "RECORD_MODIFICATION": _detect_record_modification,
        "PRIVILEGE_ESCALATION": _detect_privilege_escalation,
        "LOG_DELETION": _detect_log_deletion,
    }

    handler = handlers.get(incident_type)
    if not handler:
        return None

    return handler(logs)


def _detect_unauthorized_login(logs: List[dict]) -> Optional[Evidence]:
    failed = [l for l in logs if l.get("event_type") == "LOGIN_ATTEMPT" and l.get("status") == "FAILED"]
    if len(failed) < FAILED_LOGIN_THRESHOLD:
        return None

    first = failed[0]
    details = {
        "source_ip": first.get("source_ip"),
        "failed_attempts": len(failed),
        "authentication_result": "FAILED",
        "log_entries": failed,
    }
    return Evidence(
        incident_type="UNAUTHORIZED_LOGIN",
        user_id=first.get("user_id", "unknown"),
        timestamp=datetime.utcnow().isoformat(),
        description=f"Multiple failed login attempts detected ({len(failed)} attempts) from {first.get('source_ip')}",
        details=details,
    )


def _detect_patient_record_access(logs: List[dict]) -> Optional[Evidence]:
    unauthorized = [l for l in logs if l.get("event_type") == "RECORD_ACCESS" and l.get("status") == "UNAUTHORIZED"]
    if not unauthorized:
        return None

    first = unauthorized[0]
    det = first.get("details", {})
    details = {
        "patient_record_id": det.get("patient_record_id"),
        "access_type": det.get("access_type"),
        "role": det.get("role"),
        "source_ip": first.get("source_ip"),
        "log_entries": unauthorized,
    }
    return Evidence(
        incident_type="PATIENT_RECORD_ACCESS",
        user_id=first.get("user_id", "unknown"),
        timestamp=datetime.utcnow().isoformat(),
        description=f"Unauthorized access to patient record {det.get('patient_record_id')} detected.",
        details=details,
    )


def _detect_record_modification(logs: List[dict]) -> Optional[Evidence]:
    mods = [l for l in logs if l.get("event_type") == "RECORD_MODIFICATION"]
    if not mods:
        return None

    first = mods[0]
    det = first.get("details", {})
    details = {
        "patient_record_id": det.get("patient_record_id"),
        "old_record_hash": det.get("old_record_hash"),
        "new_record_hash": det.get("new_record_hash"),
        "field_modified": det.get("field_modified"),
        "source_ip": first.get("source_ip"),
        "log_entries": mods,
    }
    return Evidence(
        incident_type="RECORD_MODIFICATION",
        user_id=first.get("user_id", "unknown"),
        timestamp=datetime.utcnow().isoformat(),
        description=f"Medical record modification detected. Field: {det.get('field_modified')}",
        details=details,
    )


def _detect_privilege_escalation(logs: List[dict]) -> Optional[Evidence]:
    escalations = [l for l in logs if l.get("event_type") == "PRIVILEGE_ESCALATION"]
    if not escalations:
        return None

    first = escalations[0]
    det = first.get("details", {})
    details = {
        "previous_role": det.get("previous_role"),
        "new_role": det.get("new_role"),
        "admin_account_involved": det.get("admin_account_involved"),
        "authorization_bypass": det.get("authorization_bypass"),
        "source_ip": first.get("source_ip"),
        "log_entries": escalations,
    }
    return Evidence(
        incident_type="PRIVILEGE_ESCALATION",
        user_id=first.get("user_id", "unknown"),
        timestamp=datetime.utcnow().isoformat(),
        description=f"Privilege escalation detected: {det.get('previous_role')} → {det.get('new_role')}",
        details=details,
    )


def _detect_log_deletion(logs: List[dict]) -> Optional[Evidence]:
    deletions = [l for l in logs if l.get("event_type") == "LOG_DELETION"]
    if not deletions:
        return None

    first = deletions[0]
    det = first.get("details", {})
    details = {
        "target_log_id": det.get("target_log_id"),
        "deletion_type": det.get("deletion_type"),
        "source_ip": first.get("source_ip"),
        "log_entries": deletions,
    }
    return Evidence(
        incident_type="LOG_DELETION",
        user_id=first.get("user_id", "unknown"),
        timestamp=datetime.utcnow().isoformat(),
        description=f"Log deletion attempt detected on {det.get('target_log_id')}",
        details=details,
    )
