# Phase4 — Advanced Mobile Architectures & Distributed Control Planes (Extended)

Contents:

- `description/desc.md` — comprehensive assignment spec with advanced parts.
- `code/wireless_mobility.tcl` — NS2 TCL scenario (multiple modes: manet, hidden, energy).
- `code/distance_vector.cpp` — C++ DV daemon with hold-down timers and convergence analysis.
- `code/link_state.cpp` — C++ Link State daemon (LSP flooding + Dijkstra SPF).
- `code/path_vector.cpp` — C++ Path Vector (BGP-like) routing with loop prevention.
- `code/network_simulator.cpp` — Event-driven network simulator framework.
- `code/qos_routing.cpp` — QoS-aware routing with constraint-based path finding.
- `code/performance_analysis.cpp` — Protocol comparison and complexity analysis.
- `report/rep.tex` — LaTeX report template.
- `report/plot_traces.py` — NS-2 trace plotting (cwnd/throughput).
- `report/plot_convergence.py` — Control-plane convergence plotting.

Quick commands:

## 1. Build all C++ components:

   mkdir -p bin
   # Distance Vector
   g++ -std=c++17 -O2 code/distance_vector.cpp -o bin/dv
   # Link State
   g++ -std=c++17 -O2 code/link_state.cpp -o bin/ls
   # Path Vector
   g++ -std=c++17 -O2 code/path_vector.cpp -o bin/pv
   # Network Simulator
   g++ -std=c++17 -O2 code/network_simulator.cpp -o bin/sim
   # QoS Routing
   g++ -std=c++17 -O2 code/qos_routing.cpp -o bin/qos
   # Performance Analysis
   g++ -std=c++17 -O2 code/performance_analysis.cpp -o bin/analysis

## 2. Run protocol demonstrations:

   # Distance Vector with hold-down timers
   ./bin/dv > dv_advanced.log

   # Link State with LSP flooding
   ./bin/ls > ls_demo.log

   # Path Vector loop prevention
   ./bin/pv > pv_demo.log

   # QoS-aware routing
   ./bin/qos > qos_demo.log

   # Network simulation with faults
   ./bin/sim > simulation.log

   # Performance analysis and comparison
   ./bin/analysis > analysis.log

## 3. Run NS2 experiments:

   # Basic MANET
   ns code/wireless_mobility.tcl manet NewReno trace_newreno.tr
   ns code/wireless_mobility.tcl manet Westwood trace_westwood.tr

   # Hidden terminal experiment (RTS/CTS analysis)
   RTSTHRESH=0 ns code/wireless_mobility.tcl hidden UDP trace_hidden_rts_on.tr
   RTSTHRESH=3000 ns code/wireless_mobility.tcl hidden UDP trace_hidden_rts_off.tr

   # Energy-constrained network simulation
   ns code/wireless_mobility.tcl energy NewReno trace_energy.tr

## 4. Generate plots:

   # Plot NS-2 traces (cwnd and throughput)
   python3 report/plot_traces.py trace_newreno.tr trace_westwood.tr

   # Plot convergence comparison
   python3 report/plot_convergence.py --dv dv_advanced.log --ls ls_demo.log

## 5. Advanced analysis:

   # Run comprehensive performance comparison
   ./bin/analysis

   # Generate LaTeX report
   cd report && pdflatex rep.tex

Notes:

- All C++ code uses C++17 features and standard libraries only.
- NS-2 experiments require NS-2.35 installation with wireless modules.
- If TCP/Westwood is unavailable, modify TCL scripts to use Reno or other variants.
- Large trace files should go in `results/` directory, not committed to git.
- Python plotting requires matplotlib: `pip install matplotlib`
- For advanced QoS experiments, ensure NS-2 has DiffServ modules compiled in.