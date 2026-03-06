"""
System Configuration
"""
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
EVIDENCE_STORE_DIR = os.path.join(DATA_DIR, "evidence_store")
BLOCKCHAIN_FILE = os.path.join(DATA_DIR, "blockchain.json")
AUDIT_LOG_FILE = os.path.join(DATA_DIR, "audit_log.json")
INCIDENTS_FILE = os.path.join(DATA_DIR, "incidents.json")

# Consensus options
CONSENSUS_OPTIONS = ["Proof of Authority (PoA)", "Raft Consensus", "PBFT"]
DEFAULT_CONSENSUS = "Proof of Authority (PoA)"

# PoA Validators
POA_VALIDATORS = ["hospital_node", "audit_authority", "regulator_node"]

# Raft nodes
RAFT_NODES = ["node_1", "node_2", "node_3", "node_4", "node_5"]

# PBFT nodes
PBFT_NODES = ["primary", "replica_1", "replica_2", "replica_3"]

# Incident thresholds
FAILED_LOGIN_THRESHOLD = 3

# System roles
ROLES = ["Administrator", "Investigator", "Auditor"]

# Incident types
INCIDENT_TYPES = [
    "UNAUTHORIZED_LOGIN",
    "PATIENT_RECORD_ACCESS",
    "RECORD_MODIFICATION",
    "PRIVILEGE_ESCALATION",
    "LOG_DELETION",
]

INCIDENT_LABELS = {
    "UNAUTHORIZED_LOGIN": "Unauthorized Login",
    "PATIENT_RECORD_ACCESS": "Patient Record Access",
    "RECORD_MODIFICATION": "Record Modification",
    "PRIVILEGE_ESCALATION": "Privilege Escalation",
    "LOG_DELETION": "Log Deletion",
}

# Ensure data directories exist
os.makedirs(EVIDENCE_STORE_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)
