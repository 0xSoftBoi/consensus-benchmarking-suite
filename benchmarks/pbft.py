"""
PBFT (Practical Byzantine Fault Tolerance) simulator.

Models the three-phase protocol: pre-prepare, prepare, commit.
Message complexity is O(n²) per consensus round.
"""

import math
import random
import time


class PBFTSimulator:
    """
    Simulates PBFT consensus for n_nodes nodes with f faulty nodes.

    Safety requirement: f < n/3  (at most floor((n-1)/3) faults tolerated).
    """

    def __init__(
        self,
        n_nodes: int,
        f: int,
        base_latency_ms: float = 10.0,
        network_jitter_ms: float = 2.0,
    ):
        if f >= n_nodes / 3:
            raise ValueError(
                f"f={f} violates PBFT safety: must be < n/3 = {n_nodes / 3:.2f}"
            )
        self.n_nodes = n_nodes
        self.f = f
        self.base_latency_ms = base_latency_ms
        self.network_jitter_ms = network_jitter_ms

    def _one_way_latency(self) -> float:
        """Simulate one-way network latency with jitter."""
        return self.base_latency_ms + random.gauss(0, self.network_jitter_ms)

    def simulate_round(self, tx_count: int) -> dict:
        """
        Simulate one PBFT consensus round processing tx_count transactions.

        Phases:
          1. Pre-prepare  — leader broadcasts to n-1 replicas   (n-1 messages)
          2. Prepare      — each replica broadcasts to n-1 peers (n*(n-1) messages)
          3. Commit       — each replica broadcasts to n-1 peers (n*(n-1) messages)

        Returns:
            tps         — transactions per second
            latency_ms  — confirmation latency (3 network round-trips)
            finality_ms — time to irreversible finality (same as latency for PBFT)
            messages    — total messages exchanged
        """
        n = self.n_nodes

        # Message counts per phase
        pre_prepare_msgs = n - 1
        prepare_msgs = n * (n - 1)
        commit_msgs = n * (n - 1)
        total_messages = pre_prepare_msgs + prepare_msgs + commit_msgs

        # 3 sequential network round-trips (pre-prepare → prepare → commit)
        latency_ms = sum(self._one_way_latency() for _ in range(3))

        # Per-message processing overhead: O(n) signature verifications each phase
        processing_overhead_ms = n * 0.05  # 0.05ms per node for crypto

        total_latency_ms = latency_ms + processing_overhead_ms

        # PBFT provides instant finality — committed = final
        finality_ms = total_latency_ms

        # TPS: transactions committed per second
        tps = tx_count / (total_latency_ms / 1000.0)

        return {
            "tps": round(tps, 2),
            "latency_ms": round(total_latency_ms, 2),
            "finality_ms": round(finality_ms, 2),
            "messages": total_messages,
        }
