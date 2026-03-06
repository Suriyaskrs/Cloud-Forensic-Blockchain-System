"""
Audit Logger Utility
"""
import json
import os
from datetime import datetime
from config.system_config import AUDIT_LOG_FILE


def _load_logs():
    if not os.path.exists(AUDIT_LOG_FILE):
        return []
    try:
        with open(AUDIT_LOG_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return []


def _save_logs(logs):
    with open(AUDIT_LOG_FILE, "w") as f:
        json.dump(logs, f, indent=2)


def log_action(action: str, details: str, actor: str = "system", level: str = "INFO"):
    """Append an audit log entry."""
    logs = _load_logs()
    entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "actor": actor,
        "action": action,
        "details": details,
        "level": level,
    }
    logs.append(entry)
    _save_logs(logs)
    return entry


def get_audit_logs():
    return _load_logs()


def clear_audit_logs():
    _save_logs([])
