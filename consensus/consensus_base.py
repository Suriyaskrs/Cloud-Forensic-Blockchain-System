"""
Consensus Base — abstract interface for all consensus mechanisms
"""
from abc import ABC, abstractmethod
from typing import Tuple, List


class ConsensusBase(ABC):
    """All consensus implementations must inherit from this class."""

    @abstractmethod
    def validate(self, evidence_hash: str, incident_type: str) -> Tuple[bool, List[str]]:
        """
        Validate a block proposal.
        Returns (approved: bool, validators_who_approved: List[str])
        """
        pass

    @abstractmethod
    def name(self) -> str:
        """Return the consensus mechanism name."""
        pass
