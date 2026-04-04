"""
Proof-of-Work consensus simulator.

Models hash rate competition among miners, probabilistic block times,
and uncle/orphan block probability as a function of network propagation delay.

Uses a target-block-time approach: difficulty is automatically calibrated
so the expected block time equals target_block_time_s.
"""

import math
import random


class PoWSimulator:
    """
    Simulates PoW consensus.

    Args:
        n_miners             — number of independent miners
        difficulty           — target leading zeros (controls expected solve time).
                               Set to None to auto-calibrate from target_block_time_s.
        block_size           — transactions per block
        hash_rate            — hashes per second per miner (default 100 MH/s)
        propagation_ms       — average block propagation time across the network
        target_block_time_s  — desired block time in seconds (used when difficulty=None)
    """

    def __init__(
        self,
        n_miners: int,
        difficulty: int = None,
        block_size: int = 2000,
        hash_rate: float = 100e6,
        propagation_ms: float = 1_000.0,
        target_block_time_s: float = 15.0,
    ):
        self.n_miners = n_miners
        self.block_size = block_size
        self.hash_rate = hash_rate
        self.propagation_ms = propagation_ms
        self.target_block_time_s = target_block_time_s

        if difficulty is not None:
            self.difficulty = difficulty
        else:
            # Auto-calibrate: target_block_time = 2^difficulty / (n_miners * hash_rate)
            # → 2^difficulty = target_block_time * n_miners * hash_rate
            self.difficulty = int(
                math.log2(target_block_time_s * n_miners * hash_rate)
            )

    def _expected_block_time_s(self) -> float:
        """Expected time (seconds) between blocks across the whole network."""
        total_hash_rate = self.hash_rate * self.n_miners
        return (2**self.difficulty) / total_hash_rate

    def _orphan_rate(self, block_time_s: float) -> float:
        """
        Probability an otherwise valid block becomes an orphan/uncle.

        Approximation: orphan_rate ≈ propagation_delay / block_time
        (from Decker & Wattenhofer 2013 empirical model)
        """
        propagation_s = self.propagation_ms / 1000.0
        rate = propagation_s / block_time_s
        return min(rate, 0.5)  # cap at 50% for extreme parameters

    def simulate_round(self, tx_count: int) -> dict:
        """
        Simulate mining competition for enough blocks to include tx_count transactions.

        Returns:
            tps         — effective transactions per second (excluding orphaned blocks)
            latency_ms  — time-to-first-confirmation (one block)
            finality_ms — probabilistic finality (6 confirmations)
            orphan_rate — fraction of blocks that are orphaned
            messages    — block announcements + transaction gossip messages
        """
        expected_block_time_s = self._expected_block_time_s()

        # Add stochastic variance (exponential inter-arrival)
        block_time_s = random.expovariate(1.0 / expected_block_time_s)
        block_time_ms = block_time_s * 1000.0

        orphan_rate = self._orphan_rate(block_time_s)

        # Effective capacity = block_size * (1 - orphan_rate) transactions per block
        effective_txs_per_block = self.block_size * (1 - orphan_rate)

        # TPS = effective txs per block / block time
        tps = effective_txs_per_block / block_time_s

        # Finality: 6 confirmations (standard PoW)
        CONFIRMATIONS = 6
        finality_ms = CONFIRMATIONS * block_time_ms

        # Messages: each miner announces new block + tx gossip
        # block announce: n_miners, tx broadcast: ~log2(n_miners) hops per tx
        tx_gossip_msgs = tx_count * max(1, int(math.log2(self.n_miners)))
        block_announce_msgs = self.n_miners
        total_messages = block_announce_msgs + tx_gossip_msgs

        return {
            "tps": round(tps, 2),
            "latency_ms": round(block_time_ms, 2),
            "finality_ms": round(finality_ms, 2),
            "orphan_rate": round(orphan_rate, 4),
            "messages": total_messages,
        }
