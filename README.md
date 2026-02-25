# Consensus Benchmarking Suite

> Comprehensive benchmarking and analysis framework for blockchain consensus algorithms

## Overview

A production-ready suite for performance testing, Byzantine fault tolerance simulation, and comparative analysis of consensus mechanisms. Built specifically for settlement-layer requirements with sub-second finality needs.

## Supported Consensus Mechanisms

- **MonadBFT**: Fast, responsive, fork-resistant consensus
- **HotStuff & Variants**: Fast-HotStuff, LibraBFT
- **Ethereum 2.0**: Gasper (Casper FFG + LMD GHOST)
- **Tendermint BFT**: PBFT-inspired consensus
- **Algorand**: Pure Proof-of-Stake with VRF
- **Ouroboros**: Cardano's PoS protocol
- **Custom Implementations**: Extensible framework

## Features

### 1. Performance Benchmarking
- Transaction throughput (TPS)
- Finality latency measurement
- Network communication overhead
- Resource utilization (CPU, memory, network)
- Scalability testing

### 2. Byzantine Fault Tolerance Testing
- Crash fault tolerance
- Byzantine fault simulation
- Network partition scenarios
- Message delay and loss
- Malicious node behavior

### 3. Network Condition Simulation
- Variable latency
- Packet loss
- Bandwidth constraints
- Network partitions
- Geographic distribution

### 4. Economic Security Analysis
- Attack cost calculation
- Stake distribution analysis
- Validator economics
- Security budget analysis

### 5. Comparative Analysis
- Multi-protocol comparison
- Trade-off visualization
- Performance vs security analysis
- Cost-benefit analysis

## Installation

```bash
# Clone repository
git clone https://github.com/0xSoftBoi/consensus-benchmarking-suite.git
cd consensus-benchmarking-suite

# Install dependencies
pip install -r requirements.txt

# Build consensus implementations
make build-all

# Run setup
python setup.py install
```

## Quick Start

### Basic Benchmark

```python
from consensus_bench import Benchmark
from consensus_bench.protocols import MonadBFT, HotStuff, Tendermint

# Create benchmark
bench = Benchmark(
    protocols=[MonadBFT(), HotStuff(), Tendermint()],
    num_nodes=10,
    duration_seconds=300
)

# Run benchmark
results = bench.run()

# Display results
results.print_summary()
results.plot_comparison()
```

### Detailed Performance Test

```python
from consensus_bench.tests import PerformanceTest

test = PerformanceTest(
    protocol=MonadBFT(),
    test_config={
        'num_nodes': 100,
        'transaction_rate': 50000,  # 50k TPS target
        'block_size': 5000,
        'network_latency_ms': 50,
        'byzantine_ratio': 0.33
    }
)

result = test.run()

print(f"Achieved TPS: {result.tps}")
print(f"Average finality: {result.avg_finality_ms}ms")
print(f"p99 finality: {result.p99_finality_ms}ms")
print(f"Fork rate: {result.fork_rate}")
```

### Byzantine Fault Testing

```python
from consensus_bench.faults import ByzantineFaultSimulator

sim = ByzantineFaultSimulator(
    protocol=MonadBFT(),
    num_nodes=10,
    byzantine_nodes=3
)

# Test different attack scenarios
scenarios = [
    'double_voting',
    'equivocation',
    'withholding',
    'selfish_mining',
    'network_delay'
]

for scenario in scenarios:
    result = sim.run_scenario(scenario)
    print(f"{scenario}: Safety={result.safety} Liveness={result.liveness}")
```

## Architecture

```
Consensus Benchmarking Suite
├── Protocol Implementations
│   ├── MonadBFT
│   ├── HotStuff variants
│   ├── Ethereum Gasper
│   ├── Tendermint
│   ├── Algorand
│   └── Custom protocols
├── Test Framework
│   ├── Performance tests
│   ├── Fault tolerance tests
│   ├── Security tests
│   └── Scalability tests
├── Network Simulator
│   ├── Topology manager
│   ├── Latency simulation
│   ├── Partition simulator
│   └── Message interceptor
├── Metrics Collection
│   ├── Throughput
│   ├── Latency
│   ├── Resource usage
│   └── Network stats
└── Analysis & Reporting
    ├── Statistical analysis
    ├── Visualization
    ├── Comparison reports
    └── Export tools
```

## Benchmarking Metrics

### Throughput Metrics
- **Transactions Per Second (TPS)**: Raw transaction processing rate
- **Finalized TPS**: Transactions with finality
- **Peak TPS**: Maximum sustained throughput
- **Sustained TPS**: Long-term average throughput

### Latency Metrics
- **Confirmation Time**: Time to first confirmation
- **Finality Time**: Time to irreversible finality
- **Block Time**: Average block production time
- **View Change Time**: Leader election latency

### Network Metrics
- **Message Count**: Total messages per consensus round
- **Message Size**: Average message size
- **Bandwidth**: Network bandwidth utilization
- **Communication Complexity**: O(n), O(n²), etc.

### Resource Metrics
- **CPU Usage**: Processor utilization
- **Memory Usage**: RAM consumption
- **Disk I/O**: Storage operations
- **Network I/O**: Network operations

### Security Metrics
- **Byzantine Tolerance**: Maximum malicious nodes
- **Fork Rate**: Frequency of chain forks
- **Attack Cost**: Economic cost of attacks
- **Recovery Time**: Time to recover from attacks

## Test Scenarios

### Ideal Conditions
```python
from consensus_bench.scenarios import IdealNetwork

scenario = IdealNetwork(
    latency_ms=10,
    packet_loss=0.0,
    bandwidth_mbps=1000
)

result = scenario.run_test(MonadBFT())
```

### Adverse Conditions
```python
from consensus_bench.scenarios import AdverseNetwork

scenario = AdverseNetwork(
    latency_ms=500,
    latency_variance_ms=200,
    packet_loss=0.05,
    bandwidth_mbps=10,
    byzantine_ratio=0.33
)

result = scenario.run_test(MonadBFT())
```

### Network Partition
```python
from consensus_bench.scenarios import NetworkPartition

scenario = NetworkPartition(
    partition_size=0.3,  # 30% of nodes partitioned
    duration_seconds=60,
    recovery_type='gradual'
)

result = scenario.run_test(MonadBFT())
print(f"Recovery time: {result.recovery_time_ms}ms")
```

## Comparative Analysis

### Protocol Comparison

```python
from consensus_bench.analysis import ProtocolComparison

comparison = ProtocolComparison([
    MonadBFT(),
    HotStuff(),
    Tendermint(),
    Algorand()
])

# Run comprehensive comparison
results = comparison.run_full_suite()

# Generate report
report = comparison.generate_report(
    metrics=['tps', 'finality', 'communication', 'security'],
    output_format='pdf'
)
```

### Example Results

| Protocol | TPS | Finality (ms) | Communication | Byzantine Tolerance |
|----------|-----|---------------|---------------|--------------------|
| MonadBFT | 100k | 400 | O(n) | 33% |
| HotStuff | 80k | 600 | O(n) | 33% |
| Tendermint | 40k | 1000 | O(n²) | 33% |
| Algorand | 10k | 4500 | O(n) | 33% |

### Trade-off Visualization

```python
from consensus_bench.visualization import TradeoffPlot

plot = TradeoffPlot(results)

# Throughput vs Finality
plot.scatter(
    x='throughput',
    y='finality_time',
    labels=True
)

# Pareto frontier
plot.pareto_frontier(
    metrics=['throughput', 'finality_time', 'communication_cost']
)

# Save plots
plot.save('tradeoff_analysis.png')
```

## Network Simulation

### Custom Network Topology

```python
from consensus_bench.network import NetworkTopology

topology = NetworkTopology()

# Add nodes with geographic locations
topology.add_node('us-east', location='Virginia')
topology.add_node('eu-west', location='Ireland')
topology.add_node('asia-east', location='Tokyo')

# Set realistic latencies
topology.set_latency('us-east', 'eu-west', 80)  # ms
topology.set_latency('us-east', 'asia-east', 150)
topology.set_latency('eu-west', 'asia-east', 200)

# Run test with custom topology
result = bench.run(network=topology)
```

### Fault Injection

```python
from consensus_bench.faults import FaultInjector

injector = FaultInjector()

# Inject crash faults
injector.crash_nodes(count=2, at_time=60)

# Inject Byzantine behavior
injector.byzantine_nodes(
    count=3,
    behavior='double_vote',
    at_time=120
)

# Inject network issues
injector.network_partition(
    groups=[[0,1,2], [3,4,5]],
    at_time=180,
    duration=30
)

result = bench.run(fault_injector=injector)
```

## Economic Security Analysis

```python
from consensus_bench.economics import SecurityAnalysis

analysis = SecurityAnalysis(
    protocol=MonadBFT(),
    validator_count=100,
    stake_distribution='uniform',
    block_reward=10,  # tokens
    token_price=100  # USD
)

# Calculate attack costs
attack_costs = analysis.calculate_attack_costs([
    '51_percent_attack',
    'long_range_attack',
    'censorship_attack'
])

for attack, cost in attack_costs.items():
    print(f"{attack}: ${cost:,.2f}")

# Analyze validator economics
val_economics = analysis.validator_economics(
    stake_amount=10000,  # tokens
    operating_cost_monthly=1000  # USD
)

print(f"Monthly return: ${val_economics.monthly_return}")
print(f"ROI: {val_economics.roi_percent}%")
```

## Real-World Data Collection

```python
from consensus_bench.collectors import LiveDataCollector

# Collect data from live networks
collector = LiveDataCollector()

# Ethereum mainnet
eth_data = collector.collect(
    network='ethereum',
    duration_hours=24,
    metrics=['block_time', 'finality', 'reorgs']
)

# Compare with benchmark
comparison = bench.compare_with_live_data(
    protocol=EthereumGasper(),
    live_data=eth_data
)

print(f"Benchmark accuracy: {comparison.accuracy}%")
```

## Configuration

```yaml
# config/benchmark.yaml
benchmark:
  default_duration: 300  # seconds
  warmup_time: 30
  cooldown_time: 10
  
  network:
    default_latency_ms: 50
    default_bandwidth_mbps: 1000
    packet_loss: 0.0
  
  protocols:
    monadbft:
      block_size: 5000
      block_time_ms: 200
      view_timeout_ms: 1000
    
    hotstuff:
      block_size: 5000
      block_time_ms: 250
      view_timeout_ms: 1500
  
  metrics:
    collection_interval_ms: 100
    aggregation_window_seconds: 10
  
  output:
    format: ["json", "csv", "html"]
    directory: "results"
    plot_style: "ggplot"
```

## CLI Usage

```bash
# Run quick benchmark
consensus-bench run --protocol monadbft --nodes 10 --duration 60

# Compare protocols
consensus-bench compare --protocols monadbft,hotstuff,tendermint \
  --nodes 50 --duration 300

# Run specific test suite
consensus-bench test --suite settlement-layer --config config.yaml

# Generate report
consensus-bench report --input results/benchmark_*.json \
  --output report.pdf --format pdf

# Live monitoring
consensus-bench monitor --network ethereum --duration 3600
```

## API Reference

Full API documentation: [API.md](docs/API.md)

## Testing

```bash
# Run unit tests
pytest tests/unit/

# Run integration tests
pytest tests/integration/

# Run benchmark validation
pytest tests/validation/

# Run all tests
pytest
```

## Contributing

Contributions welcome! See [CONTRIBUTING.md](CONTRIBUTING.md)

### Adding New Protocols

```python
from consensus_bench.protocol import ConsensusProtocol

class MyProtocol(ConsensusProtocol):
    def __init__(self, config):
        super().__init__(config)
    
    def propose_block(self, transactions):
        # Implementation
        pass
    
    def vote(self, block):
        # Implementation
        pass
    
    def finalize(self, block):
        # Implementation
        pass
```

## License

MIT License - see [LICENSE](LICENSE)

## Citation

```bibtex
@software{consensus_bench2026,
  title={Consensus Benchmarking Suite},
  author={Global Settlement Research},
  year={2026},
  url={https://github.com/0xSoftBoi/consensus-benchmarking-suite}
}
```

## Acknowledgments

- MonadBFT research team
- HotStuff authors
- Ethereum Foundation
- Tendermint/Cosmos team
- Algorand Foundation
- IOHK/Cardano team

---

Built for blockchain settlement layer research