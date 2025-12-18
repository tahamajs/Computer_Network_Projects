# Phase4 Directory Structure Guide

## Overview

Phase4 uses a modular, component-based organization that separates concerns and enables focused development on individual networking concepts.

```
Phase4/
├── Makefile                    # Build system
├── .gitignore                  # Version control exclusions
├── docs/                       # Documentation
│   ├── README.md              # Main user guide
│   ├── README_advanced.md     # Advanced components guide
│   ├── description.md         # Assignment specification
│   └── STRUCTURE.md           # This file
├── src/                        # Source code by component type
│   ├── routing/                # Routing protocol implementations
│   │   ├── distance_vector/
│   │   │   └── distance_vector.cpp
│   │   ├── link_state/
│   │   │   └── link_state.cpp
│   │   ├── path_vector/
│   │   │   └── path_vector.cpp
│   │   └── qos_routing/
│   │       └── qos_routing.cpp
│   ├── simulation/             # Simulation frameworks
│   │   ├── network_simulator.cpp
│   │   └── performance_analysis.cpp
│   └── wireless/               # NS-2 wireless experiments
│       └── ns2_scripts/
│           ├── wireless_hidden_terminal.tcl
│           ├── energy_aware_aodv.tcl
│           └── wireless_mobility.tcl
├── tools/                      # Analysis and utility tools
│   ├── plot_convergence.py     # Convergence plotting
│   ├── plot_traces.py          # NS-2 trace analysis
│   └── parse_energy.py         # Energy consumption analysis
├── scripts/                    # Automation scripts
│   ├── build_all.sh           # Complete build script
│   ├── run_demos.sh           # Run all demonstrations
│   ├── run_ns2_experiments.sh # NS-2 wireless experiments
│   └── generate_plots.sh      # Plot generation
├── topologies/                 # Network topology definitions
│   └── ring_topo.txt          # Example ring topology
└── results/                    # Generated output (created at runtime)
    ├── *.log                   # Execution logs
    ├── *.tr                    # NS-2 trace files
    └── figures/                # Generated plots
```

## Directory Purposes

### `docs/` - Documentation

- **README.md**: Main user guide with quick start and overview
- **README_advanced.md**: Detailed guide for advanced components
- **description.md**: Complete assignment specification
- **STRUCTURE.md**: This directory guide

### `src/routing/` - Routing Protocols

Each subdirectory contains a complete routing protocol implementation:

- **distance_vector/**: Bellman-Ford with hold-down timers
- **link_state/**: Dijkstra-based SPF with LSP flooding
- **path_vector/**: BGP-like with AS path loop prevention
- **qos_routing/**: Constraint-based routing with admission control

### `src/simulation/` - Simulation Frameworks

- **network_simulator.cpp**: Event-driven network simulation
- **performance_analysis.cpp**: Protocol comparison and benchmarking

### `src/wireless/ns2_scripts/` - NS-2 Experiments

TCL scripts for wireless network experiments:

- **wireless_hidden_terminal.tcl**: RTS/CTS effectiveness analysis
- **energy_aware_aodv.tcl**: Battery depletion simulations
- **wireless_mobility.tcl**: MANET TCP performance evaluation

### `tools/` - Analysis Utilities

Python scripts for data analysis and visualization:

- **plot_convergence.py**: Compare routing protocol convergence
- **plot_traces.py**: Analyze NS-2 simulation traces
- **parse_energy.py**: Process energy consumption data

### `scripts/` - Automation

Shell scripts for common tasks:

- **build_all.sh**: Compile all C++ components
- **run_demos.sh**: Execute routing demonstrations
- **run_ns2_experiments.sh**: Run wireless experiments
- **generate_plots.sh**: Create analysis plots

### `topologies/` - Network Definitions

Topology files in simple text format:

- **ring_topo.txt**: 10-node ring for convergence testing

### `results/` - Generated Output

Runtime-generated files (gitignored):

- **\*.log**: Execution logs and debugging output
- **\*.tr**: NS-2 packet traces
- **figures/**: Generated plots and visualizations

## File Naming Conventions

### Source Files

- **C++**: `component_name.cpp`
- **Python**: `tool_name.py`
- **TCL**: `experiment_name.tcl`

### Output Files

- **Logs**: `component_result.log`
- **Traces**: `experiment_conditions.tr`
- **Plots**: `analysis_metric.png`

### Scripts

- **Build**: `build_target.sh`
- **Run**: `run_operation.sh`
- **Generate**: `generate_output.sh`

## Development Workflow

### Adding a New Routing Protocol

1. Create `src/routing/new_protocol/` directory
2. Implement `new_protocol.cpp` with protocol logic
3. Add build target to `Makefile`
4. Update `scripts/build_all.sh`
5. Add demonstration to `scripts/run_demos.sh`
6. Document in `docs/README_advanced.md`

### Adding a New Analysis Tool

1. Create `tools/new_analysis.py`
2. Update `scripts/generate_plots.sh` if needed
3. Document usage in `docs/README.md`

### Adding a New NS-2 Experiment

1. Create `src/wireless/ns2_scripts/new_experiment.tcl`
2. Update `scripts/run_ns2_experiments.sh`
3. Add to documentation

## Component Dependencies

### Build Dependencies

```
distance_vector    → None
link_state        → None
path_vector       → None
qos_routing       → None
network_simulator → None
performance_analysis → None
```

### Runtime Dependencies

```
plot_convergence.py → matplotlib, dv.log, ls.log
plot_traces.py     → matplotlib, *.tr files
parse_energy.py    → matplotlib (optional), energy traces
NS-2 scripts       → ns command, TCL libraries
```

### Optional Dependencies

- **NS-2**: Required for wireless experiments
- **matplotlib**: Required for plotting and visualization
- **LaTeX**: Required for report generation

## Quality Assurance

### Code Standards

- **C++**: C++17, STL containers, RAII principles
- **Python**: PEP 8, type hints where appropriate
- **TCL**: NS-2 conventions, clear variable naming

### Testing

- **Unit Tests**: Component-level functionality
- **Integration Tests**: Cross-component interactions
- **Performance Tests**: Scalability and efficiency

### Documentation

- **Code Comments**: Implementation details and assumptions
- **README Files**: Usage instructions and examples
- **Report**: Analysis methodology and results interpretation

This structure enables modular development, clear separation of concerns, and scalable experimentation across multiple networking domains.


