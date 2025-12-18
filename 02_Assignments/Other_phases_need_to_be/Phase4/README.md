# Phase4 — Wireless Cross-Layer Dynamics & Control Plane

Contents:

- `description/desc.md` — assignment spec and run instructions.
- `code/wireless_mobility.tcl` — NS2 TCL scenario (two-ray + error model, hidden-terminal, energy modes).
- `code/distance_vector.cpp` — C++ DV daemon and simulator (Poison Reverse + Hold-Down).
- `code/link_state.cpp` — C++ Link State daemon (LSP flooding + Dijkstra).
- `report/rep.tex` — LaTeX report template.

Quick commands:

1. Compile C++ simulators:

   mkdir -p bin
   g++ -std=c++17 -O2 code/distance_vector.cpp -o bin/dv
   ./bin/dv > dv.log

   g++ -std=c++17 -O2 code/link_state.cpp -o bin/ls
   ./bin/ls > ls.log

2. Run NS2 experiments:

   # MANET (default, TCP NewReno or Westwood)

   ns code/wireless_mobility.tcl manet NewReno trace_newreno.tr
   ns code/wireless_mobility.tcl manet Westwood trace_westwood.tr

   # Hidden terminal experiment (set RTSTHRESH env var to 0 or 3000)

   RTSTHRESH=0 ns code/wireless_mobility.tcl hidden UDP trace_hidden_rts_on.tr
   RTSTHRESH=3000 ns code/wireless_mobility.tcl hidden UDP trace_hidden_rts_off.tr

   # Energy / node-death simulation

   ns code/wireless_mobility.tcl energy NewReno trace_energy.tr

Notes:

- If TCP/Westwood is not available in your NS-2 build, enable or recompile NS-2 with Westwood support, or change the TCP agent type accordingly.
- Place large trace outputs in `results/` and do not commit them.
