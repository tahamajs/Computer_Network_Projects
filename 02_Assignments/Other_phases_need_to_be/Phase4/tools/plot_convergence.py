#!/usr/bin/env python3
"""
plot_convergence.py

Parses dv.log and ls.log (or similar) and produces comparison plots:
 - DV: initial rounds, post-failure rounds, total updates
 - LS: LSP messages before/after failure

Usage:
  python3 plot_convergence.py --dv dv.log --ls ls.log
Outputs:
  - convergence_comparison.png
  - messages_comparison.png
"""
import re
import sys
import argparse
import matplotlib.pyplot as plt


def parse_dv_log(path):
    data = {}
    with open(path, "r", errors="ignore") as f:
        txt = f.read()
    m = re.search(r"Initial convergence rounds:\s*(\d+)", txt)
    if m:
        data["dv_initial_rounds"] = int(m.group(1))
    m = re.search(r"Post-failure convergence rounds:\s*(\d+)", txt)
    if m:
        data["dv_post_rounds"] = int(m.group(1))
    m = re.search(r"Total update messages exchanged.*?:\s*(\d+)", txt)
    if m:
        data["dv_total_updates"] = int(m.group(1))
    m = re.search(r"Updates with poison:\s*(\d+)\s*\|\s*without poison:\s*(\d+)", txt)
    if m:
        data["dv_updates_poison"] = int(m.group(1))
        data["dv_updates_nopoison"] = int(m.group(2))
    return data


def parse_ls_log(path):
    data = {}
    with open(path, "r", errors="ignore") as f:
        txt = f.read()
    m = re.search(
        r"LSP messages before failure:\s*(\d+)\s*\|\s*after failure:\s*(\d+)", txt
    )
    if m:
        data["ls_before"] = int(m.group(1))
        data["ls_after"] = int(m.group(2))
    else:
        m = re.search(r"LSP messages after failure:\s*(\d+)", txt)
        if m:
            data["ls_after"] = int(m.group(1))
    return data


def plot_comparisons(dv, ls, out="convergence_comparison.png"):
    # rounds comparison
    labels = []
    initial = []
    post = []
    if "dv_initial_rounds" in dv:
        labels.append("DV")
        initial.append(dv.get("dv_initial_rounds", 0))
        post.append(dv.get("dv_post_rounds", 0))
    if "ls_before" in ls or "ls_after" in ls:
        labels.append("LS")
        # for LS treat 'before' as initial, 'after' as post
        initial.append(ls.get("ls_before", 0))
        post.append(ls.get("ls_after", 0))

    x = range(len(labels))
    width = 0.35
    plt.figure(figsize=(6, 4))
    plt.bar([i - width / 2 for i in x], initial, width=width, label="Initial rounds")
    plt.bar([i + width / 2 for i in x], post, width=width, label="Post-failure rounds")
    plt.xticks(x, labels)
    plt.ylabel("Rounds / Messages")
    plt.legend()
    plt.title("Convergence rounds: DV vs LS")
    plt.tight_layout()
    plt.savefig(out)
    print("wrote", out)


def plot_message_counts(dv, ls, out="messages_comparison.png"):
    items = []
    values = []
    if "dv_total_updates" in dv:
        items.append("DV updates")
        values.append(dv["dv_total_updates"])
    if "dv_updates_poison" in dv and "dv_updates_nopoison" in dv:
        items.append("DV (poison)")
        values.append(dv["dv_updates_poison"])
        items.append("DV (no-poison)")
        values.append(dv["dv_updates_nopoison"])
    if "ls_after" in ls:
        items.append("LS LSP after")
        values.append(ls["ls_after"])
    plt.figure(figsize=(8, 4))
    plt.bar(items, values)
    plt.xticks(rotation=45, ha="right")
    plt.ylabel("Message count")
    plt.title("Control-plane message counts")
    plt.tight_layout()
    plt.savefig(out)
    print("wrote", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dv", required=True)
    ap.add_argument("--ls", required=True)
    args = ap.parse_args()
    dv = parse_dv_log(args.dv)
    ls = parse_ls_log(args.ls)
    plot_comparisons(dv, ls)
    plot_message_counts(dv, ls)


if __name__ == "__main__":
    main()
