"""
Evidence Model — defines the forensic evidence data structure
"""
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional, Dict, Any
import uuid


@dataclass
class Evidence:
    incident_type: str
    user_id: str
    timestamp: str
    description: str
    details: Dict[str, Any] = field(default_factory=dict)
    evidence_id: str = field(default_factory=lambda: f"EVD-{uuid.uuid4().hex[:8].upper()}")
    case_id: str = field(default_factory=lambda: f"CASE-{uuid.uuid4().hex[:6].upper()}")
    investigator_id: str = "system"
    evidence_hash: Optional[str] = None
    registered_on_chain: bool = False
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self) -> dict:
        return asdict(self)

    def to_hashable_dict(self) -> dict:
        """Returns only the content fields used for hash generation (excluding hash itself)."""
        return {
            "evidence_id": self.evidence_id,
            "incident_type": self.incident_type,
            "user_id": self.user_id,
            "timestamp": self.timestamp,
            "description": self.description,
            "details": self.details,
            "case_id": self.case_id,
        }

    @staticmethod
    def from_dict(d: dict) -> "Evidence":
        return Evidence(
            incident_type=d.get("incident_type", ""),
            user_id=d.get("user_id", ""),
            timestamp=d.get("timestamp", ""),
            description=d.get("description", ""),
            details=d.get("details", {}),
            evidence_id=d.get("evidence_id", f"EVD-{uuid.uuid4().hex[:8].upper()}"),
            case_id=d.get("case_id", ""),
            investigator_id=d.get("investigator_id", "system"),
            evidence_hash=d.get("evidence_hash"),
            registered_on_chain=d.get("registered_on_chain", False),
            created_at=d.get("created_at", datetime.utcnow().isoformat()),
        )
