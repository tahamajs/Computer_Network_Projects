Run NS-2 experiments safely (smoke and full modes).

Usage:

1. Perform a smoke run (recommended):
   python3 02_Assignments/CA_phase1/run_experiments.py --smoke
2. Inspect `results_smoke/` for logs, traces and summary CSVs.
3. If smoke run succeeds and resources are available, run the full experiment:
   python3 02_Assignments/CA_phase1/run_experiments.py --full
4. Archive the results outside git (use `results/` for local artifacts; large sets should be stored externally).
5. Run analysis:
   python3 02_Assignments/CA_phase1/analyze_trace.py results_smoke/ --summary

Notes:

- Always run smoke runs before a full run.
- If parallel / long runs are triggered, ensure the machine has sufficient resources and run under a controlled environment (or ask for permission).






















