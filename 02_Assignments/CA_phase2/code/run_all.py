#!/usr/bin/env python3
import os
import re
import sys
import shutil
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
TCL_FILE = os.path.join(ROOT, "project2.tcl")
AWK_FILE = os.path.join(ROOT, "analysis.awk")
NS_CANDIDATES = [
    os.environ.get("NS_PATH"),
    os.path.join(os.path.dirname(ROOT), "ns-allinone-2.36.rc2", "ns-2.36", "ns"),
    "ns",
]


def find_ns():
    for p in NS_CANDIDATES:
        if not p:
            continue
        if shutil.which(p) or os.path.isfile(p):
            return p
    return None


def update_tcl_scenario(scenario_num):
    with open(TCL_FILE, "r") as f:
        content = f.read()
    new = re.sub(r"set\s+SCENARIO\s+\d+", f"set SCENARIO {scenario_num}", content)
    with open(TCL_FILE, "w") as f:
        f.write(new)
    print(f"Configured {os.path.basename(TCL_FILE)} -> SCENARIO {scenario_num}")


def run_ns(ns_bin):
    print("Running NS-2:", ns_bin, TCL_FILE)
    # run in ROOT so out.tr and logs land there
    proc = subprocess.run([ns_bin, TCL_FILE], cwd=ROOT)
    return proc.returncode == 0


def run_awk():
    out_tr = os.path.join(ROOT, "out.tr")
    if not os.path.exists(out_tr):
        print("ERROR: out.tr not found, NS-2 did not produce trace.")
        return False
    cmd = ["awk", "-f", AWK_FILE, out_tr]
    # We will capture output and write to appropriate files in caller
    proc = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, text=True)
    return proc


def write_results(content, filename):
    path = os.path.join(ROOT, filename)
    with open(path, "w") as f:
        f.write(content)
    print(f"Wrote {path}")


def generate_plots():
    gen = os.path.join(ROOT, "scripts", "generate_all_plots.py")
    if os.path.exists(gen):
        return subprocess.run([sys.executable, gen], cwd=ROOT).returncode == 0
    # fallback: call individual scripts in scripts/
    scripts = [
        "plot_rate_adaptation.py",
        "plot_throughput_comparison.py",
        "plot_fairness_analysis.py",
        "plot_packet_loss.py",
        "plot_delay_analysis.py",
    ]
    success = True
    for s in scripts:
        path = os.path.join(ROOT, "scripts", s)
        if os.path.exists(path):
            r = subprocess.run([sys.executable, path], cwd=ROOT)
            success = success and (r.returncode == 0)
    return success


def main():
    if not os.path.exists(TCL_FILE) or not os.path.exists(AWK_FILE):
        print("ERROR: Missing project2.tcl or analysis.awk in code directory.")
        sys.exit(1)

    ns_bin = find_ns()
    if not ns_bin:
        print(
            "ERROR: NS-2 binary not found. Set NS_PATH env or install ns in expected location."
        )
        sys.exit(1)
    print("Using NS binary:", ns_bin)

    scenarios = [
        (0, "tcp_only_results.txt"),
        (1, "uncontrolled_udp_results.txt"),
        (2, "controlled_udp_results.txt"),
    ]

    for scen, outname in scenarios:
        update_tcl_scenario(scen)
        ok = run_ns(ns_bin)
        if not ok:
            print(f"NS-2 failed for scenario {scen}")
            sys.exit(1)
        proc = run_awk()
        if not proc:
            print("AWK run failed")
            sys.exit(1)
        write_results(proc.stdout, outname)
        print(f"--- Scenario {scen} complete ---\n")

    print("All scenarios processed. Generating plots...")
    ok = generate_plots()
    if not ok:
        print("Warning: plot generation reported errors.")
    else:
        print("Plots generated in 'plots/' directory.")


if __name__ == "__main__":
    main()
