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
import csv
import json
import math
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
    queue_sample: float,
) -> Tuple[Path, Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    trace_path = out_dir / f"run{run_id}.tr"
    summary_path = out_dir / f"run{run_id}.txt"
    queue_log_path = out_dir / f"run{run_id}_queue.txt"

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
        "-queuefile",
        str(queue_log_path),
        "-queueSample",
        str(queue_sample),
    ]
    subprocess.run(cmd, check=True)
    return trace_path, summary_path, queue_log_path


def summarize(values: List[float]) -> Dict[str, float]:
    n = len(values)
    if n == 0:
        return {"mean": 0.0, "std": 0.0, "stderr": 0.0, "ci95": 0.0, "count": 0}
    mean = sum(values) / n
    if n > 1:
        var = sum((v - mean) ** 2 for v in values) / (n - 1)
    else:
        var = 0.0
    std = math.sqrt(var)
    stderr = std / math.sqrt(n) if n else 0.0
    ci95 = 1.96 * stderr
    return {"mean": mean, "std": std, "stderr": stderr, "ci95": ci95, "count": n}


def aggregate_metrics(metrics_by_proto: Dict[str, Dict[int, Dict]]) -> Dict:
    """Compute summary stats across runs for each protocol and flow."""
    agg = defaultdict(lambda: defaultdict(dict))
    metrics_keys = ["throughput_bps", "loss_rate", "srtt_seconds"]
    for proto, runs in metrics_by_proto.items():
        for fid in (1, 2):
            for key in metrics_keys:
                values: List[float] = []
                for payload in runs.values():
                    flow_data = payload["flows"].get(fid)
                    if not flow_data:
                        continue
                    val = flow_data.get(key)
                    if val is None:
                        continue
                    values.append(val)
                agg[proto][fid][key] = summarize(values)
    return agg


def maybe_plot(
    metrics_by_proto: Dict[str, Dict[int, Dict]],
    agg: Dict,
    out_dir: Path,
    bin_size: float,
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

    # Aggregate (mean across runs) plots with 95% CI error bars
    for metric_key, ylabel, transform, filename in plot_specs:
        entries: List[Tuple[str, float, float]] = []
        for proto, flows in agg.items():
            for fid, vals in flows.items():
                stats = vals.get(metric_key, {})
                value = stats.get("mean")
                ci = stats.get("ci95", 0.0)
                if value is None:
                    continue
                entries.append((f"{proto} flow{fid}", transform(value), transform(ci)))
        if not entries:
            continue
        entries = sorted(entries, key=lambda t: t[0])
        labels = [label for label, _, _ in entries]
        values = [val for _, val, _ in entries]
        errors = [err for _, _, err in entries]
        xs = list(range(len(entries)))

        plt.figure()
        plt.bar(xs, values, color="#4f81bd", yerr=errors, capsize=4)
        plt.xticks(xs, labels, rotation=30, ha="right")
        plt.ylabel(ylabel)
        plt.title(f"Average {ylabel} (mean ±95% CI)")
        plt.tight_layout()
        avg_filename = filename.replace(".png", "_avg.png")
        plt.savefig(plots_dir / avg_filename, dpi=200)
        plt.close()

    # CDF plots for throughput and RTT using per-run time-sliced data
    def collect_series(metric_key: str, transform) -> Dict[str, List[float]]:
        data = defaultdict(list)
        for proto, runs in metrics_by_proto.items():
            for payload in runs.values():
                for fid_str, flow_data in payload["flows"].items():
                    fid = int(fid_str)
                    if metric_key == "throughput":
                        for point in flow_data.get("throughput_series", []):
                            data[f"{proto} flow{fid}"].append(
                                transform(point["throughput_bps"])
                            )
                    elif metric_key == "rtt":
                        for point in payload.get("rtt_samples", {}).get(fid, []):
                            val = point.get("srtt_seconds")
                            if val is not None:
                                data[f"{proto} flow{fid}"].append(transform(val))
        return data

    cdf_specs = [
        (
            "throughput",
            "Throughput CDF",
            lambda v: v / 1e6,
            "throughput_cdf.png",
            "Mbps",
        ),
        ("rtt", "RTT CDF", lambda v: v * 1000, "rtt_cdf.png", "ms"),
    ]
    for metric_key, title, transform, filename, unit in cdf_specs:
        data = collect_series(metric_key, transform)
        if not data:
            continue
        plt.figure()
        for label, values in data.items():
            if not values:
                continue
            plt.hist(
                values,
                bins=50,
                density=True,
                cumulative=True,
                histtype="step",
                label=label,
            )
        plt.xlabel(f"{metric_key.upper()} ({unit})")
        plt.ylabel("CDF")
        plt.title(title)
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.legend()
        plt.tight_layout()
        plt.savefig(plots_dir / filename, dpi=200)
        plt.close()

    # Time-series plots (average across runs) for throughput and RTT
    def average_time_series(
        data_points: List[Tuple[float, float]],
    ) -> Dict[float, List[float]]:
        buckets: Dict[float, List[float]] = defaultdict(list)
        for t, val in data_points:
            buckets[t].append(val)
        return {t: sum(vals) / len(vals) for t, vals in buckets.items()}

    # Throughput time series
    ts_data = defaultdict(list)
    for proto, runs in metrics_by_proto.items():
        for payload in runs.values():
            for fid_str, flow_data in payload["flows"].items():
                fid = int(fid_str)
                for point in flow_data.get("throughput_series", []):
                    ts_data[f"{proto} flow{fid}"].append(
                        (point["t"], point["throughput_bps"] / 1e6)
                    )
    if ts_data:
        plt.figure()
        for label, points in ts_data.items():
            averaged = average_time_series(points)
            xs = sorted(averaged.keys())
            ys = [averaged[x] for x in xs]
            plt.plot(xs, ys, label=label)
        plt.xlabel(f"Time (s) [bin={bin_size}s]")
        plt.ylabel("Throughput (Mbps)")
        plt.title("Throughput over time (avg across runs)")
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.legend()
        plt.tight_layout()
        plt.savefig(plots_dir / "throughput_timeseries.png", dpi=200)
        plt.close()

    # RTT time series
    rtt_ts = defaultdict(list)
    for proto, runs in metrics_by_proto.items():
        for payload in runs.values():
            for fid, samples in payload.get("rtt_samples", {}).items():
                for point in samples:
                    rtt_ts[f"{proto} flow{fid}"].append(
                        (point["t"], point["srtt_seconds"] * 1000)
                    )
    if rtt_ts:
        plt.figure()
        for label, points in rtt_ts.items():
            averaged = average_time_series(points)
            xs = sorted(averaged.keys())
            ys = [averaged[x] for x in xs]
            plt.plot(xs, ys, label=label)
        plt.xlabel("Time (s)")
        plt.ylabel("Smoothed RTT (ms)")
        plt.title("RTT over time (avg across runs)")
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.legend()
        plt.tight_layout()
        plt.savefig(plots_dir / "rtt_timeseries.png", dpi=200)
        plt.close()

    # Queue length time series (core R1->R2)
    queue_ts = defaultdict(list)
    for proto, runs in metrics_by_proto.items():
        for payload in runs.values():
            for point in payload.get("queue_samples", []):
                queue_ts[proto].append((point["t"], point["qlen"]))
    if queue_ts:
        plt.figure()
        for label, points in queue_ts.items():
            averaged = average_time_series(points)
            xs = sorted(averaged.keys())
            ys = [averaged[x] for x in xs]
            plt.plot(xs, ys, label=f"{label} avg qlen")
        plt.xlabel(f"Time (s) [queue sample interval]")
        plt.ylabel("Queue length (packets)")
        plt.title("Core queue occupancy over time")
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.legend()
        plt.tight_layout()
        plt.savefig(plots_dir / "queue_timeseries.png", dpi=200)
        plt.close()

    # Queue drops over time
    queue_drops = defaultdict(list)
    for proto, runs in metrics_by_proto.items():
        for payload in runs.values():
            for point in payload.get("queue_samples", []):
                queue_drops[proto].append((point["t"], point["drops"]))
    if queue_drops:
        plt.figure()
        for label, points in queue_drops.items():
            averaged = average_time_series(points)
            xs = sorted(averaged.keys())
            ys = [averaged[x] for x in xs]
            plt.plot(xs, ys, label=f"{label} drops")
        plt.xlabel("Time (s)")
        plt.ylabel("Cumulative drops (packets)")
        plt.title("Core queue drops over time")
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.legend()
        plt.tight_layout()
        plt.savefig(plots_dir / "queue_drops.png", dpi=200)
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
    parser.add_argument(
        "--bin-size",
        type=float,
        default=1.0,
        help="Time bin (s) for throughput/drop time series.",
    )
    parser.add_argument(
        "--queue-sample",
        type=float,
        default=0.1,
        help="Queue sampling interval (s) for core link monitoring.",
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
    parser.add_argument(
        "--is-smoke",
        action="store_true",
        help="Run a quick smoke test (1 run, 100s simtime).",
    )
    return parser


def main() -> None:
    args = build_arg_parser().parse_args()

    if args.is_smoke:
        args.runs = 1
        args.simtime = 100.0
        args.out = Path("results_smoke")

    if args.is_smoke:
        args.runs = 1
        args.simtime = 100.0
        args.out = Path("results_smoke")
    root = Path(__file__).parent.resolve()
    sim_script = root / "tcp_dumbbell.tcl"
    out_root = root.parent / args.out

    if not args.skip_sim:
        ensure_ns_available(args.ns_path)
        print(f"Running simulations into {out_root} ...")
        for proto in PROTOCOLS:
            for run_id in range(1, args.runs + 1):
                proto_dir = out_root / proto
                print(f"  [{proto}] run {run_id}")
                run_simulation(
                    args.ns_path,
                    sim_script,
                    proto,
                    run_id,
                    args.simtime,
                    proto_dir,
                    args.queue_sample,
                )

    metrics_by_proto: Dict[str, Dict[int, Dict]] = defaultdict(dict)
    for proto in PROTOCOLS:
        for run_id in range(1, args.runs + 1):
            trace_path = out_root / proto / f"run{run_id}.tr"
            summary_path = out_root / proto / f"run{run_id}.txt"
            queue_log_path = out_root / proto / f"run{run_id}_queue.txt"
            # tcp_dumbbell.tcl writes RTT samples to "<summaryfile>.rtt"
            # (e.g., "run1.txt.rtt"), not "run1.rtt".
            rtt_log_path = Path(str(summary_path) + ".rtt")
            if not trace_path.exists():
                print(f"Skipping missing trace {trace_path}")
                continue
            metrics = analyze_trace.run(
                trace_path,
                summary_path,
                args.simtime,
                out_root / proto / f"run{run_id}_metrics.json",
                rtt_log_path,
                queue_log_path,
                args.bin_size,
            )
            metrics_by_proto[proto][run_id] = metrics

    agg = aggregate_metrics(metrics_by_proto)
    aggregate_path = out_root / "aggregate.json"
    aggregate_path.write_text(json.dumps(agg, indent=2))
    print(f"Wrote aggregate metrics to {aggregate_path}")

    maybe_plot(metrics_by_proto, agg, out_root, args.bin_size)

    # CSV exports
    csv_dir = out_root / "csv"
    csv_dir.mkdir(parents=True, exist_ok=True)
    per_run_csv = csv_dir / "per_run_metrics.csv"
    with per_run_csv.open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(
            [
                "protocol",
                "run",
                "flow",
                "throughput_bps",
                "srtt_seconds",
                "loss_rate",
            ]
        )
        for proto, runs in metrics_by_proto.items():
            for run_id, payload in runs.items():
                for fid_str, flow_data in payload["flows"].items():
                    writer.writerow(
                        [
                            proto,
                            run_id,
                            fid_str,
                            flow_data.get("throughput_bps"),
                            flow_data.get("srtt_seconds"),
                            flow_data.get("loss_rate"),
                        ]
                    )

    agg_csv = csv_dir / "aggregate_metrics.csv"
    with agg_csv.open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(
            [
                "protocol",
                "flow",
                "metric",
                "mean",
                "std",
                "stderr",
                "ci95",
                "count",
            ]
        )
        for proto, flows in agg.items():
            for fid, metrics in flows.items():
                for metric, stats in metrics.items():
                    writer.writerow(
                        [
                            proto,
                            fid,
                            metric,
                            stats.get("mean"),
                            stats.get("std"),
                            stats.get("stderr"),
                            stats.get("ci95"),
                            stats.get("count"),
                        ]
                    )

    # Throughput time-series CSV
    ts_csv = csv_dir / "throughput_timeseries.csv"
    with ts_csv.open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["protocol", "run", "flow", "t", "throughput_bps"])
        for proto, runs in metrics_by_proto.items():
            for run_id, payload in runs.items():
                for fid_str, flow_data in payload["flows"].items():
                    for point in flow_data.get("throughput_series", []):
                        writer.writerow(
                            [
                                proto,
                                run_id,
                                fid_str,
                                point["t"],
                                point["throughput_bps"],
                            ]
                        )

    rtt_csv = csv_dir / "rtt_samples.csv"
    with rtt_csv.open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["protocol", "run", "flow", "t", "srtt_seconds"])
        for proto, runs in metrics_by_proto.items():
            for run_id, payload in runs.items():
                for fid, samples in payload.get("rtt_samples", {}).items():
                    for point in samples:
                        writer.writerow(
                            [proto, run_id, fid, point["t"], point["srtt_seconds"]]
                        )

    queue_csv = csv_dir / "queue_samples.csv"
    with queue_csv.open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["protocol", "run", "t", "qlen", "drops"])
        for proto, runs in metrics_by_proto.items():
            for run_id, payload in runs.items():
                for point in payload.get("queue_samples", []):
                    writer.writerow(
                        [proto, run_id, point["t"], point["qlen"], point["drops"]]
                    )

    # Generate LaTeX table for aggregate means
    table_path = out_root / "summary_table.tex"
    with table_path.open("w") as fh:
        fh.write("\\begin{tabular}{lccc}\n")
        fh.write("\\toprule\n")
        fh.write("Protocol/Flow & Throughput (Mb/s) & RTT (ms) & Loss (\\%)\\\\\n")
        fh.write("\\midrule\n")
        for proto in sorted(agg.keys()):
            for fid in sorted(agg[proto].keys()):
                stats = agg[proto][fid]
                thr = stats.get("throughput_bps", {}).get("mean", 0.0) / 1e6
                rtt = stats.get("srtt_seconds", {}).get("mean", 0.0) * 1000
                loss = stats.get("loss_rate", {}).get("mean", 0.0) * 100
                fh.write(
                    f"{proto} / flow {fid} & {thr:.3f} & {rtt:.3f} & {loss:.3f}\\\\\n"
                )
        fh.write("\\bottomrule\n")
        fh.write("\\end{tabular}\n")

    print(f"CSV exports written to {csv_dir}")
    print(f"LaTeX summary table written to {table_path}")


if __name__ == "__main__":
    main()
