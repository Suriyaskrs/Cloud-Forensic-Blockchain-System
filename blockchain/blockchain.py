"""
Blockchain — append-only forensic ledger
"""
import json
import os
from typing import List, Optional, Tuple
from datetime import datetime

from blockchain.block import Block
from config.system_config import BLOCKCHAIN_FILE


class Blockchain:
    def __init__(self):
        self.chain: List[Block] = []
        self._load()
        if not self.chain:
            self._create_genesis()

    def _create_genesis(self):
        genesis = Block(
            index=0,
            incident_type="GENESIS",
            evidence_hash="0" * 64,
            evidence_id="GENESIS",
            case_id="GENESIS",
            investigator_id="system",
            timestamp=datetime.utcnow().isoformat(),
            previous_hash="0" * 64,
            consensus_mechanism="Genesis",
            validators=["system"],
        )
        genesis.finalize()
        self.chain.append(genesis)
        self._save()

    def get_last_block(self) -> Block:
        return self.chain[-1]

    def add_block(self, block: Block) -> Block:
        """Append a new block to the chain (append-only)."""
        block.index = len(self.chain)
        block.previous_hash = self.get_last_block().block_hash
        block.finalize()
        self.chain.append(block)
        self._save()
        return block

    def verify_chain(self) -> Tuple[bool, List[str]]:
        """Validate the entire chain integrity. Returns (valid, list_of_issues)."""
        issues = []
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]

            if not current.is_valid():
                issues.append(f"Block {current.index}: hash tampered.")

            if current.previous_hash != previous.block_hash:
                issues.append(f"Block {current.index}: broken link to block {i-1}.")

        return (len(issues) == 0, issues)

    def get_block_by_evidence_hash(self, evidence_hash: str) -> Optional[Block]:
        for block in self.chain:
            if block.evidence_hash == evidence_hash:
                return block
        return None

    def get_block_by_index(self, index: int) -> Optional[Block]:
        if 0 <= index < len(self.chain):
            return self.chain[index]
        return None

    def length(self) -> int:
        return len(self.chain)

    def to_list(self) -> List[dict]:
        return [b.to_dict() for b in self.chain]

    def _save(self):
        with open(BLOCKCHAIN_FILE, "w") as f:
            json.dump([b.to_dict() for b in self.chain], f, indent=2)

    def _load(self):
        if not os.path.exists(BLOCKCHAIN_FILE):
            return
        try:
            with open(BLOCKCHAIN_FILE, "r") as f:
                data = json.load(f)
            self.chain = [Block.from_dict(d) for d in data]
        except Exception:
            self.chain = []
