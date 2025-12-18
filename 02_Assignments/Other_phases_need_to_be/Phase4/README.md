# Phase4 — Wireless Cross-Layer Dynamics & Control Plane

Contents:

- `description/desc.md` — assignment spec and run instructions.
- `code/wireless_mobility.tcl` — NS2 TCL scenario (two-ray + error model).
- `code/distance_vector.cpp` — C++ DV daemon and simple simulator.
- `report/rep.tex` — LaTeX report template.

Quick commands:

1. Compile C++ simulator:

   mkdir -p bin
   g++ -std=c++17 -O2 code/distance_vector.cpp -o bin/dv
   ./bin/dv > dv.log

2. Run NS2 experiments:

   ns code/wireless_mobility.tcl NewReno trace_newreno.tr
   ns code/wireless_mobility.tcl Westwood trace_westwood.tr

Notes:

- If TCP/Westwood is not available in your NS-2 build, enable or recompile NS-2 with Westwood support, or change the TCP agent type accordingly.
- Place large trace outputs in `results/` and do not commit them.

