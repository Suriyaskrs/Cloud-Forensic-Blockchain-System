"""
Log Parser — parses and normalizes raw log entries
"""
from typing import List, Dict, Any


def parse_log(raw_log: dict) -> dict:
    """Normalize a raw log entry to a standard structure."""
    return {
        "timestamp": raw_log.get("timestamp", ""),
        "user_id": raw_log.get("user_id", "unknown"),
        "source_ip": raw_log.get("source_ip", "0.0.0.0"),
        "event_type": raw_log.get("event_type", "UNKNOWN"),
        "status": raw_log.get("status", "UNKNOWN"),
        "component": raw_log.get("component", "unknown"),
        "details": raw_log.get("details", {}),
    }


def parse_logs(raw_logs: List[dict]) -> List[dict]:
    return [parse_log(log) for log in raw_logs]


def summarize_logs(logs: List[dict]) -> Dict[str, Any]:
    """Return a summary of a batch of log entries."""
    event_types = {}
    statuses = {}
    users = set()

    for log in logs:
        et = log.get("event_type", "UNKNOWN")
        st = log.get("status", "UNKNOWN")
        uid = log.get("user_id", "unknown")
        event_types[et] = event_types.get(et, 0) + 1
        statuses[st] = statuses.get(st, 0) + 1
        users.add(uid)

    return {
        "total": len(logs),
        "event_types": event_types,
        "statuses": statuses,
        "unique_users": list(users),
    }
