"""
Proof-of-Stake consensus simulator.

Models validator selection weighted by stake, attestation collection,
and finality under a BFT-style finality gadget (e.g. Casper FFG).
"""

import math
import random


class PoSSimulator:
    """
    Simulates PoS consensus with configurable stake distribution.

    stake_distribution options:
        "uniform"    — all validators hold equal stake
        "pareto"     — heavy-tailed (top 20% hold ~80% of stake)
        "random"     — uniformly random stake weights
    """

    SLOT_TIME_MS = 12_000  # 12 seconds per slot (Ethereum-style)
    ATTESTATION_SUBNET_LATENCY_MS = 4_000  # time to aggregate attestations
    FINALITY_EPOCHS = 2  # epochs to finality (Casper FFG)
    SLOTS_PER_EPOCH = 32

    def __init__(
        self,
        n_validators: int,
        stake_distribution: str = "uniform",
        base_latency_ms: float = 50.0,
    ):
        if stake_distribution not in ("uniform", "pareto", "random"):
            raise ValueError(
                f"Unknown stake_distribution '{stake_distribution}'. "
                "Choose from: uniform, pareto, random"
            )
        self.n_validators = n_validators
        self.stake_distribution = stake_distribution
        self.base_latency_ms = base_latency_ms
        self._stakes = self._generate_stakes()

    def _generate_stakes(self) -> list:
        n = self.n_validators
        if self.stake_distribution == "uniform":
            return [1.0] * n
        elif self.stake_distribution == "pareto":
            # Power-law weights
            return [1.0 / (i + 1) ** 0.5 for i in range(n)]
        else:  # random
            return [random.uniform(0.1, 10.0) for _ in range(n)]

    def _select_proposer(self) -> int:
        """Weighted random selection of block proposer."""
        total = sum(self._stakes)
        r = random.uniform(0, total)
        cumulative = 0.0
        for i, s in enumerate(self._stakes):
            cumulative += s
            if r <= cumulative:
                return i
        return self.n_validators - 1

    def _attestation_threshold(self) -> int:
        """Supermajority: 2/3 of validators."""
        return math.ceil(self.n_validators * 2 / 3)

    def simulate_round(self, tx_count: int) -> dict:
        """
        Simulate one PoS epoch worth of block production and finality.

        Models:
          - Proposer selection (weighted by stake)
          - Block propagation latency
          - Attestation collection (gossip, subnet aggregation)
          - Finality after 2 epochs (Casper FFG)

        Returns:
            tps         — transactions per second over the epoch
            latency_ms  — slot confirmation latency
            finality_ms — Casper FFG finality time (2 epochs)
            messages    — attestation + block messages
        """
        # Block propagation: proposer → all validators
        block_propagation_ms = self.base_latency_ms + random.gauss(10, 5)

        # Attestation collection across subnets
        attestation_latency_ms = self.ATTESTATION_SUBNET_LATENCY_MS + random.gauss(
            0, 200
        )

        # Slot confirmation = propagation + attestation aggregation
        slot_latency_ms = block_propagation_ms + attestation_latency_ms

        # Finality = 2 full epochs
        epoch_time_ms = self.SLOTS_PER_EPOCH * self.SLOT_TIME_MS
        finality_ms = self.FINALITY_EPOCHS * epoch_time_ms

        # Messages: 1 block broadcast + n attestations per slot * slots_per_epoch
        messages_per_slot = self.n_validators + 1  # 1 block + n attestations
        total_messages = messages_per_slot * self.SLOTS_PER_EPOCH

        # TPS: transactions per slot / slot time
        txs_per_slot = tx_count / self.SLOTS_PER_EPOCH
        tps = txs_per_slot / (slot_latency_ms / 1000.0)

        return {
            "tps": round(tps, 2),
            "latency_ms": round(slot_latency_ms, 2),
            "finality_ms": round(finality_ms, 2),
            "messages": total_messages,
        }
