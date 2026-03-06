"""
Blockchain Service — registers evidence on-chain using selected consensus
"""
from datetime import datetime
from typing import Tuple, Optional

from blockchain.block import Block
from blockchain.ledger_manager import get_ledger
from consensus.proof_of_authority import ProofOfAuthority
from consensus.raft_consensus import RaftConsensus
from consensus.pbft_consensus import PBFTConsensus
from evidence.evidence_model import Evidence
from utils.logger import log_action


CONSENSUS_MAP = {
    "Proof of Authority (PoA)": ProofOfAuthority,
    "Raft Consensus": RaftConsensus,
    "PBFT": PBFTConsensus,
}


def get_consensus(name: str):
    cls = CONSENSUS_MAP.get(name)
    if not cls:
        cls = ProofOfAuthority
    return cls()


def register_evidence_on_chain(
    evidence: Evidence,
    consensus_name: str = "Proof of Authority (PoA)",
    investigator_id: str = "investigator_01",
) -> Tuple[bool, Optional[Block], str]:
    """
    Run consensus and register evidence on blockchain.
    Returns (success, block, message)
    """
    if not evidence.evidence_hash:
        return False, None, "Evidence has no hash. Hash it first."

    consensus = get_consensus(consensus_name)
    approved, validators = consensus.validate(evidence.evidence_hash, evidence.incident_type)

    if not approved:
        msg = f"Consensus failed: {consensus_name}. Block not added."
        log_action("BLOCKCHAIN_CONSENSUS_FAILED", msg, actor=investigator_id, level="WARNING")
        return False, None, msg

    ledger = get_ledger()

    # Check for duplicate
    existing = ledger.get_block_by_evidence_hash(evidence.evidence_hash)
    if existing:
        return False, existing, "Evidence already registered on chain."

    block = Block(
        index=0,  # will be set by ledger
        incident_type=evidence.incident_type,
        evidence_hash=evidence.evidence_hash,
        evidence_id=evidence.evidence_id,
        case_id=evidence.case_id,
        investigator_id=investigator_id,
        timestamp=datetime.utcnow().isoformat(),
        previous_hash="",  # will be set by ledger
        consensus_mechanism=consensus_name,
        validators=validators,
    )

    added_block = ledger.add_block(block)

    log_action(
        "BLOCKCHAIN_BLOCK_ADDED",
        f"Block {added_block.index} added for incident {evidence.incident_type}. Evidence: {evidence.evidence_hash[:16]}...",
        actor=investigator_id,
        level="INFO",
    )
    return True, added_block, f"Block {added_block.index} successfully added using {consensus_name}."


def verify_chain_integrity() -> Tuple[bool, list]:
    ledger = get_ledger()
    return ledger.verify_chain()
