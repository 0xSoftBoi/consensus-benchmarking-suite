"""
BenchmarkRunner — orchestrates multi-algorithm, multi-configuration benchmarks.
"""

import math
from typing import Any

import pandas as pd

from .pbft import PBFTSimulator
from .pos import PoSSimulator
from .pow import PoWSimulator


def _build_simulator(algo: str, n_nodes: int) -> Any:
    """Instantiate the appropriate simulator for an algorithm and node count."""
    if algo == "pbft":
        # f < n/3 — use floor((n-1)/3)
        f = max(0, math.floor((n_nodes - 1) / 3))
        return PBFTSimulator(n_nodes=n_nodes, f=f)
    elif algo == "pos":
        return PoSSimulator(n_validators=n_nodes, stake_distribution="uniform")
    elif algo == "pow":
        # Auto-calibrate difficulty for ~15s target block time
        return PoWSimulator(
            n_miners=n_nodes,
            block_size=2000,
            target_block_time_s=15.0,
        )
    else:
        raise ValueError(f"Unknown algorithm: '{algo}'. Choose from: pbft, pos, pow")


class BenchmarkRunner:
    """
    Runs all combinations of (algorithm × node_count × tx_count) and
    returns results as a tidy pandas DataFrame.

    Args:
        algorithms  — list of algo names: "pbft", "pos", "pow"
        node_counts — list of ints, e.g. [4, 7, 10, 16]
        tx_counts   — list of ints, e.g. [100, 1000]
        rounds      — number of simulation rounds per combo (results are averaged)
    """

    def __init__(
        self,
        algorithms: list,
        node_counts: list,
        tx_counts: list,
        rounds: int = 5,
    ):
        self.algorithms = algorithms
        self.node_counts = node_counts
        self.tx_counts = tx_counts
        self.rounds = rounds

    def run_all(self) -> pd.DataFrame:
        """
        Run every (algo, nodes, txs) combination and return a DataFrame.

        Columns: algorithm, n_nodes, tx_count, tps, latency_ms, finality_ms,
                 messages, [orphan_rate if pow]
        """
        records = []

        for algo in self.algorithms:
            for n_nodes in self.node_counts:
                for tx_count in self.tx_counts:
                    sim = _build_simulator(algo, n_nodes)
                    round_results = [
                        sim.simulate_round(tx_count) for _ in range(self.rounds)
                    ]

                    # Average numeric fields across rounds
                    keys = round_results[0].keys()
                    averaged = {
                        k: sum(r[k] for r in round_results) / self.rounds for k in keys
                    }

                    record = {
                        "algorithm": algo.upper(),
                        "n_nodes": n_nodes,
                        "tx_count": tx_count,
                        **averaged,
                    }
                    records.append(record)

        df = pd.DataFrame(records)

        # Ensure consistent column ordering
        base_cols = ["algorithm", "n_nodes", "tx_count", "tps", "latency_ms",
                     "finality_ms", "messages"]
        extra_cols = [c for c in df.columns if c not in base_cols]
        df = df[base_cols + extra_cols]

        return df

    def compare(self, results: pd.DataFrame) -> dict:
        """
        Identify the winner for each metric across algorithms.

        Returns a dict with keys: best_tps, best_latency, best_finality.
        Each value is a dict: {algorithm, value, n_nodes}.
        """
        # Aggregate by algorithm (mean across all node counts and tx counts)
        agg = results.groupby("algorithm")[["tps", "latency_ms", "finality_ms"]].mean()

        best_tps_algo = agg["tps"].idxmax()
        best_latency_algo = agg["latency_ms"].idxmin()
        best_finality_algo = agg["finality_ms"].idxmin()

        return {
            "best_tps": {
                "algorithm": best_tps_algo,
                "value": round(agg.loc[best_tps_algo, "tps"], 2),
            },
            "best_latency": {
                "algorithm": best_latency_algo,
                "value": round(agg.loc[best_latency_algo, "latency_ms"], 2),
                "unit": "ms",
            },
            "best_finality": {
                "algorithm": best_finality_algo,
                "value": round(agg.loc[best_finality_algo, "finality_ms"], 2),
                "unit": "ms",
            },
        }
