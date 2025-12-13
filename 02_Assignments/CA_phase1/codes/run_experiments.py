"""
Orchestrate the CA_phase1 TCP comparison:
 - Runs NS-2 simulations for Tahoe, Reno and Vegas (10 repetitions each by default)
 - Parses traces to extract throughput, RTT (from NS summary) and loss metrics
 - Emits per-run JSON metrics and aggregate plots for the three required graphs

Example:
    python3 run_experiments.py --runs 10 --simtime 1000

If NS-2 is not installed or accessible as `ns`, use --skip-sim to only re-parse
existing traces and --ns-path to point to a custom binary.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

import analyze_trace

PROTOCOLS = ["Tahoe", "Reno", "Vegas"]


def ensure_ns_available(ns_path: str) -> None:
    if not shutil.which(ns_path):
        raise RuntimeError(
            f"NS-2 binary '{ns_path}' not found. Install ns-2.35 and ensure it is on PATH, "
            "or pass --skip-sim to only aggregate existing traces."
        )


def run_simulation(
    ns_path: str,
    sim_script: Path,
    proto: str,
    run_id: int,
    simtime: float,
    out_dir: Path,
) -> Tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    trace_path = out_dir / f"run{run_id}.tr"
    summary_path = out_dir / f"run{run_id}.txt"

    seed = 1000 + run_id  # deterministic but distinct seeds
    cmd = [
        ns_path,
        str(sim_script),
        "-proto",
        proto,
        "-run",
        str(run_id),
        "-seed",
        str(seed),
        "-simtime",
        str(simtime),
        "-trace",
        str(trace_path),
        "-summary",
        str(summary_path),
    ]
    subprocess.run(cmd, check=True)
    return trace_path, summary_path


def aggregate_metrics(metrics_by_proto: Dict[str, Dict[int, Dict]]) -> Dict:
    """Compute averages across runs for each protocol and flow."""
    agg = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
    counts = defaultdict(lambda: defaultdict(int))

    for proto, runs in metrics_by_proto.items():
        for run_id, payload in runs.items():
            for fid_str, flow_data in payload["flows"].items():
                fid = int(fid_str)
                agg[proto][fid]["throughput_bps"] += flow_data["throughput_bps"]
                agg[proto][fid]["loss_rate"] += flow_data["loss_rate"]
                srtt = flow_data.get("srtt_seconds")
                if srtt is not None:
                    agg[proto][fid]["srtt_seconds"] += srtt
                counts[proto][fid] += 1

    # Normalize
    for proto in agg:
        for fid in agg[proto]:
            count = counts[proto][fid]
            if count == 0:
                continue
            for key in list(agg[proto][fid].keys()):
                agg[proto][fid][key] /= count
    return agg


def maybe_plot(
    metrics_by_proto: Dict[str, Dict[int, Dict]], agg: Dict, out_dir: Path
) -> None:
    try:
        import matplotlib.pyplot as plt  # type: ignore
    except Exception:
        print("matplotlib not available; skipping plot generation.")
        return

    def collect(metric_key: str) -> Dict[str, List[Tuple[int, float]]]:
        data = defaultdict(list)
        for proto, runs in metrics_by_proto.items():
            for run_id, payload in runs.items():
                for fid_str, flow_data in payload["flows"].items():
                    fid = int(fid_str)
                    value = flow_data.get(metric_key)
                    if value is None:
                        continue
                    data[f"{proto} flow{fid}"].append((run_id, value))
        # sort by run id
        for k in data:
            data[k] = sorted(data[k], key=lambda t: t[0])
        return data

    plots_dir = out_dir / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)

    plot_specs = [
        ("throughput_bps", "Throughput (Mbps)", lambda v: v / 1e6, "throughput.png"),
        ("srtt_seconds", "Smoothed RTT (ms)", lambda v: v * 1000, "rtt.png"),
        ("loss_rate", "Packet loss (percent)", lambda v: v * 100, "loss.png"),
    ]

    # Per-run plots (existing behaviour)
    for metric_key, ylabel, transform, filename in plot_specs:
        data = collect(metric_key)
        if not data:
            continue
        plt.figure()
        for label, series in data.items():
            xs = [x for x, _ in series]
            ys = [transform(y) for _, y in series]
            plt.plot(xs, ys, marker="o", label=label)
        plt.xlabel("Run")
        plt.ylabel(ylabel)
        plt.legend()
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.tight_layout()
        plt.savefig(plots_dir / filename, dpi=200)
        plt.close()

    # Aggregate (mean across runs) plots
    for metric_key, ylabel, transform, filename in plot_specs:
        entries: List[Tuple[str, float]] = []
        for proto, flows in agg.items():
            for fid, vals in flows.items():
                value = vals.get(metric_key)
                if value is None:
                    continue
                entries.append((f"{proto} flow{fid}", transform(value)))
        if not entries:
            continue
        entries = sorted(entries, key=lambda t: t[0])
        labels = [label for label, _ in entries]
        values = [val for _, val in entries]
        xs = list(range(len(entries)))

        plt.figure()
        plt.bar(xs, values, color="#4f81bd")
        plt.xticks(xs, labels, rotation=30, ha="right")
        plt.ylabel(ylabel)
        plt.title(f"Average {ylabel} (10 runs)")
        plt.tight_layout()
        avg_filename = filename.replace(".png", "_avg.png")
        plt.savefig(plots_dir / avg_filename, dpi=200)
        plt.close()


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run NS-2 experiments and build plots for CA_phase1."
    )
    parser.add_argument(
        "--runs", type=int, default=10, help="Number of repetitions per protocol."
    )
    parser.add_argument(
        "--simtime", type=float, default=1000.0, help="Simulation time in seconds."
    )
    parser.add_argument("--ns-path", default="ns", help="Path to the ns executable.")
    parser.add_argument(
        "--skip-sim",
        action="store_true",
        help="Skip running NS-2; only aggregate existing traces.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("results"),
        help="Output directory for traces and plots.",
    )
    return parser


def main() -> None:
    args = build_arg_parser().parse_args()
    root = Path(__file__).parent.resolve()
    sim_script = root / "tcp_dumbbell.tcl"
    out_root = root / args.out

    if not args.skip_sim:
        ensure_ns_available(args.ns_path)
        print(f"Running simulations into {out_root} ...")
        for proto in PROTOCOLS:
            for run_id in range(1, args.runs + 1):
                proto_dir = out_root / proto
                print(f"  [{proto}] run {run_id}")
                run_simulation(
                    args.ns_path, sim_script, proto, run_id, args.simtime, proto_dir
                )

    metrics_by_proto: Dict[str, Dict[int, Dict]] = defaultdict(dict)
    for proto in PROTOCOLS:
        for run_id in range(1, args.runs + 1):
            trace_path = out_root / proto / f"run{run_id}.tr"
            summary_path = out_root / proto / f"run{run_id}.txt"
            if not trace_path.exists():
                print(f"Skipping missing trace {trace_path}")
                continue
            metrics = analyze_trace.run(
                trace_path,
                summary_path,
                args.simtime,
                out_root / proto / f"run{run_id}_metrics.json",
            )
            metrics_by_proto[proto][run_id] = metrics

    agg = aggregate_metrics(metrics_by_proto)
    aggregate_path = out_root / "aggregate.json"
    aggregate_path.write_text(json.dumps(agg, indent=2))
    print(f"Wrote aggregate metrics to {aggregate_path}")

    maybe_plot(metrics_by_proto, agg, out_root)


if __name__ == "__main__":
    main()
