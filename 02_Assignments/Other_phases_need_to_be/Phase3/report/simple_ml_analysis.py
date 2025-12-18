#!/usr/bin/env python3
"""
Lightweight ML analysis (no scikit-learn) for results.csv
Saves ml_analysis_summary.json with basic models and anomaly stats.
"""
import csv
from pathlib import Path
import numpy as np
import json

path = Path("results.csv")
if not path.exists():
    raise SystemExit("results.csv not found")

rows = []
with path.open() as f:
    reader = csv.DictReader(f)
    for r in reader:
        try:
            r2 = r.copy()
            r2["speed"] = None if r["speed"] == "NA" else float(r["speed"])
            r2["avg_pdr"] = float(r.get("avg_pdr", 0) or 0)
            r2["avg_delay"] = float(r.get("avg_delay", 0) or 0)
            rows.append(r2)
        except Exception:
            continue

# Aggregate by speed
groups = {}
for r in rows:
    s = r["speed"]
    if s is None:
        continue
    groups.setdefault(int(s), []).append(r)

summary = {"per_speed": {}, "overall": {}}
speeds = sorted(groups.keys())
for s in speeds:
    grp = groups[s]
    pdrs = [g["avg_pdr"] for g in grp]
    delays = [g["avg_delay"] for g in grp]
    summary["per_speed"][s] = {
        "n": len(grp),
        "mean_pdr": float(np.mean(pdrs)) if pdrs else 0.0,
        "std_pdr": float(np.std(pdrs, ddof=1)) if len(pdrs) > 1 else 0.0,
        "mean_delay": float(np.mean(delays)) if delays else 0.0,
        "std_delay": float(np.std(delays, ddof=1)) if len(delays) > 1 else 0.0,
    }

# Simple regression PDR ~ speed
if speeds:
    x = np.array(speeds)
    y = np.array([summary["per_speed"][s]["mean_pdr"] for s in speeds])
    # fit quadratic
    coeffs = np.polyfit(x, y, 2)
    poly = np.poly1d(coeffs)
    yhat = poly(x)
    ss_res = np.sum((y - yhat) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0
    summary["overall"]["pdr_regression"] = {"coeffs": coeffs.tolist(), "r2": float(r2)}

# Simple anomaly detection: z-score on pdr across all rows
pdr_all = np.array([r["avg_pdr"] for r in rows]) if rows else np.array([])
if pdr_all.size > 0:
    mean = pdr_all.mean()
    std = pdr_all.std(ddof=1) if pdr_all.size > 1 else 0
    z = (pdr_all - mean) / (std if std > 0 else 1)
    anomalies = int(np.sum(np.abs(z) > 3))
    summary["overall"]["anomalies"] = anomalies
    summary["overall"]["samples"] = int(pdr_all.size)

with open("ml_analysis_summary.json", "w") as f:
    json.dump(summary, f, indent=2)

print("Saved ml_analysis_summary.json")

