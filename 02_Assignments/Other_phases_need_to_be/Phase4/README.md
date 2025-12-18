# Phase4 — Advanced Mobile Networks & Distributed Routing

## Overview

Phase 4 extends Phase 3 with advanced wireless networking challenges:
- MAC layer RTS/CTS analysis for hidden terminal problem
- Energy-aware routing in battery-constrained networks
- Link State routing implementation (OSPF-like) in C++
- Comparative analysis of DV vs. LS convergence

## Structure

- `code/` — NS-2 TCL scripts, C++ routing implementations
- `report/` — LaTeX report and analysis scripts
- `description/` — Assignment specification

## Quick Build/Run

### Distance Vector (Enhanced)
```bash
cd Phase4/code
g++ -std=c++17 -O2 distance_vector.cpp -o distance_vector
./distance_vector ring_topo.txt --max-iter 50 --hold-down
```

### Link State Implementation
```bash
cd Phase4/code
g++ -std=c++17 -O2 link_state.cpp -o link_state
./link_state ring_topo.txt
```

### NS-2 Simulations
```bash
cd Phase4/code
ns wireless_hidden_terminal.tcl  # RTS/CTS analysis
ns energy_aware_aodv.tcl         # Energy model simulation
```

### Generate Report
```bash
cd Phase4/report
pdflatex rep.tex
```

## Key Components

1. **MAC Analysis**: RTS/CTS threshold sweep for hidden terminal scenarios
2. **Energy Model**: Node death simulation in ad-hoc networks
3. **DV Enhancement**: Hold-down timers for route flapping prevention
4. **LS Implementation**: Dijkstra-based shortest path first routing
5. **Comparative Study**: Convergence time analysis (DV vs. LS)

## Notes

- Requires NS-2.35 for wireless simulations
- C++ implementations use STL containers and algorithms
- Report includes performance comparisons and analysis