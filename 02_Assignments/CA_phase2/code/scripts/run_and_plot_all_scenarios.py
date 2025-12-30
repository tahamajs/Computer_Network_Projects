#!/usr/bin/env python3
import os, subprocess, sys, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE_DIR = os.path.join(ROOT, "code")
NS_BIN = os.environ.get("NS_PATH") or os.path.join(ROOT, "ns-allinone-2.36.rc2", "ns-2.36", "ns")

def update_tcl(scn):
    tcl = os.path.join(CODE_DIR, "project2.tcl")
    txt = open(tcl).read()
    txt2 = __import__("re").sub(r"set\s+SCENARIO\s+\d+", f"set SCENARIO {scn}", txt)
    open(tcl,"w").write(txt2)

def run_ns_and_save(scn):
    print(f"Running scenario {scn} ...")
    update_tcl(scn)
    # run ns
    proc = subprocess.run([NS_BIN, os.path.join(CODE_DIR,"project2.tcl")], cwd=CODE_DIR)
    if proc.returncode != 0:
        raise SystemExit("NS failed")
    # move trace
    out_tr = os.path.join(CODE_DIR, "out.tr")
    trace_dest = os.path.join(CODE_DIR, f"out_s{scn}.tr")
    shutil.copy(out_tr, trace_dest)
    # run awk analysis
    awk = os.path.join(CODE_DIR, "analysis.awk")
    resfile = os.path.join(CODE_DIR, f"{['tcp_only','uncontrolled_udp','controlled_udp'][scn]}_results.txt")
    subprocess.run(["awk", "-f", awk, trace_dest], cwd=CODE_DIR, stdout=open(resfile,"w"))
    print("Done ->", trace_dest, resfile)
    return trace_dest, resfile

def generate_plots_for_trace(trace):
    # call generator with trace path as arg
    gen = os.path.join(CODE_DIR, "scripts", "generate_extra_plots.py")
    env = os.environ.copy()
    subprocess.run([sys.executable, gen, trace], cwd=CODE_DIR, env=env)

def main():
    scenarios = [0,1,2]
    traces = []
    for sc in scenarios:
        trace, res = run_ns_and_save(sc)
        traces.append(trace)
        generate_plots_for_trace(trace)
    # Finally regenerate comparative plots using results files
    subprocess.run([sys.executable, os.path.join(CODE_DIR,"scripts","generate_all_plots.py")], cwd=CODE_DIR)
    print("All done.")

if __name__ == '__main__':
    main()

