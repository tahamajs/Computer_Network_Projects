Project: CA_phase2 — TCP-Friendly UDP (TFRC-like) Implementation
===============================================================

Overview
--------
This project demonstrates a TFRC-like (TCP-Friendly Rate Control) mechanism implemented at the Tcl/NS-2 level with extensive analysis tools and visualizations. It contains:

- NS-2 simulation: `code/project2.tcl`
- Trace analysis: `code/analyze.awk`
- Python plotting scripts: `code/plot_*.py` and `code/generate_all_plots.py`
- Generated plots: `code/plots/` (PNG and PDF)
- Report: `report/report.tex` (IEEE format) and `report/references.bib`

This README documents each part of the project and explains how they work together so a reader can fully understand the concepts and reproduce the experiments.

1) Report (`02_Assignments/CA_phase2/report/`)
------------------------------------------------
- `report.tex` — Full IEEE conference-style report containing:
  - Abstract, Introduction, Theoretical Foundation (AIMD, TFRC, fairness)
  - Implementation Methodology (topology, parameters)
  - Results and Analysis (throughput, loss, fairness, delay)
  - Comprehensive visualizations embedded via `\includegraphics{../code/plots/...}`
  - Appendix with line-by-line TCL explanation, glossary, reproducibility, data formats, scripts reference, troubleshooting, and extension ideas.
- `references.bib` — Bibliography used by the paper.

Purpose:
- Explains theory, documents experiments, interprets plots, and teaches the reader how TFRC/AIMD works.

2) NS-2 Simulation (`02_Assignments/CA_phase2/code/project2.tcl`)
-----------------------------------------------------------------
Key components:
- Scenario selection (`SCENARIO`): 0 = TCP only, 1 = TCP + uncontrolled UDP, 2 = TCP + TCP-friendly UDP.
- Topology: Dumbbell topology with access links (10 Mb, 2 ms) and a bottleneck link (2 Mb, 20 ms), queue limit 20.
- TCP flow: Agent/TCP + TCPSink + FTP app (class_ 1).
- UDP flow: Agent/UDP + LossMonitor + Application/Traffic/CBR (class_ 2). Initial rate = 1.5 Mb.
- TFRC-like control (Tcl-level):
  - Variables: `current_rate`, `check_interval`, `last_bytes`.
  - `tcp_friendly_behavior` proc:
    - Read `LossMonitor` bytes to compute received throughput.
    - If throughput < 90% of `current_rate`: multiplicative decrease `current_rate *= 0.85`.
    - Else: additive increase `current_rate += 0.01*current_rate`.
    - Apply new rate to CBR: `$cbr set rate_ $current_rate`.
    - Log rate changes to `udp_rate_log.txt`.
  - Scheduled every `check_interval` (100 ms).

Logging:
- `out.tr`, `out.nam`: NS-2 traces and NAM file.
- `udp_rate_log.txt`: time, old_rate, new_rate, throughput, action (DECREASE/INCREASE).
- `tcp_cwnd_log.txt`: TCP cwnd over time (when available).
- `queue_occupancy.txt`: bottleneck queue occupancy.
- `throughput_data.txt`: simplified dump of measured rates (used for plotting).

Execution:
- Use the local NS-2 binary: `ns-2.36/ns project2.tcl` (or your system ns).

3) Trace Analysis (`02_Assignments/CA_phase2/code/analyze.awk`)
-------------------------------------------------------------
Purpose:
- Parse `out.tr` and compute per-flow throughput, packet drops, average delay, and Jain's fairness index.

Format expectations:
- NS-2 trace fields: event, time, from, to, pkt_type, pkt_size, flags, fid, ...
- Assumes TCP fid=1, UDP fid=2 (set in Tcl via `class_`).

Outputs:
- Printed summary (duration, per-flow throughput in Mbps, drops, JFI, average delay).

4) Plotting & Visualization (`02_Assignments/CA_phase2/code/plot_*.py`)
----------------------------------------------------------------------
Scripts:
- `plot_rate_adaptation.py`: plots UDP send rate vs received throughput, highlights AIMD events, outputs `code/plots/udp_rate_adaptation.{png,pdf}`.
- `plot_throughput_comparison.py`: bar chart of throughput across scenarios → `code/plots/throughput_comparison.{png,pdf}`.
- `plot_fairness_analysis.py`: JFI visualization with interpretation → `code/plots/fairness_analysis.{png,pdf}`.
- `plot_packet_loss.py`: packet drops plot (log-scale if appropriate) → `code/plots/packet_loss_analysis.{png,pdf}`.
- `plot_delay_analysis.py`: average end-to-end delays across scenarios → `code/plots/delay_analysis.{png,pdf}`.
- `generate_all_plots.py`: master script; checks dependencies, runs all plot scripts, and lists generated outputs.

Notes:
- Each Python script uses `Path(__file__).resolve().parent` to find logs adjacent to the scripts and writes outputs to `code/plots/` so paths are robust.
- High-resolution PNGs (300 DPI) and vector PDFs are produced for publication quality.

5) Output Files & Where to Find Them
------------------------------------
- Traces & logs: `02_Assignments/CA_phase2/code/`:
  - `out.tr`, `out.nam`, `udp_rate_log.txt`, `tcp_cwnd_log.txt`, `queue_occupancy.txt`, `throughput_data.txt`
- Plots: `02_Assignments/CA_phase2/code/plots/`:
  - `udp_rate_adaptation.png/.pdf`
  - `throughput_comparison.png/.pdf`
  - `fairness_analysis.png/.pdf`
  - `packet_loss_analysis.png/.pdf`
  - `delay_analysis.png/.pdf`
- Report: `02_Assignments/CA_phase2/report/report.tex` (includes `../code/plots/...`)

6) Reproducibility Checklist
----------------------------
1. Ensure NS-2 is installed or use provided ns binary.
2. In `code/`, run:
   - `../ns-allinone-2.36.rc2/ns-2.36/ns project2.tcl` (or `ns project2.tcl`)
3. Run plots:
   - `python3 generate_all_plots.py`
4. Compile the report (from `report/`):
   - `pdflatex report.tex && bibtex report && pdflatex report.tex && pdflatex report.tex`

7) Troubleshooting Quick Tips
-----------------------------
- If LaTeX complains about missing images: run the plot generator first or check `code/plots/`.
- If NS-2 binary not found: update the path in `run_complete_analysis.sh` or use system `ns`.
- If Python modules missing: `pip3 install matplotlib numpy`.
- If AWK script fails: ensure `out.tr` exists and uses expected NS-2 trace format.

8) Extension Ideas (for readers)
--------------------------------
- Parameter sweeps: vary β and α to study convergence/oscillation tradeoffs.
- Multi-UDP flows: extend to multiple controlled/uncontrolled UDP flows.
- Heterogeneous RTTs: evaluate fairness under asymmetric latency.
- Implement a C++ NS-2 agent for TFRC for production experiments.

Contact & License
-----------------
For questions or help reproducing the experiments, contact the course instructor or the project maintainer listed in the report.

