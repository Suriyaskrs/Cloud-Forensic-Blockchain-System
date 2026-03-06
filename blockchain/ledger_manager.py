"""
Ledger Manager — singleton-style access to the blockchain instance
"""
from blockchain.blockchain import Blockchain

_blockchain_instance: Blockchain = None


def get_ledger() -> Blockchain:
    global _blockchain_instance
    if _blockchain_instance is None:
        _blockchain_instance = Blockchain()
    return _blockchain_instance


def reset_ledger():
    """For testing purposes only."""
    global _blockchain_instance
    _blockchain_instance = None
