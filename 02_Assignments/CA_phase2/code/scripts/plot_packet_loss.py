#!/usr/bin/env python3
"""
Packet Loss Analysis Plot Generator
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import re


def find_file(filename):
    """
    Find a file by searching in multiple possible locations.
    """
    base = Path(__file__).resolve().parent.parent
    candidates = [base / "logs" / filename, base / filename, Path(filename)]
    for p in candidates:
        if p.exists():
            return p
    return None


def parse_packet_loss(path):
    """
    Parse packet loss data from analysis results files.
    Looking for lines like: "TCP Drops: 28"
    """
    p = find_file(path)
    if not p:
        # اگر فایل پیدا نشد، صفر برمی‌گرداند تا کد متوقف نشود
        return 0, 0

    txt = p.read_text()

    # استخراج تعداد دراپ‌های TCP
    m1 = re.search(r"TCP Drops[: ]+([0-9]+)", txt)
    tcp = int(m1.group(1)) if m1 else 0

    # استخراج تعداد دراپ‌های UDP
    m2 = re.search(r"UDP Drops[: ]+([0-9]+)", txt)
    udp = int(m2.group(1)) if m2 else 0

    return tcp, udp


def create_plot():
    base = Path(__file__).resolve().parent.parent

    # خواندن داده‌ها از فایل‌های نتایج (که توسط AWK ساخته شده‌اند)
    tcp0, udp0 = parse_packet_loss("tcp_only_results.txt")  # سناریو ۰
    tcp1, udp1 = parse_packet_loss("uncontrolled_udp_results.txt")  # سناریو ۱
    tcp2, udp2 = parse_packet_loss(
        "controlled_udp_results.txt"
    )  # سناریو ۲ (پروژه اصلی)

    # آماده‌سازی داده‌ها برای رسم
    labels = ["TCP-only", "Uncontrolled", "TCP-friendly"]
    tcp_vals = [tcp0, tcp1, tcp2]
    udp_vals = [udp0, udp1, udp2]

    x = np.arange(len(labels))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))

    # رسم میله‌ها
    ax.bar(
        x - width / 2,
        tcp_vals,
        width,
        label="TCP Drops",
        color="skyblue",
        alpha=0.9,
        edgecolor="black",
    )
    ax.bar(
        x + width / 2,
        udp_vals,
        width,
        label="UDP Drops",
        color="salmon",
        alpha=0.9,
        edgecolor="black",
    )

    # نکته مهم: استفاده از مقیاس لگاریتمی متقارن
    # این باعث می‌شود هم اعداد کوچک (مثل ۵) و هم بزرگ (مثل ۲۰۰۰) دیده شوند
    ax.set_yscale("symlog")

    ax.set_ylabel("Packet Drops (Log Scale)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend()
    ax.set_title("Packet Loss Analysis: Congestion Control Effectiveness")
    ax.grid(True, axis="y", alpha=0.3, linestyle="--")

    # ذخیره نمودار
    plots_dir = base / "plots"
    plots_dir.mkdir(exist_ok=True)

    plt.tight_layout()
    plt.savefig(plots_dir / "packet_loss_analysis.png", dpi=300, bbox_inches="tight")
    plt.savefig(plots_dir / "packet_loss_analysis.pdf", dpi=300, bbox_inches="tight")
    plt.close()

    print(
        f'Packet loss analysis plot saved to: {plots_dir / "packet_loss_analysis.png"}'
    )


if __name__ == "__main__":
    create_plot()
