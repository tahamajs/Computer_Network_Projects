# Phase4 — Advanced Mobile Architectures & Distributed Control Planes

## Project Overview

This assignment explores advanced wireless networking and control plane design through implementation and analysis of multiple routing protocols, cross-layer optimizations, and resource-constrained network simulations.

## Directory Structure

```
Phase4/
├── docs/                      # Documentation
│   ├── description.md         # Assignment specification
│   ├── README.md             # This file
│   └── README_advanced.md    # Advanced components guide
├── src/                      # Source code by component
│   ├── routing/              # Routing protocol implementations
│   │   ├── distance_vector/  # DV with hold-down timers
│   │   ├── link_state/       # OSPF-like with Dijkstra
│   │   ├── path_vector/      # BGP-like with loop prevention
│   │   └── qos_routing/      # Constraint-based QoS routing
│   ├── simulation/           # Simulation and analysis tools
│   │   ├── network_simulator.cpp
│   │   └── performance_analysis.cpp
│   └── wireless/             # NS-2 wireless experiments
│       └── ns2_scripts/
├── tools/                    # Analysis and plotting utilities
│   ├── plot_convergence.py   # Convergence comparison plots
│   ├── plot_traces.py        # NS-2 trace analysis
│   └── parse_energy.py       # Energy consumption analysis
├── scripts/                  # Build and execution scripts
│   ├── build_all.sh          # Build all C++ components
│   ├── run_demos.sh          # Run protocol demonstrations
│   ├── run_ns2_experiments.sh # Run NS-2 wireless experiments
│   └── generate_plots.sh     # Generate analysis plots
├── topologies/               # Network topology files
├── results/                  # Output logs and generated files
└── report/                   # LaTeX report (generated)
```

## Quick Start

### 1. Build Everything

```bash
./scripts/build_all.sh
```

### 2. Run Demonstrations

```bash
./scripts/run_demos.sh
```

### 3. Generate Analysis

```bash
./scripts/generate_plots.sh
```

### 4. Run Wireless Experiments (requires NS-2)

```bash
./scripts/run_ns2_experiments.sh
```

## Component Overview

### Core Routing Protocols

| Protocol        | Location                          | Key Features                        | Complexity       |
| --------------- | --------------------------------- | ----------------------------------- | ---------------- |
| Distance Vector | `src/routing/distance_vector/`    | Hold-down timers, split-horizon     | O(N) convergence |
| Link State      | `src/routing/link_state/`         | Dijkstra SPF, LSP flooding          | O(N²) messages   |
| Path Vector     | `src/routing/path_vector/`        | AS path loop prevention, policy     | Internet-scale   |
| QoS Routing     | `src/routing/qos_routing/`        | Constraint-based, admission control | Real-time aware  |
| **Byzantine**   | `src/routing/byzantine_routing/`  | PBFT consensus, fault tolerance     | Doctoral         |
| **ML Routing**  | `src/routing/ml_routing/`         | Q-learning, traffic prediction      | Doctoral         |
| **Blockchain**  | `src/routing/blockchain_routing/` | Consensus routing, immutability     | Doctoral         |
| **SDN/NFV**     | `src/routing/sdn_routing/`        | Programmable networking, VNFs       | Doctoral         |

### Wireless Experiments

| Experiment      | Script                         | Purpose                            |
| --------------- | ------------------------------ | ---------------------------------- |
| Hidden Terminal | `wireless_hidden_terminal.tcl` | RTS/CTS effectiveness analysis     |
| Energy-Aware    | `energy_aware_aodv.tcl`        | Battery depletion and partitioning |
| MANET TCP       | `wireless_mobility.tcl`        | Transport over lossy wireless      |

### Analysis Tools

| Tool                  | Purpose             | Input         | Output             |
| --------------------- | ------------------- | ------------- | ------------------ |
| `plot_convergence.py` | Protocol comparison | Log files     | Convergence plots  |
| `plot_traces.py`      | NS-2 analysis       | Trace files   | Performance graphs |
| `parse_energy.py`     | Battery analysis    | Energy traces | Lifetime plots     |

## Key Learning Objectives

### Technical Skills

- **Routing Protocol Implementation**: DV, LS, PV, Byzantine, ML, Blockchain algorithms from scratch
- **Network Simulation**: Event-driven simulation with fault injection and multi-scale modeling
- **Cross-Layer Analysis**: MAC/transport interaction in wireless networks
- **Advanced Algorithms**: Machine learning, consensus, programmable networking, quantum-safe protocols
- **Performance Evaluation**: Comparative protocol analysis and benchmarking

### Research Methodology

- **Experimental Design**: Controlled wireless network experiments with advanced scenarios
- **Data Analysis**: Statistical analysis of network performance metrics
- **Visualization**: Effective presentation of complex network behavior
- **Cutting-Edge Research**: Implementation of doctoral-level networking concepts

### Advanced Concepts

- **Scalability Trade-offs**: Small network vs Internet-scale routing vs space networks
- **Resource Constraints**: Energy, bandwidth, processing, and quantum limitations
- **Protocol Interactions**: How different layers affect each other in complex systems
- **Emerging Technologies**: SDN/NFV, blockchain, ML, quantum-safe protocols, 5G/6G
- **Fault Tolerance**: Byzantine agreement, consensus algorithms, distributed trust
- **Future Networking**: Satellite constellations, IoT protocols, AI-driven routing

## Expected Results

### Performance Metrics

- **Convergence Time**: LS (fast) < DV (medium) < PV (slow)
- **Message Overhead**: LS (flooding) > DV (incremental) > PV (selective)
- **State Complexity**: LS (full topology) > PV (path vectors) > DV (distance only)

### Wireless Insights

- **RTS/CTS Effectiveness**: Significant PDR improvement in hidden terminal scenarios
- **Energy-Constrained Routing**: Network partitioning due to battery depletion
- **TCP over Wireless**: Westwood outperforms Reno in lossy environments

## Prerequisites

### Software Requirements

- **C++ Compiler**: GCC/Clang with C++17 support
- **NS-2**: Network Simulator (optional, for wireless experiments)
- **Python 3**: With matplotlib for plotting
- **LaTeX**: For report generation

### Knowledge Requirements

- **Graph Theory**: Shortest path algorithms, network topology
- **Probability**: Stochastic processes, queueing theory
- **Networking**: TCP/IP, routing fundamentals
- **Programming**: C++ STL, Python data analysis

## Development Workflow

### For Contributors

```bash
# 1. Make changes to source files
# 2. Build and test
./scripts/build_all.sh
./bin/your_component

# 3. Run analysis
./scripts/generate_plots.sh

# 4. Update documentation if needed
```

### For Researchers

```bash
# Run full experimental suite
./scripts/run_demos.sh
./scripts/run_ns2_experiments.sh
./scripts/generate_plots.sh

# Analyze results in results/ directory
# Modify topologies in topologies/ for custom scenarios
```

## Troubleshooting

### Common Issues

- **NS-2 not found**: Install NS-2 or skip wireless experiments
- **matplotlib missing**: `pip install matplotlib`
- **Compilation errors**: Check C++17 support and header paths
- **No plots generated**: Check log files exist in `results/`

### Getting Help

1. Check `docs/README_advanced.md` for detailed component documentation
2. Review source code comments for implementation details
3. Examine existing log files in `results/` for expected output formats

## Academic Integrity

This assignment is designed for learning advanced networking concepts. The implementations are original and serve as educational examples of routing protocol design. Feel free to extend, modify, and experiment with the code for deeper understanding.

## License

Educational use only. Please cite appropriately if using in research or publications.
