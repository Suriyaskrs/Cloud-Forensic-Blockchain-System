"""
Proof of Authority (PoA) Consensus
Permissioned network — trusted validators approve blocks
"""
import random
from typing import Tuple, List

from consensus.consensus_base import ConsensusBase
from config.system_config import POA_VALIDATORS


class ProofOfAuthority(ConsensusBase):
    def __init__(self):
        self.validators = POA_VALIDATORS

    def name(self) -> str:
        return "Proof of Authority (PoA)"

    def validate(self, evidence_hash: str, incident_type: str) -> Tuple[bool, List[str]]:
        """
        All trusted validators vote. Majority required.
        In simulation, all validators approve.
        """
        approvals = []
        for validator in self.validators:
            # Simulate: each validator checks hash is non-empty
            if evidence_hash and len(evidence_hash) == 64:
                approvals.append(validator)

        approved = len(approvals) > len(self.validators) // 2
        return approved, approvals
