#!/usr/bin/env python3
"""collect_outputs.py

Automate running the ping and traceroute functions and save outputs to
files under ./outputs/. Useful for preparing screenshots for the assignment.

Usage:
  # Demo mode (no root required) - writes expected-demo outputs
  python3 collect_outputs.py --demo

  # Real mode (run actual functions).
  # If you need sudo for raw sockets, either run this script with sudo OR use --use-sudo
  sudo python3 collect_outputs.py --use-sudo

Outputs are created in: ./outputs/
"""

import os
import subprocess
import argparse
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTDIR = ROOT / "outputs"
OUTDIR.mkdir(exist_ok=True)

PING_HOSTS = [
    ("stackoverflow.com", 4),
    ("cam.ac.uk", 4),
    ("github.com", 4),
    ("booking.com", 4),
]
TR_HOSTS = ["stackoverflow.com", "cam.ac.uk", "github.com", "booking.com"]


def run_command(cmd, use_sudo=False):
    if use_sudo:
        cmd = ["sudo"] + cmd
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        return 1, "", str(e)


def save_output(filename: Path, header: str, stdout: str, stderr: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"# Generated: {ts}\n")
        f.write(header + "\n\n")
        f.write("--- STDOUT ---\n")
        f.write(stdout + "\n")
        f.write("--- STDERR ---\n")
        f.write(stderr + "\n")


def run_ping(host, count, use_sudo=False, demo=False):
    fname = OUTDIR / f"ping_{host.replace('.', '_')}.txt"
    if demo:
        # Use demo_outputs to get expected sample
        cmd = ["python3", "demo_outputs.py"]
        code, out, err = run_command(cmd, use_sudo=False)
        header = f"DEMO: ping {host} (count={count})"
        save_output(fname, header, out, err)
        return fname

    cmd = [
        "python3",
        "-c",
        f"from starter_code_p1 import ping; ping('{host}', count={count})",
    ]
    code, out, err = run_command(cmd, use_sudo=use_sudo)
    header = f"ping {host} (count={count}) | use_sudo={use_sudo} | rc={code}"
    save_output(fname, header, out, err)
    return fname


def run_traceroute(host, use_sudo=False, demo=False):
    fname = OUTDIR / f"traceroute_{host.replace('.', '_')}.txt"
    if demo:
        cmd = ["python3", "demo_outputs.py"]
        code, out, err = run_command(cmd, use_sudo=False)
        header = f"DEMO: traceroute {host}"
        save_output(fname, header, out, err)
        return fname

    cmd = [
        "python3",
        "-c",
        f"from starter_code_p2 import get_route; get_route('{host}')",
    ]
    code, out, err = run_command(cmd, use_sudo=use_sudo)
    header = f"traceroute {host} | use_sudo={use_sudo} | rc={code}"
    save_output(fname, header, out, err)
    return fname


def main():
    p = argparse.ArgumentParser(description="Collect ping/traceroute outputs to files")
    p.add_argument("--use-sudo", action="store_true", help="Prepend sudo to each command")
    p.add_argument("--demo", action="store_true", help="Run demo_outputs instead of real network calls")
    args = p.parse_args()

    is_root = os.name != "posix" or (hasattr(os, "geteuid") and os.geteuid() == 0)
    if args.use_sudo and is_root:
        print("Note: script already running as root - no need for --use-sudo")

    mode = "DEMO" if args.demo else "REAL"
    print(f"Collecting outputs into: {OUTDIR}  (mode={mode}, use_sudo={args.use_sudo})")

    generated = []

    # Pings
    for host, count in PING_HOSTS:
        print(f"Running ping -> {host}")
        f = run_ping(host, count, use_sudo=args.use_sudo, demo=args.demo)
        print("  ->", f)
        generated.append(f)

    # Traceroutes
    for host in TR_HOSTS:
        print(f"Running traceroute -> {host}")
        f = run_traceroute(host, use_sudo=args.use_sudo, demo=args.demo)
        print("  ->", f)
        generated.append(f)

    print("\nDone. Generated files:")
    for f in generated:
        print(" -", f)

    print("\nRecommended screenshot filenames (one per generated file):")
    for f in generated:
        name = f.stem + ".png"
        print(" -", name)

    print("\nNext steps:")
    print(" - Review the files in ./outputs/")
    print(" - Run with sudo (or on another network) to get real responses: sudo python3 collect_outputs.py --use-sudo")


if __name__ == "__main__":
    main()
