"""
Evidence Storage — off-chain secure evidence store (append-only, file-based)
"""
import json
import os
from typing import Optional, List, Dict
from config.system_config import EVIDENCE_STORE_DIR


def _evidence_path(evidence_id: str) -> str:
    return os.path.join(EVIDENCE_STORE_DIR, f"{evidence_id}.json")


def store_evidence(evidence_dict: dict) -> bool:
    """Persist evidence to off-chain storage. Returns False if already exists (immutable)."""
    evidence_id = evidence_dict.get("evidence_id")
    if not evidence_id:
        return False
    path = _evidence_path(evidence_id)
    if os.path.exists(path):
        # Append-only: never overwrite
        return False
    with open(path, "w") as f:
        json.dump(evidence_dict, f, indent=2)
    return True


def get_evidence(evidence_id: str) -> Optional[dict]:
    """Retrieve raw evidence by ID."""
    path = _evidence_path(evidence_id)
    if not os.path.exists(path):
        return None
    with open(path, "r") as f:
        return json.load(f)


def get_evidence_by_hash(evidence_hash: str) -> Optional[dict]:
    """Find evidence by its hash."""
    for filename in os.listdir(EVIDENCE_STORE_DIR):
        if not filename.endswith(".json"):
            continue
        path = os.path.join(EVIDENCE_STORE_DIR, filename)
        with open(path, "r") as f:
            data = json.load(f)
        if data.get("evidence_hash") == evidence_hash:
            return data
    return None


def list_all_evidence() -> List[dict]:
    """Return all stored evidence records."""
    records = []
    for filename in sorted(os.listdir(EVIDENCE_STORE_DIR)):
        if not filename.endswith(".json"):
            continue
        path = os.path.join(EVIDENCE_STORE_DIR, filename)
        with open(path, "r") as f:
            records.append(json.load(f))
    return records


def evidence_count() -> int:
    return len([f for f in os.listdir(EVIDENCE_STORE_DIR) if f.endswith(".json")])
