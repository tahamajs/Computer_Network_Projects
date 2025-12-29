#!/usr/bin/env python3
from pathlib import Path
import subprocess
import sys

SCRIPTS = [
    'plot_rate_adaptation.py',
    'plot_throughput_comparison.py',
    'plot_fairness_analysis.py',
    'plot_packet_loss.py',
    'plot_delay_analysis.py'
]

def run_script(script_name):
    base = Path(__file__).resolve().parent
    script = base / script_name
    if not script.exists():
        print(f"Missing: {script}")
        return False
    print(f"Running {script_name}...")
    res = subprocess.run([sys.executable, str(script)], cwd=str(base.parent))
    return res.returncode == 0

def main():
    print("Generating all plots (scripts located in code/scripts/).")
    success = True
    for s in SCRIPTS:
        ok = run_script(s)
        success = success and ok
    if success:
        print("All plots generated.")
    else:
        print("Some plots failed. Check output above.")

if __name__ == '__main__':
    main()

