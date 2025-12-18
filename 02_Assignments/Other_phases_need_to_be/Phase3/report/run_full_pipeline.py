#!/usr/bin/env python3
"""
Run full Phase3 pipeline end-to-end (synthetic traces -> parse -> plots -> ML)
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CODE_TRACES = ROOT.parent / "code" / "traces"
CODE_TRACES.mkdir(parents=True, exist_ok=True)


def run(cmd, cwd=None):
    print(f"Running: {' '.join(cmd)} (cwd={cwd})")
    p = subprocess.Popen(
        cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    for line in p.stdout:
        print(line, end="")
    p.wait()
    if p.returncode != 0:
        raise SystemExit(f"Command failed: {' '.join(cmd)} (exit {p.returncode})")


try:
    # 1) Generate synthetic traces
    run(
        [
            sys.executable,
            str(ROOT / "generate_synthetic_traces.py"),
            "--speeds",
            "0",
            "5",
            "10",
            "20",
            "--seeds",
            "1",
            "2",
            "3",
            "--sim-time",
            "200",
            "--output-dir",
            str(CODE_TRACES),
        ],
        cwd=str(ROOT),
    )

    # 2) Parse traces -> results.csv
    run(
        [sys.executable, str(ROOT / "parse_traces.py"), str(CODE_TRACES), "200"],
        cwd=str(ROOT),
    )

    # 3) Generate plots
    run(
        [
            sys.executable,
            str(ROOT / "generate_plots.py"),
            "--results",
            "results.csv",
            "--output-dir",
            str(ROOT),
        ],
        cwd=str(ROOT),
    )

    # 4) Run ML analyzer
    run(
        [
            sys.executable,
            str(ROOT / "ml_performance_analyzer.py"),
            "--data",
            str(ROOT / "results.csv"),
        ],
        cwd=str(ROOT),
    )

    print("\nFull pipeline completed successfully. Outputs in:", ROOT)
except SystemExit as e:
    print("Pipeline failed:", e)
    sys.exit(1)
except Exception as e:
    print("Error during pipeline:", e)
    sys.exit(1)

