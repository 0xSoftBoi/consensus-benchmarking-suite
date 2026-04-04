# Consensus Benchmarking Suite

Simulation-based benchmarking tool that compares PBFT, Proof-of-Stake, and Proof-of-Work consensus algorithms across throughput, latency, and finality dimensions.

## What It Does

Runs configurable simulation rounds for each consensus algorithm and node count combination, averages the results, and produces a comparison table plus optional interactive HTML charts.

- **PBFT** — three-phase BFT protocol (pre-prepare / prepare / commit). O(n²) message complexity. Instant finality.
- **PoS** — Ethereum-style slot/epoch model with weighted validator selection and Casper FFG finality.
- **PoW** — hash rate competition with auto-calibrated difficulty, exponential block time distribution, and orphan rate modeling.

## Install

```bash
git clone https://github.com/0xSoftBoi/consensus-benchmarking-suite.git
cd consensus-benchmarking-suite
pip install pandas plotly tabulate click
```

## Usage

```bash
python3 cli.py benchmark [OPTIONS]

Options:
  --algo      pbft|pos|pow|all        default: all
  --nodes     comma-separated ints    default: 4,7,10,16
  --txs       comma-separated ints    default: 100,1000
  --output    results directory       default: results/
  --rounds    rounds per config       default: 5
  --visualize save HTML charts
```

### Examples

Run all algorithms with defaults:
```bash
python3 cli.py benchmark
```

Compare PBFT vs PoS only, larger node counts:
```bash
python3 cli.py benchmark --algo pbft,pos --nodes 4,10,20,50
```

Save results and charts:
```bash
python3 cli.py benchmark --output results/ --visualize
```

## Example Output

```
Running benchmarks:
  Algorithms : PBFT, POS, POW
  Node counts: [4, 7, 10, 16]
  TX counts  : [100, 1000]
  Rounds/cfg : 5

| Algorithm   |   Nodes |   TXs |     TPS |   Latency (ms) |   Finality (ms) |
|-------------|---------|-------|---------|----------------|-----------------|
| PBFT        |       4 |   100 |  3159.8 |           31.8 |            31.8 |
| PBFT        |       4 |  1000 | 36080.6 |           28.3 |            28.3 |
| PBFT        |       7 |   100 |  3358.7 |           30.1 |            30.1 |
| PBFT        |       7 |  1000 | 31625.6 |           32.0 |            32.0 |
| PBFT        |      10 |   100 |  3259.6 |           30.9 |            30.9 |
| PBFT        |      10 |  1000 | 30725.6 |           33.2 |            33.2 |
| PBFT        |      16 |   100 |  3368.8 |           29.8 |            29.8 |
| PBFT        |      16 |  1000 | 31884.8 |           31.7 |            31.7 |
| POS         |       4 |   100 |     0.8 |         4090.1 |        768000.0 |
| POS         |       4 |  1000 |     7.5 |         4153.5 |        768000.0 |
| POS         |       7 |   100 |     0.8 |         4029.5 |        768000.0 |
| POS         |       7 |  1000 |     7.8 |         4002.1 |        768000.0 |
| POS         |      10 |   100 |     0.8 |         3963.1 |        768000.0 |
| POS         |      10 |  1000 |     8.0 |         3898.0 |        768000.0 |
| POS         |      16 |   100 |     0.8 |         4091.0 |        768000.0 |
| POS         |      16 |  1000 |     7.7 |         4051.1 |        768000.0 |
| POW         |       4 |   100 |   276.5 |         9271.8 |         55630.8 |
| POW         |       4 |  1000 |   451.8 |        11736.7 |         70419.9 |
| POW         |       7 |   100 |   276.9 |        10881.7 |         65290.5 |
| POW         |       7 |  1000 |  2897.3 |        23299.1 |        139795.0 |
| POW         |      10 |   100 |   248.7 |         8614.9 |         51689.7 |
| POW         |      10 |  1000 |   351.8 |         9021.8 |         54130.7 |
| POW         |      16 |   100 |   675.9 |         5247.1 |         31482.7 |
| POW         |      16 |  1000 |   316.0 |         7129.5 |         42777.1 |

--- Winners ---
  Best TPS      : PBFT (17932.9 TPS)
  Best Latency  : PBFT (31.0 ms)
  Best Finality : PBFT (31.0 ms)
```

### Algorithm Summary

| Algorithm | TPS Range | Confirmation | Finality | Message Complexity | Notes |
|-----------|-----------|--------------|----------|--------------------|-------|
| PBFT | 3k–36k | ~30 ms | ~30 ms (instant) | O(n²) | Best for small committees (n ≤ 100) |
| PoS | 1–8 | ~4 s | ~13 min (2 epochs) | O(n) per slot | Ethereum-style; finality is epoch-gated |
| PoW | 100–2900 | ~5–23 s | ~6× block time | O(log n) gossip | Probabilistic finality; orphan rate increases with propagation delay |

## Output Files

Results written to `--output` directory:

| File | Contents |
|------|----------|
| `benchmark_results.csv` | Full result table (all combos, averaged) |
| `benchmark_winners.json` | Best algorithm per metric |
| `tps_comparison.html` | Interactive bar chart — TPS by algo and node count |
| `latency_scaling.html` | Interactive line chart — latency vs node count |
| `finality_comparison.html` | Interactive bar chart — finality by algo |

## Simulation Models

### PBFT (`benchmarks/pbft.py`)
- Three-phase protocol: pre-prepare (n−1 msgs), prepare (n(n−1) msgs), commit (n(n−1) msgs)
- Latency = 3 sequential one-way network hops + O(n) crypto overhead
- Safety requirement enforced: f < n/3

### PoS (`benchmarks/pos.py`)
- 12-second slots, 32 slots per epoch (Ethereum mainnet parameters)
- Proposer selected by weighted stake (uniform / pareto / random distributions)
- Attestation latency: 4 s subnet aggregation
- Casper FFG finality after 2 complete epochs (~12.8 min)

### PoW (`benchmarks/pow.py`)
- Difficulty auto-calibrated to hit `target_block_time_s` (default 15 s)
- Block times sampled from exponential distribution
- Orphan rate ≈ propagation_delay / block_time (Decker & Wattenhofer model)
- Finality = 6 confirmations

## Extending

Add a new algorithm by:
1. Creating `benchmarks/youralgo.py` with a class exposing `simulate_round(tx_count) -> dict`
2. Adding a case in `benchmarks/runner.py::_build_simulator`
3. Adding the name to `ALL_ALGOS` in `cli.py`

## License

MIT
