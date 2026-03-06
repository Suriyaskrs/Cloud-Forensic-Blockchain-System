"""
Log Simulator — generates realistic cloud system logs for hospital environments
"""
import random
from datetime import datetime, timedelta
from typing import List, Dict
from utils.helpers import now_iso


# ── Realistic sample data pools ──────────────────────────────────────────────

USER_POOL = [
    "dr.sharma", "nurse.patel", "admin_user", "lab_tech01", "billing_staff",
    "sys_admin", "dr.chen", "receptionist1", "it_support", "intern_raj",
]

IP_POOL_INTERNAL = [
    "192.168.1.10", "192.168.1.22", "192.168.2.5", "10.0.0.15", "10.0.1.33",
]
IP_POOL_EXTERNAL = [
    "203.0.113.45", "198.51.100.7", "185.220.101.50", "91.108.4.20", "45.33.32.156",
]

PATIENT_RECORDS = [f"PAT-{str(i).zfill(4)}" for i in range(1001, 1020)]
ROLES = ["nurse", "doctor", "admin", "billing", "lab_tech"]
LOG_IDS = [f"LOG-{str(i).zfill(5)}" for i in range(10001, 10020)]
COMPONENTS = ["auth_server", "cloud_db", "access_control", "audit_system", "ehr_module"]


def _rand_timestamp(hours_back: int = 2) -> str:
    delta = timedelta(minutes=random.randint(0, hours_back * 60))
    return (datetime.utcnow() - delta).isoformat()


# ── Per-incident-type generators ─────────────────────────────────────────────

def _gen_unauthorized_login(count: int) -> List[dict]:
    logs = []
    user = random.choice(USER_POOL)
    ip = random.choice(IP_POOL_EXTERNAL)
    # Generate >3 failed attempts to trigger incident threshold
    num_failed = max(count, 4)
    for i in range(num_failed):
        logs.append({
            "timestamp": _rand_timestamp(),
            "user_id": user,
            "source_ip": ip,
            "event_type": "LOGIN_ATTEMPT",
            "status": "FAILED",
            "component": "auth_server",
            "details": {"attempt_number": i + 1, "reason": "Invalid credentials"},
        })
    return logs


def _gen_patient_record_access(count: int) -> List[dict]:
    logs = []
    for _ in range(count):
        logs.append({
            "timestamp": _rand_timestamp(),
            "user_id": random.choice(USER_POOL),
            "source_ip": random.choice(IP_POOL_INTERNAL),
            "event_type": "RECORD_ACCESS",
            "status": "UNAUTHORIZED",
            "component": "ehr_module",
            "details": {
                "patient_record_id": random.choice(PATIENT_RECORDS),
                "access_type": random.choice(["READ", "DOWNLOAD"]),
                "role": random.choice(ROLES),
            },
        })
    return logs


def _gen_record_modification(count: int) -> List[dict]:
    import hashlib, uuid
    logs = []
    for _ in range(count):
        old_content = f"record_{uuid.uuid4().hex[:6]}"
        new_content = f"modified_{uuid.uuid4().hex[:6]}"
        logs.append({
            "timestamp": _rand_timestamp(),
            "user_id": random.choice(USER_POOL),
            "source_ip": random.choice(IP_POOL_INTERNAL),
            "event_type": "RECORD_MODIFICATION",
            "status": "SUSPICIOUS",
            "component": "cloud_db",
            "details": {
                "patient_record_id": random.choice(PATIENT_RECORDS),
                "old_record_hash": hashlib.sha256(old_content.encode()).hexdigest(),
                "new_record_hash": hashlib.sha256(new_content.encode()).hexdigest(),
                "field_modified": random.choice(["diagnosis", "billing", "prescription", "notes"]),
            },
        })
    return logs


def _gen_privilege_escalation(count: int) -> List[dict]:
    logs = []
    for _ in range(count):
        prev_role = random.choice(["nurse", "billing", "lab_tech", "receptionist"])
        logs.append({
            "timestamp": _rand_timestamp(),
            "user_id": random.choice(USER_POOL),
            "source_ip": random.choice(IP_POOL_INTERNAL),
            "event_type": "PRIVILEGE_ESCALATION",
            "status": "DETECTED",
            "component": "access_control",
            "details": {
                "previous_role": prev_role,
                "new_role": "admin",
                "admin_account_involved": "sys_admin",
                "authorization_bypass": True,
            },
        })
    return logs


def _gen_log_deletion(count: int) -> List[dict]:
    logs = []
    for _ in range(count):
        logs.append({
            "timestamp": _rand_timestamp(),
            "user_id": random.choice(USER_POOL),
            "source_ip": random.choice(IP_POOL_INTERNAL),
            "event_type": "LOG_DELETION",
            "status": "ATTEMPTED",
            "component": "audit_system",
            "details": {
                "target_log_id": random.choice(LOG_IDS),
                "deletion_type": random.choice(["full_delete", "truncate", "overwrite"]),
            },
        })
    return logs


# ── Public API ────────────────────────────────────────────────────────────────

GENERATORS = {
    "UNAUTHORIZED_LOGIN": _gen_unauthorized_login,
    "PATIENT_RECORD_ACCESS": _gen_patient_record_access,
    "RECORD_MODIFICATION": _gen_record_modification,
    "PRIVILEGE_ESCALATION": _gen_privilege_escalation,
    "LOG_DELETION": _gen_log_deletion,
}


def generate_logs(incident_type: str, count: int = 5) -> List[dict]:
    """Generate simulated logs for a given incident type."""
    generator = GENERATORS.get(incident_type)
    if not generator:
        raise ValueError(f"Unknown incident type: {incident_type}")
    return generator(count)
