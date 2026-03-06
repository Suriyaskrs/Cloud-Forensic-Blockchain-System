"""
Hashing Service — SHA-256 evidence fingerprinting
"""
import hashlib
import json


def hash_evidence(evidence_data: dict) -> str:
    """Generate a SHA-256 hash from evidence dictionary."""
    serialized = json.dumps(evidence_data, sort_keys=True, default=str)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def hash_string(data: str) -> str:
    """Generate a SHA-256 hash from a plain string."""
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def verify_hash(evidence_data: dict, expected_hash: str) -> bool:
    """Verify that the evidence data matches the expected hash."""
    computed = hash_evidence(evidence_data)
    return computed == expected_hash
