#!/usr/bin/env python3
"""
visualize_topology.py - Generate network topology and routing visualizations
Usage: python3 visualize_topology.py
Outputs: topology_diagram.png, routing_tables.png
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from matplotlib.patches import FancyArrowPatch, Circle
import math


def create_ring_topology():
    """Create visualization of the 10-node ring topology"""
    fig, ax = plt.subplots(1, 1, figsize=(12, 8))

    # Node positions in a circle
    n_nodes = 10
    radius = 3
    node_positions = []

    for i in range(n_nodes):
        angle = 2 * math.pi * i / n_nodes
        x = radius * math.cos(angle)
        y = radius * math.sin(angle)
        node_positions.append((x, y))

    # Draw nodes
    for i, (x, y) in enumerate(node_positions):
        # Node circle
        circle = Circle(
            (x, y), 0.3, facecolor="lightblue", edgecolor="blue", linewidth=2
        )
        ax.add_patch(circle)

        # Node label
        ax.text(x, y, f"R{i}", ha="center", va="center", fontsize=12, fontweight="bold")

    # Draw links
    for i in range(n_nodes):
        x1, y1 = node_positions[i]
        x2, y2 = node_positions[(i + 1) % n_nodes]

        # Arrow from i to i+1
        arrow = FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="->",
            color="black",
            linewidth=2,
            mutation_scale=15,
        )
        ax.add_patch(arrow)

        # Bidirectional link - arrow from i+1 to i
        arrow_rev = FancyArrowPatch(
            (x2, y2),
            (x1, y1),
            arrowstyle="->",
            color="black",
            linewidth=2,
            mutation_scale=15,
        )
        ax.add_patch(arrow_rev)

        # Link cost label
        mid_x = (x1 + x2) / 2
        mid_y = (y1 + y2) / 2
        ax.text(
            mid_x,
            mid_y + 0.2,
            "1",
            ha="center",
            fontsize=10,
            bbox=dict(boxstyle="round,pad=0.2", facecolor="white"),
        )

    # Highlight link failure (between nodes 1 and 2)
    x1, y1 = node_positions[1]
    x2, y2 = node_positions[2]

    # Draw failed link in red with X
    ax.plot([x1, x2], [y1, y2], "r--", linewidth=3, alpha=0.7)
    mid_x = (x1 + x2) / 2
    mid_y = (y1 + y2) / 2
    ax.text(
        mid_x,
        mid_y - 0.3,
        "FAILED",
        ha="center",
        color="red",
        fontsize=10,
        fontweight="bold",
    )

    ax.set_xlim(-4, 4)
    ax.set_ylim(-4, 4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(
        "10-Node Ring Topology (Link 1↔2 Failed)", fontsize=14, fontweight="bold"
    )

    plt.tight_layout()
    plt.savefig("results/figures/topology_diagram.png", dpi=300, bbox_inches="tight")
    print("Generated topology_diagram.png")
    plt.close()


def create_routing_table_visualization():
    """Create visualization of routing tables before and after failure"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))

    # Sample routing table data (from our DV results)
    nodes = ["R0", "R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9"]

    # Before failure (stable state)
    before_data = {
        "R0": [0, 1, 2, 3, 4, 5, 4, 3, 2, 1],
        "R1": [1, 0, 1, 2, 3, 4, 5, 4, 3, 2],
        "R2": [2, 1, 0, 1, 2, 3, 4, 5, 4, 3],
    }

    # After failure
    after_data = {
        "R0": [0, 1, 8, 7, 6, 5, 4, 3, 2, 1],
        "R1": [1, 0, 9, 8, 7, 6, 5, 4, 3, 2],
        "R2": [8, 9, 0, 1, 2, 3, 4, 5, 6, 7],
    }

    def plot_routing_table(ax, data, title):
        routers = list(data.keys())
        destinations = nodes

        # Create table
        table_data = []
        for router in routers:
            row = [router] + [f"{cost}" for cost in data[router]]
            table_data.append(row)

        # Hide axes
        ax.axis("off")

        # Create table
        table = ax.table(
            cellText=table_data,
            colLabels=["Router\\Dest"] + destinations,
            loc="center",
            cellLoc="center",
            colColours=["lightgray"] * (len(nodes) + 1),
        )

        table.auto_set_font_size(False)
        table.set_fontsize(10)
        table.scale(1.2, 1.8)

        # Color cells based on cost (lower cost = greener)
        for i, router in enumerate(routers):
            for j, cost in enumerate(data[router]):
                color_intensity = min(1.0, cost / 10.0)  # Normalize to 0-1
                if cost == 0:
                    color = "lightgreen"  # Self
                elif cost >= 10:
                    color = "lightcoral"  # High cost
                else:
                    color = plt.cm.Greens(1 - color_intensity)
                table[(i + 1, j + 1)].set_facecolor(color)

        ax.set_title(title, fontsize=12, fontweight="bold")

    plot_routing_table(ax1, before_data, "Routing Tables Before Link Failure")
    plot_routing_table(ax2, after_data, "Routing Tables After Link 1↔2 Failure")

    plt.tight_layout()
    plt.savefig("results/figures/routing_tables.png", dpi=300, bbox_inches="tight")
    print("Generated routing_tables.png")
    plt.close()


def create_algorithm_comparison_chart():
    """Create a comprehensive algorithm comparison chart"""
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))

    # Data from our experiments
    protocols = ["Distance Vector", "Link State", "Path Vector", "QoS Routing"]
    convergence_rounds = [10, 1, 50, 5]  # Relative convergence time
    message_overhead = [200, 820, 50, 25]  # Control messages
    memory_usage = [1, 10, 3, 2]  # Relative memory (normalized)
    reliability = [7, 9, 10, 8]  # Subjective reliability score

    # Convergence Time
    bars1 = ax1.bar(
        protocols, convergence_rounds, color=["blue", "green", "red", "purple"]
    )
    ax1.set_title("Convergence Time (Lower is Better)", fontweight="bold")
    ax1.set_ylabel("Relative Rounds")
    ax1.tick_params(axis="x", rotation=45)

    # Add value labels
    for bar, value in zip(bars1, convergence_rounds):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.5,
            f"{value}",
            ha="center",
            va="bottom",
        )

    # Message Overhead
    bars2 = ax2.bar(
        protocols, message_overhead, color=["blue", "green", "red", "purple"]
    )
    ax2.set_title("Control Message Overhead (Lower is Better)", fontweight="bold")
    ax2.set_ylabel("Messages")
    ax2.tick_params(axis="x", rotation=45)

    for bar, value in zip(bars2, message_overhead):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 10,
            f"{value}",
            ha="center",
            va="bottom",
        )

    # Memory Usage
    bars3 = ax3.bar(protocols, memory_usage, color=["blue", "green", "red", "purple"])
    ax3.set_title("Memory Usage (Lower is Better)", fontweight="bold")
    ax3.set_ylabel("Relative Memory Units")
    ax3.tick_params(axis="x", rotation=45)

    for bar, value in zip(bars3, memory_usage):
        ax3.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.1,
            f"{value}",
            ha="center",
            va="bottom",
        )

    # Reliability Score
    bars4 = ax4.bar(protocols, reliability, color=["blue", "green", "red", "purple"])
    ax4.set_title("Reliability Score (Higher is Better)", fontweight="bold")
    ax4.set_ylabel("Score (1-10)")
    ax4.set_ylim(0, 11)
    ax4.tick_params(axis="x", rotation=45)

    for bar, value in zip(bars4, reliability):
        ax4.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.1,
            f"{value}",
            ha="center",
            va="top",
        )

    # Overall title
    fig.suptitle(
        "Protocol Comparison: Distance Vector vs Link State vs Path Vector vs QoS Routing",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )

    plt.tight_layout()
    plt.savefig("results/figures/protocol_comparison.png", dpi=300, bbox_inches="tight")
    print("Generated protocol_comparison.png")
    plt.close()


def create_simulation_timeline():
    """Create a timeline visualization of the network simulation"""
    fig, ax = plt.subplots(1, 1, figsize=(12, 6))

    # Timeline data (from network simulation log)
    events = [
        (8, "Packet 0 arrives", "green"),
        (33, "Packet 0 forwarded", "blue"),
        (63, "Packet 0 delivered", "green"),
        (230, "Packet 1 arrives", "green"),
        (301, "Packet 3 delivered", "green"),
        # Add more events to show the timeline
    ]

    # Plot timeline
    for time, description, color in events:
        ax.plot([time, time], [0, 1], color=color, linewidth=3, alpha=0.7)
        ax.text(
            time,
            1.1,
            f"{description}\n({time}ms)",
            ha="center",
            va="bottom",
            fontsize=8,
            rotation=45,
        )

    # Add fault injection markers
    ax.axvline(
        x=2000, color="red", linestyle="--", alpha=0.7, label="Link Failure (2s)"
    )
    ax.axvline(
        x=4000, color="orange", linestyle="--", alpha=0.7, label="Node Failure (4s)"
    )
    ax.axvline(
        x=6000, color="purple", linestyle="--", alpha=0.7, label="Link Recovery (6s)"
    )
    ax.axvline(
        x=8000, color="brown", linestyle="--", alpha=0.7, label="Node Recovery (8s)"
    )

    ax.set_xlim(0, 10000)
    ax.set_ylim(0, 1.5)
    ax.set_xlabel("Time (milliseconds)")
    ax.set_title(
        "Network Simulation Timeline: Events and Fault Injection", fontweight="bold"
    )
    ax.legend(loc="upper right")
    ax.grid(True, alpha=0.3)

    # Remove y-axis
    ax.yaxis.set_visible(False)

    plt.tight_layout()
    plt.savefig("results/figures/simulation_timeline.png", dpi=300, bbox_inches="tight")
    print("Generated simulation_timeline.png")
    plt.close()


if __name__ == "__main__":
    print("Generating comprehensive visualizations...")

    create_ring_topology()
    create_routing_table_visualization()
    create_algorithm_comparison_chart()
    create_simulation_timeline()

    print("\nAll visualizations generated in results/figures/")
    print("Generated files:")
    print("  - topology_diagram.png: 10-node ring topology")
    print("  - routing_tables.png: Before/after failure routing tables")
    print("  - protocol_comparison.png: Algorithm comparison chart")
    print("  - simulation_timeline.png: Network simulation events timeline")

