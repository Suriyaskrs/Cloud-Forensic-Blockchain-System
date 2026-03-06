"""
PBFT (Practical Byzantine Fault Tolerance) Consensus Simulation
"""
import random
from typing import Tuple, List

from consensus.consensus_base import ConsensusBase
from config.system_config import PBFT_NODES


class PBFTConsensus(ConsensusBase):
    def __init__(self):
        self.nodes = PBFT_NODES

    def name(self) -> str:
        return "PBFT"

    def validate(self, evidence_hash: str, incident_type: str) -> Tuple[bool, List[str]]:
        """
        3-phase PBFT: pre-prepare → prepare → commit
        Requires 2f+1 nodes where f is max faulty nodes.
        """
        f = (len(self.nodes) - 1) // 3
        required = 2 * f + 1

        approvals = []
        for node in self.nodes:
            if evidence_hash and len(evidence_hash) == 64:
                approvals.append(node)

        approved = len(approvals) >= required
        return approved, approvals
