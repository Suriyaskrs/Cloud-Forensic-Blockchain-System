"""
Incident Service — manages incident state (persisted to JSON)
"""
import json
import os
from typing import List, Optional
from datetime import datetime

from config.system_config import INCIDENTS_FILE
from evidence.evidence_model import Evidence


def _load() -> List[dict]:
    if not os.path.exists(INCIDENTS_FILE):
        return []
    try:
        with open(INCIDENTS_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return []


def _save(incidents: List[dict]):
    with open(INCIDENTS_FILE, "w") as f:
        json.dump(incidents, f, indent=2, default=str)


def save_incident(evidence: Evidence) -> dict:
    """Save a new incident record derived from evidence."""
    incidents = _load()
    record = {
        "incident_id": evidence.evidence_id,
        "incident_type": evidence.incident_type,
        "user_id": evidence.user_id,
        "timestamp": evidence.timestamp,
        "description": evidence.description,
        "evidence_hash": evidence.evidence_hash,
        "case_id": evidence.case_id,
        "status": "DETECTED",
        "registered_on_chain": False,
    }
    # avoid duplicates
    existing_ids = {i["incident_id"] for i in incidents}
    if record["incident_id"] not in existing_ids:
        incidents.append(record)
        _save(incidents)
    return record


def get_all_incidents() -> List[dict]:
    return _load()


def mark_registered(incident_id: str):
    incidents = _load()
    for inc in incidents:
        if inc["incident_id"] == incident_id:
            inc["registered_on_chain"] = True
            inc["status"] = "REGISTERED"
    _save(incidents)


def get_incident(incident_id: str) -> Optional[dict]:
    for inc in _load():
        if inc["incident_id"] == incident_id:
            return inc
    return None


def incident_count() -> int:
    return len(_load())


def clear_incidents():
    _save([])
