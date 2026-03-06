"""
Raft Consensus — leader-based consensus simulation
"""
import random
from typing import Tuple, List

from consensus.consensus_base import ConsensusBase
from config.system_config import RAFT_NODES


class RaftConsensus(ConsensusBase):
    def __init__(self):
        self.nodes = RAFT_NODES
        self.leader = None

    def name(self) -> str:
        return "Raft Consensus"

    def _elect_leader(self) -> str:
        """Simulate leader election (random selection from nodes)."""
        self.leader = random.choice(self.nodes)
        return self.leader

    def validate(self, evidence_hash: str, incident_type: str) -> Tuple[bool, List[str]]:
        """
        Leader proposes block. Majority of nodes must commit.
        """
        leader = self._elect_leader()
        approvals = [leader]  # Leader always votes

        # Other nodes vote (simulate majority approval)
        followers = [n for n in self.nodes if n != leader]
        for node in followers:
            if evidence_hash and len(evidence_hash) == 64:
                approvals.append(node)

        majority = len(self.nodes) // 2 + 1
        approved = len(approvals) >= majority
        return approved, approvals
