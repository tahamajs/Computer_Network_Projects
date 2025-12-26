# Phase3 — Wireless AODV & Distance Vector

Folders:

- `code/` — simulation and code (NS-2 TCL scripts, C++ sources)
- `report/` — LaTeX report source
- `description./` — assignment description (this repo)

Quick run:

1. Build Distance Vector:

```
cd Phase3/code
g++ -std=c++17 distance_vector.cpp -o distance_vector
./distance_vector sample_topo.txt --max-iter 50 --poison
```

2. Run NS-2 AODV simulation:

```
ns Phase3/code/phase3_aodv.tcl
```

Notes:

- For mobility experiments, use `setdest` to generate movement patterns and run multiple trials.
- LaTeX build:

```
cd Phase3/report
pdflatex rep.tex
```


















