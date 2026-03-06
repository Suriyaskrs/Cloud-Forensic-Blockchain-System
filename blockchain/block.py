"""
Blockchain Block — immutable forensic ledger block
"""
import hashlib
import json
from dataclasses import dataclass, field, asdict
from datetime import datetime


@dataclass
class Block:
    index: int
    incident_type: str
    evidence_hash: str
    evidence_id: str
    case_id: str
    investigator_id: str
    timestamp: str
    previous_hash: str
    consensus_mechanism: str = "Proof of Authority (PoA)"
    validators: list = field(default_factory=list)
    block_hash: str = field(default="")

    def compute_hash(self) -> str:
        block_content = {
            "index": self.index,
            "incident_type": self.incident_type,
            "evidence_hash": self.evidence_hash,
            "evidence_id": self.evidence_id,
            "case_id": self.case_id,
            "investigator_id": self.investigator_id,
            "timestamp": self.timestamp,
            "previous_hash": self.previous_hash,
            "consensus_mechanism": self.consensus_mechanism,
            "validators": self.validators,
        }
        serialized = json.dumps(block_content, sort_keys=True)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    def finalize(self):
        """Compute and lock block hash."""
        self.block_hash = self.compute_hash()

    def is_valid(self) -> bool:
        """Check block hash integrity."""
        return self.block_hash == self.compute_hash()

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_dict(d: dict) -> "Block":
        b = Block(
            index=d["index"],
            incident_type=d["incident_type"],
            evidence_hash=d["evidence_hash"],
            evidence_id=d.get("evidence_id", ""),
            case_id=d.get("case_id", ""),
            investigator_id=d.get("investigator_id", "system"),
            timestamp=d["timestamp"],
            previous_hash=d["previous_hash"],
            consensus_mechanism=d.get("consensus_mechanism", "Proof of Authority (PoA)"),
            validators=d.get("validators", []),
            block_hash=d.get("block_hash", ""),
        )
        return b
