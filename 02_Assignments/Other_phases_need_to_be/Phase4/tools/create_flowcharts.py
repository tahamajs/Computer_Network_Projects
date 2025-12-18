#!/usr/bin/env python3
"""
create_flowcharts.py - Generate algorithm flowcharts and implementation diagrams
Usage: python3 create_flowcharts.py
Outputs: dv_algorithm.png, ls_algorithm.png, pv_algorithm.png, qos_algorithm.png
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, ConnectionPatch
import textwrap


def create_dv_flowchart():
    """Create Distance Vector algorithm flowchart"""
    fig, ax = plt.subplots(1, 1, figsize=(12, 10))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.axis("off")

    # Define boxes
    boxes = [
        ("Start", 4.5, 11, "lightblue"),
        ("Initialize routing table\n(cost to self = 0)", 4.5, 9.5, "lightgreen"),
        ("Send initial updates\nto neighbors", 4.5, 8, "lightyellow"),
        ("Receive update from neighbor", 2, 6.5, "lightcyan"),
        ("Check for better routes\nBellman-Ford equation", 2, 5, "lightcyan"),
        ("Apply Poison Reverse\n(split horizon)", 2, 3.5, "lightcyan"),
        ("Hold-down timer check", 7, 5, "lightcoral"),
        ("Update routing table", 4.5, 2, "lightgreen"),
        ("Send triggered updates", 4.5, 0.5, "lightyellow"),
        ("Convergence achieved?", 4.5, 7, "lightpink"),
    ]

    # Draw boxes
    for text, x, y, color in boxes:
        box = FancyBboxPatch(
            (x - 1.5, y - 0.4),
            3,
            0.8,
            boxstyle="round,pad=0.1",
            facecolor=color,
            edgecolor="black",
        )
        ax.add_patch(box)
        ax.text(x, y, text, ha="center", va="center", fontsize=9, wrap=True)

    # Draw arrows
    arrows = [
        (9.5, 8, 9.5, 6.5),  # Start to init
        (8, 8, 8, 7),  # Init to send updates
        (7, 6.5, 4.5, 6.5),  # Send to convergence check
        (4.5, 6.5, 2, 6.5),  # Convergence to receive
        (2, 6, 2, 5),  # Receive to check routes
        (2, 4.5, 2, 3.5),  # Check to poison reverse
        (2, 3, 4.5, 3),  # Poison to hold-down
        (7, 4.5, 7, 2),  # Hold-down to update
        (4.5, 1.5, 4.5, 0.5),  # Update to send updates
        (4.5, 0, 4.5, 7),  # Send back to convergence
        (4.5, 7.5, 7, 7.5),  # Convergence yes to hold-down
    ]

    for x1, y1, x2, y2 in arrows:
        ax.arrow(
            x1,
            y1,
            x2 - x1,
            y2 - y1,
            head_width=0.1,
            head_length=0.1,
            fc="black",
            ec="black",
            length_includes_head=True,
        )

    ax.set_title("Distance Vector Algorithm Flowchart", fontsize=14, fontweight="bold")

    plt.tight_layout()
    plt.savefig("results/figures/dv_algorithm.png", dpi=300, bbox_inches="tight")
    print("Generated dv_algorithm.png")
    plt.close()


def create_ls_flowchart():
    """Create Link State algorithm flowchart"""
    fig, ax = plt.subplots(1, 1, figsize=(12, 10))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.axis("off")

    # Define boxes
    boxes = [
        ("Start", 4.5, 11, "lightblue"),
        ("Discover neighbors\n(build initial LSP)", 4.5, 9.5, "lightgreen"),
        ("Flood LSP to neighbors\n(sequence numbers)", 4.5, 8, "lightyellow"),
        ("Receive LSP from neighbor", 1.5, 6.5, "lightcyan"),
        ("Validate sequence number\n(check for duplicates)", 1.5, 5, "lightcyan"),
        ("Update Link State Database\n(store neighbor info)", 1.5, 3.5, "lightcyan"),
        ("Run Dijkstra SPF\n(shortest path first)", 7, 5, "lightcoral"),
        ("Update routing table\n(next hop computation)", 4.5, 2, "lightgreen"),
        ("Flood updated LSP\n(if topology changed)", 4.5, 0.5, "lightyellow"),
        ("Stable topology?", 4.5, 7, "lightpink"),
    ]

    # Draw boxes
    for text, x, y, color in boxes:
        box = FancyBboxPatch(
            (x - 1.8, y - 0.4),
            3.6,
            0.8,
            boxstyle="round,pad=0.1",
            facecolor=color,
            edgecolor="black",
        )
        ax.add_patch(box)
        wrapped_text = textwrap.fill(text, width=20)
        ax.text(x, y, wrapped_text, ha="center", va="center", fontsize=8)

    # Draw arrows
    arrows = [
        (9.5, 8, 9.5, 6.5),  # Start to discover
        (8, 8, 8, 7),  # Discover to flood
        (7, 6.5, 4.5, 6.5),  # Flood to stable check
        (4.5, 6.5, 1.5, 6.5),  # Stable to receive
        (1.5, 6, 1.5, 5),  # Receive to validate
        (1.5, 4.5, 1.5, 3.5),  # Validate to update LSDB
        (1.5, 3, 4.5, 3),  # LSDB to Dijkstra
        (7, 4.5, 7, 2),  # Dijkstra to update routing
        (4.5, 1.5, 4.5, 0.5),  # Update to flood LSP
        (4.5, 0, 4.5, 7),  # Flood back to stable check
    ]

    for x1, y1, x2, y2 in arrows:
        ax.arrow(
            x1,
            y1,
            x2 - x1,
            y2 - y1,
            head_width=0.1,
            head_length=0.1,
            fc="black",
            ec="black",
            length_includes_head=True,
        )

    ax.set_title("Link State Algorithm Flowchart", fontsize=14, fontweight="bold")

    plt.tight_layout()
    plt.savefig("results/figures/ls_algorithm.png", dpi=300, bbox_inches="tight")
    print("Generated ls_algorithm.png")
    plt.close()


def create_pv_flowchart():
    """Create Path Vector algorithm flowchart"""
    fig, ax = plt.subplots(1, 1, figsize=(12, 10))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.axis("off")

    # Define boxes
    boxes = [
        ("Start", 4.5, 11, "lightblue"),
        ("Initialize AS routing\n(origin routes)", 4.5, 9.5, "lightgreen"),
        ("Receive route advertisement", 2, 8, "lightcyan"),
        ("AS path loop detection\n(check for own AS)", 2, 6.5, "lightcyan"),
        ("Apply import policies\n(local preference, filters)", 2, 5, "lightcyan"),
        ("Best path selection\n(BGP decision process)", 2, 3.5, "lightcyan"),
        ("Install route in RIB", 4.5, 2, "lightgreen"),
        ("Advertise to peers\n(with updated AS path)", 7, 5, "lightyellow"),
        ("Route stable?", 4.5, 7, "lightpink"),
    ]

    # Draw boxes
    for text, x, y, color in boxes:
        box = FancyBboxPatch(
            (x - 1.8, y - 0.4),
            3.6,
            0.8,
            boxstyle="round,pad=0.1",
            facecolor=color,
            edgecolor="black",
        )
        ax.add_patch(box)
        wrapped_text = textwrap.fill(text, width=20)
        ax.text(x, y, wrapped_text, ha="center", va="center", fontsize=8)

    # Draw arrows
    arrows = [
        (9.5, 8, 9.5, 6.5),  # Start to init
        (8, 8, 8, 7),  # Init to route check
        (7, 6.5, 4.5, 6.5),  # Route check to receive
        (4.5, 6.5, 2, 6.5),  # Receive to loop detection
        (2, 6, 2, 5),  # Loop detection to policies
        (2, 4.5, 2, 3.5),  # Policies to best path
        (2, 3, 4.5, 3),  # Best path to install
        (4.5, 1.5, 7, 1.5),  # Install to advertise
        (7, 4.5, 7, 7),  # Advertise back to route check
    ]

    for x1, y1, x2, y2 in arrows:
        ax.arrow(
            x1,
            y1,
            x2 - x1,
            y2 - y1,
            head_width=0.1,
            head_length=0.1,
            fc="black",
            ec="black",
            length_includes_head=True,
        )

    ax.set_title(
        "Path Vector (BGP) Algorithm Flowchart", fontsize=14, fontweight="bold"
    )

    plt.tight_layout()
    plt.savefig("results/figures/pv_algorithm.png", dpi=300, bbox_inches="tight")
    print("Generated pv_algorithm.png")
    plt.close()


def create_qosp_flowchart():
    """Create QoS-aware routing flowchart"""
    fig, ax = plt.subplots(1, 1, figsize=(12, 10))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.axis("off")

    # Define boxes
    boxes = [
        ("Flow request arrives", 4.5, 11, "lightblue"),
        ("Parse QoS requirements\n(BW, delay, jitter, loss)", 4.5, 9.5, "lightcyan"),
        ("Find feasible paths\n(constraint satisfaction)", 2, 8, "lightcyan"),
        ("Calculate path metrics\n(end-to-end constraints)", 2, 6.5, "lightcyan"),
        ("Admission control\n(resource availability)", 2, 5, "lightcyan"),
        ("Reserve resources\n(bandwidth allocation)", 7, 5, "lightcoral"),
        ("Install flow state\n(update forwarding tables)", 4.5, 2, "lightgreen"),
        ("Send success response", 4.5, 0.5, "lightyellow"),
        ("Path found?", 4.5, 7, "lightpink"),
        ("Reject flow", 7, 8, "red"),
    ]

    # Draw boxes
    for text, x, y, color in boxes:
        box = FancyBboxPatch(
            (x - 1.5, y - 0.4),
            3,
            0.8,
            boxstyle="round,pad=0.1",
            facecolor=color,
            edgecolor="black",
        )
        ax.add_patch(box)
        wrapped_text = textwrap.fill(text, width=15)
        ax.text(x, y, wrapped_text, ha="center", va="center", fontsize=8)

    # Draw arrows
    arrows = [
        (9.5, 8, 9.5, 6.5),  # Start to parse
        (8, 8, 8, 7),  # Parse to path found check
        (7, 6.5, 4.5, 6.5),  # Path check to find paths
        (4.5, 6.5, 2, 6.5),  # Find paths to calculate metrics
        (2, 6, 2, 5),  # Calculate to admission control
        (2, 4.5, 4.5, 4.5),  # Admission to path found check
        (4.5, 3.5, 4.5, 2),  # Path found to install flow
        (4.5, 1.5, 4.5, 0.5),  # Install to send response
        (4.5, 7.5, 7, 7.5),  # Path not found to reject
    ]

    for x1, y1, x2, y2 in arrows:
        ax.arrow(
            x1,
            y1,
            x2 - x1,
            y2 - y1,
            head_width=0.1,
            head_length=0.1,
            fc="black",
            ec="black",
            length_includes_head=True,
        )

    ax.set_title(
        "QoS-Aware Routing Algorithm Flowchart", fontsize=14, fontweight="bold"
    )

    plt.tight_layout()
    plt.savefig("results/figures/qos_algorithm.png", dpi=300, bbox_inches="tight")
    print("Generated qos_algorithm.png")
    plt.close()


def create_implementation_diagram():
    """Create component interaction diagram"""
    fig, ax = plt.subplots(1, 1, figsize=(14, 10))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 10)
    ax.axis("off")

    # Define components
    components = [
        (
            "Network Simulator",
            2,
            8,
            "lightblue",
            "Event-driven simulation\nFault injection\nTraffic generation",
        ),
        (
            "Distance Vector",
            2,
            6,
            "lightgreen",
            "Bellman-Ford algorithm\nHold-down timers\nPoison reverse",
        ),
        (
            "Link State",
            2,
            4,
            "lightyellow",
            "Dijkstra SPF\nLSP flooding\nSequence numbers",
        ),
        (
            "Path Vector",
            2,
            2,
            "lightcyan",
            "AS path loop prevention\nBGP policies\nBest path selection",
        ),
        (
            "QoS Routing",
            7,
            6,
            "lightcoral",
            "Constraint-based routing\nAdmission control\nResource reservation",
        ),
        (
            "Performance Analysis",
            7,
            4,
            "lightpink",
            "Protocol comparison\nComplexity analysis\nBenchmarking",
        ),
        (
            "Visualization Tools",
            7,
            2,
            "lightgray",
            "Plot generation\nTopology diagrams\nAnalysis charts",
        ),
        (
            "Results Database",
            11.5,
            5,
            "white",
            "Log files\nPerformance data\nGenerated plots",
        ),
    ]

    # Draw components
    for name, x, y, color, desc in components:
        box = FancyBboxPatch(
            (x - 1.5, y - 0.6),
            3,
            1.2,
            boxstyle="round,pad=0.2",
            facecolor=color,
            edgecolor="black",
        )
        ax.add_patch(box)
        ax.text(
            x, y + 0.2, name, ha="center", va="center", fontsize=10, fontweight="bold"
        )
        ax.text(x, y - 0.2, desc, ha="center", va="center", fontsize=7)

    # Draw connections
    connections = [
        (2, 7.4, 2, 6.6),  # Simulator to DV
        (2, 5.4, 2, 4.6),  # DV to LS
        (2, 3.4, 2, 2.6),  # LS to PV
        (2, 8.6, 7, 6.6),  # Simulator to QoS
        (7, 5.4, 7, 4.6),  # QoS to Analysis
        (7, 3.4, 7, 2.6),  # Analysis to Visualization
        (7, 1.4, 11.5, 5.6),  # Visualization to Results
        (2, 1.4, 11.5, 4.4),  # PV to Results
    ]

    for x1, y1, x2, y2 in connections:
        con = ConnectionPatch(
            (x1, y1),
            (x2, y2),
            "data",
            "data",
            arrowstyle="->",
            shrinkA=5,
            shrinkB=5,
            mutation_scale=15,
            fc="black",
        )
        ax.add_patch(con)

    ax.set_title("Phase4 Implementation Architecture", fontsize=16, fontweight="bold")

    plt.tight_layout()
    plt.savefig(
        "results/figures/implementation_diagram.png", dpi=300, bbox_inches="tight"
    )
    print("Generated implementation_diagram.png")
    plt.close()


if __name__ == "__main__":
    print("Generating algorithm flowcharts and implementation diagrams...")

    create_dv_flowchart()
    create_ls_flowchart()
    create_pv_flowchart()
    create_qosp_flowchart()
    create_implementation_diagram()

    print("\nAll diagrams generated in results/figures/")
    print("Generated files:")
    print("  - dv_algorithm.png: Distance Vector algorithm flowchart")
    print("  - ls_algorithm.png: Link State algorithm flowchart")
    print("  - pv_algorithm.png: Path Vector algorithm flowchart")
    print("  - qos_algorithm.png: QoS routing algorithm flowchart")
    print("  - implementation_diagram.png: Component interaction diagram")

