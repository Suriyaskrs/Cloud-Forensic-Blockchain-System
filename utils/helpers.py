"""
Helper Utilities
"""
import uuid
from datetime import datetime


def generate_id(prefix="ID"):
    return f"{prefix}-{uuid.uuid4().hex[:8].upper()}"


def now_iso():
    return datetime.utcnow().isoformat()


def truncate_hash(h: str, length: int = 16) -> str:
    if h and len(h) > length:
        return h[:length] + "..."
    return h
