#!/usr/bin/env python3
"""
Advanced Network Performance Visualization System
Creates comprehensive plots including 3D visualizations, statistical analysis,
confidence intervals, correlation matrices, and interactive plots.
"""

import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from mpl_toolkits.mplot3d import Axes3D
import numpy as np
import pandas as pd
import seaborn as sns
from pathlib import Path
from scipy import stats
from scipy.stats import pearsonr, spearmanr
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json
from typing import Dict, List, Tuple, Optional, Any
import warnings

warnings.filterwarnings("ignore")


class AdvancedPlotGenerator:
    def __init__(self, results_csv: str = "results.csv", output_dir: str = "."):
        self.results_csv = Path(results_csv)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        # Set style
        plt.style.use("seaborn-v0_8")
        sns.set_palette("husl")

        # Load data
        self.data = None
        self._load_data()

    def _load_data(self):
        """Load and preprocess the results data."""
        try:
            self.data = pd.read_csv(self.results_csv)

            # Convert numeric columns
            numeric_cols = [
                "speed",
                "avg_pdr",
                "avg_delay",
                "avg_jitter",
                "throughput",
                "routing_overhead",
                "route_discovery_time",
                "energy_consumption",
                "mac_efficiency",
                "normalized_routing_load",
                "pdr_ci_lower",
                "pdr_ci_upper",
                "delay_ci_lower",
                "delay_ci_upper",
                "num_nodes",
                "network_density",
                "avg_mobility_speed",
            ]

            for col in numeric_cols:
                if col in self.data.columns:
                    self.data[col] = pd.to_numeric(self.data[col], errors="coerce")

            # Filter out NA speeds for analysis
            self.valid_data = self.data[self.data["speed"] != "NA"].copy()
            self.valid_data["speed"] = self.valid_data["speed"].astype(int)

            print(
                f"Loaded {len(self.data)} total records, {len(self.valid_data)} valid records"
            )

        except Exception as e:
            print(f"Error loading data: {e}")
            self.data = None

    def generate_all_plots(self):
        """Generate all visualization types."""
        if self.data is None or self.valid_data.empty:
            print("No valid data available for plotting")
            return

        print("Generating comprehensive visualizations...")

        # 2D Performance plots with error bars
        self._plot_performance_metrics()

        # 3D Performance surface
        self._plot_3d_performance_surface()

        # Statistical analysis plots
        self._plot_statistical_analysis()

        # Correlation analysis
        self._plot_correlation_analysis()

        # Interactive plots (HTML)
        self._generate_interactive_plots()

        # Network topology visualization
        self._plot_network_characteristics()

        # Advanced metrics dashboard
        self._plot_metrics_dashboard()

        # Time series if available
        if "time" in self.data.columns:
            self._plot_time_series()

        print(f"All plots saved to {self.output_dir}/")

    def _plot_performance_metrics(self):
        """Generate 2D performance plots with confidence intervals."""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle(
            "Network Performance Analysis: AODV Protocol",
            fontsize=16,
            fontweight="bold",
        )

        # Group data by speed
        speed_groups = self.valid_data.groupby("speed")

        # PDR vs Speed with error bars
        ax = axes[0, 0]
        speeds = []
        pdr_means = []
        pdr_errors = []

        for speed, group in speed_groups:
            speeds.append(speed)
            pdr_means.append(group["avg_pdr"].mean())
            pdr_std = group["avg_pdr"].std()
            pdr_errors.append(pdr_std)

        ax.errorbar(
            speeds,
            pdr_means,
            yerr=pdr_errors,
            marker="o",
            capsize=5,
            linewidth=2,
            markersize=8,
            label="PDR with Std Dev",
        )
        ax.fill_between(
            speeds,
            np.array(pdr_means) - np.array(pdr_errors),
            np.array(pdr_means) + np.array(pdr_errors),
            alpha=0.3,
        )
        ax.set_xlabel("Node Mobility Speed (m/s)")
        ax.set_ylabel("Packet Delivery Ratio")
        ax.set_title("PDR vs Mobility Speed")
        ax.grid(True, alpha=0.3)
        ax.legend()

        # Delay vs Speed with confidence intervals
        ax = axes[0, 1]
        delay_means = []
        delay_cis = []

        for speed, group in speed_groups:
            delay_means.append(group["avg_delay"].mean())
            if "delay_ci_upper" in group.columns and "delay_ci_lower" in group.columns:
                ci_upper = group["delay_ci_upper"].mean()
                ci_lower = group["delay_ci_lower"].mean()
                delay_cis.append((ci_upper - ci_lower) / 2)
            else:
                delay_cis.append(group["avg_delay"].std())

        ax.errorbar(
            speeds,
            delay_means,
            yerr=delay_cis,
            marker="s",
            capsize=5,
            linewidth=2,
            markersize=8,
            color="orange",
            label="Delay with 95% CI",
        )
        ax.set_xlabel("Node Mobility Speed (m/s)")
        ax.set_ylabel("Average End-to-End Delay (ms)")
        ax.set_title("Delay vs Mobility Speed")
        ax.grid(True, alpha=0.3)
        ax.legend()

        # Jitter analysis
        ax = axes[1, 0]
        jitter_means = []
        jitter_errors = []

        for speed, group in speed_groups:
            jitter_means.append(group["avg_jitter"].mean())
            jitter_errors.append(group["avg_jitter"].std())

        ax.errorbar(
            speeds,
            jitter_means,
            yerr=jitter_errors,
            marker="^",
            capsize=5,
            linewidth=2,
            markersize=8,
            color="green",
            label="Jitter with Std Dev",
        )
        ax.set_xlabel("Node Mobility Speed (m/s)")
        ax.set_ylabel("Delay Jitter (ms)")
        ax.set_title("Network Jitter vs Mobility Speed")
        ax.grid(True, alpha=0.3)
        ax.legend()

        # Throughput analysis
        ax = axes[1, 1]
        throughput_means = []
        throughput_errors = []

        for speed, group in speed_groups:
            throughput_means.append(group["throughput"].mean())
            throughput_errors.append(group["throughput"].std())

        ax.errorbar(
            speeds,
            throughput_means,
            yerr=throughput_errors,
            marker="d",
            capsize=5,
            linewidth=2,
            markersize=8,
            color="red",
            label="Throughput with Std Dev",
        )
        ax.set_xlabel("Node Mobility Speed (m/s)")
        ax.set_ylabel("Network Throughput (kbps)")
        ax.set_title("Throughput vs Mobility Speed")
        ax.grid(True, alpha=0.3)
        ax.legend()

        plt.tight_layout()
        plt.savefig(
            self.output_dir / "performance_metrics.png", dpi=300, bbox_inches="tight"
        )
        plt.close()

    def _plot_3d_performance_surface(self):
        """Generate 3D performance surface plots."""
        if len(self.valid_data) < 10:
            print("Insufficient data for 3D plotting")
            return

        fig = plt.figure(figsize=(16, 8))

        # 3D PDR surface
        ax1 = fig.add_subplot(121, projection="3d")

        # Create meshgrid for 3D plotting
        speeds = sorted(self.valid_data["speed"].unique())
        seeds = sorted(self.valid_data["seed"].unique())

        X, Y = np.meshgrid(speeds, seeds)
        Z_pdr = np.zeros_like(X, dtype=float)
        Z_delay = np.zeros_like(X, dtype=float)

        for i, speed in enumerate(speeds):
            for j, seed in enumerate(seeds):
                subset = self.valid_data[
                    (self.valid_data["speed"] == speed)
                    & (self.valid_data["seed"] == seed)
                ]
                if not subset.empty:
                    Z_pdr[j, i] = subset["avg_pdr"].mean()
                    Z_delay[j, i] = subset["avg_delay"].mean()

        surf1 = ax1.plot_surface(X, Y, Z_pdr, cmap="viridis", alpha=0.8)
        ax1.set_xlabel("Mobility Speed (m/s)")
        ax1.set_ylabel("Random Seed")
        ax1.set_zlabel("Packet Delivery Ratio")
        ax1.set_title("3D PDR Surface: Speed × Seed")
        fig.colorbar(surf1, ax=ax1, shrink=0.5)

        # 3D Delay surface
        ax2 = fig.add_subplot(122, projection="3d")
        surf2 = ax2.plot_surface(X, Y, Z_delay, cmap="plasma", alpha=0.8)
        ax2.set_xlabel("Mobility Speed (m/s)")
        ax2.set_ylabel("Random Seed")
        ax2.set_zlabel("Average Delay (ms)")
        ax2.set_title("3D Delay Surface: Speed × Seed")
        fig.colorbar(surf2, ax=ax2, shrink=0.5)

        plt.tight_layout()
        plt.savefig(
            self.output_dir / "3d_performance_surface.png", dpi=300, bbox_inches="tight"
        )
        plt.close()

    def _plot_statistical_analysis(self):
        """Generate statistical analysis plots."""
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        fig.suptitle(
            "Statistical Analysis of Network Performance",
            fontsize=16,
            fontweight="bold",
        )

        # Box plots for different speeds
        ax = axes[0, 0]
        if len(self.valid_data) > 0:
            sns.boxplot(data=self.valid_data, x="speed", y="avg_pdr", ax=ax)
            ax.set_title("PDR Distribution by Speed")
            ax.set_xlabel("Mobility Speed (m/s)")
            ax.set_ylabel("Packet Delivery Ratio")

        ax = axes[0, 1]
        sns.boxplot(data=self.valid_data, x="speed", y="avg_delay", ax=ax)
        ax.set_title("Delay Distribution by Speed")
        ax.set_xlabel("Mobility Speed (m/s)")
        ax.set_ylabel("Average Delay (ms)")

        ax = axes[0, 2]
        sns.boxplot(data=self.valid_data, x="speed", y="avg_jitter", ax=ax)
        ax.set_title("Jitter Distribution by Speed")
        ax.set_xlabel("Mobility Speed (m/s)")
        ax.set_ylabel("Delay Jitter (ms)")

        # Violin plots for detailed distribution
        ax = axes[1, 0]
        sns.violinplot(data=self.valid_data, x="speed", y="routing_overhead", ax=ax)
        ax.set_title("Routing Overhead Distribution")
        ax.set_xlabel("Mobility Speed (m/s)")
        ax.set_ylabel("Routing Overhead Ratio")

        # Scatter plots with regression
        ax = axes[1, 1]
        sns.regplot(
            data=self.valid_data,
            x="speed",
            y="avg_pdr",
            ax=ax,
            scatter_kws={"alpha": 0.6},
            line_kws={"color": "red"},
        )
        ax.set_title("PDR Regression Analysis")
        ax.set_xlabel("Mobility Speed (m/s)")
        ax.set_ylabel("Packet Delivery Ratio")

        ax = axes[1, 2]
        sns.regplot(
            data=self.valid_data,
            x="speed",
            y="avg_delay",
            ax=ax,
            scatter_kws={"alpha": 0.6},
            line_kws={"color": "red"},
        )
        ax.set_title("Delay Regression Analysis")
        ax.set_xlabel("Mobility Speed (m/s)")
        ax.set_ylabel("Average Delay (ms)")

        plt.tight_layout()
        plt.savefig(
            self.output_dir / "statistical_analysis.png", dpi=300, bbox_inches="tight"
        )
        plt.close()

    def _plot_correlation_analysis(self):
        """Generate correlation analysis and heatmaps."""
        # Select numeric columns for correlation
        numeric_cols = [
            "speed",
            "avg_pdr",
            "avg_delay",
            "avg_jitter",
            "throughput",
            "routing_overhead",
            "route_discovery_time",
            "mac_efficiency",
            "normalized_routing_load",
        ]

        available_cols = [col for col in numeric_cols if col in self.valid_data.columns]
        corr_data = self.valid_data[available_cols].corr()

        # Correlation heatmap
        plt.figure(figsize=(12, 10))
        mask = np.triu(np.ones_like(corr_data, dtype=bool))
        sns.heatmap(
            corr_data,
            mask=mask,
            annot=True,
            cmap="coolwarm",
            center=0,
            square=True,
            linewidths=0.5,
            cbar_kws={"shrink": 0.8},
        )
        plt.title(
            "Correlation Matrix: Network Performance Metrics",
            fontsize=14,
            fontweight="bold",
        )
        plt.tight_layout()
        plt.savefig(
            self.output_dir / "correlation_matrix.png", dpi=300, bbox_inches="tight"
        )
        plt.close()

        # Pair plot for key metrics
        key_metrics = ["avg_pdr", "avg_delay", "avg_jitter", "routing_overhead"]
        available_key = [col for col in key_metrics if col in self.valid_data.columns]

        if len(available_key) > 2:
            pair_plot_data = self.valid_data[available_key + ["speed"]].copy()
            pair_plot_data["speed"] = pair_plot_data["speed"].astype(str)

            g = sns.pairplot(
                pair_plot_data,
                hue="speed",
                diag_kind="kde",
                plot_kws={"alpha": 0.6},
                height=2.5,
            )
            g.fig.suptitle(
                "Pairwise Relationships Between Key Metrics",
                y=1.02,
                fontsize=14,
                fontweight="bold",
            )
            plt.savefig(
                self.output_dir / "pairwise_analysis.png", dpi=300, bbox_inches="tight"
            )
            plt.close()

    def _generate_interactive_plots(self):
        """Generate interactive HTML plots using Plotly."""
        if self.valid_data.empty:
            return

        # Interactive 3D scatter plot
        fig_3d = px.scatter_3d(
            self.valid_data,
            x="speed",
            y="avg_pdr",
            z="avg_delay",
            color="avg_jitter",
            size="throughput",
            hover_data=["seed", "routing_overhead"],
            title="Interactive 3D Performance Analysis",
            labels={
                "speed": "Mobility Speed (m/s)",
                "avg_pdr": "Packet Delivery Ratio",
                "avg_delay": "Average Delay (ms)",
                "avg_jitter": "Delay Jitter (ms)",
                "throughput": "Throughput (kbps)",
            },
        )
        fig_3d.write_html(str(self.output_dir / "interactive_3d_analysis.html"))

        # Interactive time series if time data exists
        if "time" in self.valid_data.columns:
            fig_ts = px.line(
                self.valid_data,
                x="time",
                y=["avg_pdr", "avg_delay", "throughput"],
                facet_col="speed",
                title="Time Series Analysis by Mobility Speed",
            )
            fig_ts.write_html(str(self.output_dir / "time_series_analysis.html"))

        # Parallel coordinates plot
        numeric_cols = [
            "speed",
            "avg_pdr",
            "avg_delay",
            "avg_jitter",
            "routing_overhead",
            "mac_efficiency",
        ]
        available_cols = [col for col in numeric_cols if col in self.valid_data.columns]

        if len(available_cols) > 3:
            fig_parallel = px.parallel_coordinates(
                self.valid_data[available_cols],
                color="speed",
                title="Parallel Coordinates: Multi-dimensional Performance Analysis",
            )
            fig_parallel.write_html(str(self.output_dir / "parallel_coordinates.html"))

    def _plot_network_characteristics(self):
        """Plot network topology and characteristics."""
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle("Network Characteristics Analysis", fontsize=14, fontweight="bold")

        # Network density vs performance
        ax = axes[0, 0]
        if "network_density" in self.valid_data.columns:
            sns.scatterplot(
                data=self.valid_data,
                x="network_density",
                y="avg_pdr",
                hue="speed",
                ax=ax,
                s=100,
            )
            ax.set_title("Network Density vs PDR")
            ax.set_xlabel("Network Density (nodes/km²)")
            ax.set_ylabel("Packet Delivery Ratio")

        # Mobility speed distribution
        ax = axes[0, 1]
        if "avg_mobility_speed" in self.valid_data.columns:
            sns.histplot(
                data=self.valid_data,
                x="avg_mobility_speed",
                hue="speed",
                multiple="stack",
                ax=ax,
            )
            ax.set_title("Mobility Speed Distribution")
            ax.set_xlabel("Average Mobility Speed (m/s)")

        # MAC efficiency analysis
        ax = axes[1, 0]
        if "mac_efficiency" in self.valid_data.columns:
            sns.boxplot(data=self.valid_data, x="speed", y="mac_efficiency", ax=ax)
            ax.set_title("MAC Layer Efficiency by Speed")
            ax.set_xlabel("Mobility Speed (m/s)")
            ax.set_ylabel("MAC Efficiency")

        # Routing overhead analysis
        ax = axes[1, 1]
        if "routing_overhead" in self.valid_data.columns:
            sns.violinplot(data=self.valid_data, x="speed", y="routing_overhead", ax=ax)
            ax.set_title("Routing Overhead Distribution")
            ax.set_xlabel("Mobility Speed (m/s)")
            ax.set_ylabel("Routing Overhead Ratio")

        plt.tight_layout()
        plt.savefig(
            self.output_dir / "network_characteristics.png",
            dpi=300,
            bbox_inches="tight",
        )
        plt.close()

    def _plot_metrics_dashboard(self):
        """Create a comprehensive metrics dashboard."""
        fig = plt.figure(figsize=(16, 12))
        gs = gridspec.GridSpec(4, 4, figure=fig)

        fig.suptitle(
            "Network Performance Metrics Dashboard", fontsize=16, fontweight="bold"
        )

        # Main metrics overview
        ax1 = fig.add_subplot(gs[0, :2])
        speed_groups = self.valid_data.groupby("speed")
        speeds = list(speed_groups.groups.keys())
        pdr_means = [group["avg_pdr"].mean() for group in speed_groups]
        delay_means = [group["avg_delay"].mean() for group in speed_groups]

        x = np.arange(len(speeds))
        width = 0.35

        ax1.bar(x - width / 2, pdr_means, width, label="PDR", alpha=0.8)
        ax1.set_xlabel("Mobility Speed (m/s)")
        ax1.set_ylabel("Packet Delivery Ratio", color="blue")
        ax1.tick_params(axis="y", labelcolor="blue")
        ax1.set_xticks(x)
        ax1.set_xticklabels(speeds)

        ax1_twin = ax1.twinx()
        ax1_twin.bar(
            x + width / 2, delay_means, width, label="Delay", color="orange", alpha=0.8
        )
        ax1_twin.set_ylabel("Average Delay (ms)", color="orange")
        ax1_twin.tick_params(axis="y", labelcolor="orange")

        # Performance radar chart
        ax2 = fig.add_subplot(gs[0, 2:], polar=True)
        if len(speed_groups) >= 3:
            # Normalize metrics for radar chart
            categories = ["PDR", "Delay (inv)", "Throughput", "MAC Efficiency"]
            speeds_subset = speeds[:3]  # Show first 3 speeds

            for i, speed in enumerate(speeds_subset):
                group = speed_groups.get_group(speed)
                values = [
                    group["avg_pdr"].mean(),
                    1 / (group["avg_delay"].mean() + 1),  # Inverse delay
                    group["throughput"].mean() / group["throughput"].max(),
                    (
                        group["mac_efficiency"].mean()
                        if "mac_efficiency" in group.columns
                        else 0.8
                    ),
                ]
                angles = np.linspace(
                    0, 2 * np.pi, len(categories), endpoint=False
                ).tolist()
                values += values[:1]  # Close the polygon
                angles += angles[:1]

                ax2.plot(angles, values, "o-", linewidth=2, label=f"Speed {speed}")
                ax2.fill(angles, values, alpha=0.25)

            ax2.set_xticks(angles[:-1])
            ax2.set_xticklabels(categories)
            ax2.set_ylim(0, 1)
            ax2.set_title("Performance Radar Chart", size=12, fontweight="bold")
            ax2.legend(loc="upper right", bbox_to_anchor=(1.2, 1.0))

        # Trend analysis
        ax3 = fig.add_subplot(gs[1, :2])
        if len(speeds) > 2:
            # Polynomial trend fitting
            coeffs_pdr = np.polyfit(speeds, pdr_means, 2)
            coeffs_delay = np.polyfit(speeds, delay_means, 2)

            x_trend = np.linspace(min(speeds), max(speeds), 100)
            y_trend_pdr = np.polyval(coeffs_pdr, x_trend)
            y_trend_delay = np.polyval(coeffs_delay, x_trend)

            ax3.scatter(speeds, pdr_means, label="PDR Data", s=50)
            ax3.plot(x_trend, y_trend_pdr, "--", label="PDR Trend", linewidth=2)
            ax3.set_xlabel("Mobility Speed (m/s)")
            ax3.set_ylabel("Packet Delivery Ratio")
            ax3.set_title("Performance Trend Analysis")
            ax3.legend()
            ax3.grid(True, alpha=0.3)

        # Statistical summary
        ax4 = fig.add_subplot(gs[1, 2:])
        metrics_summary = []
        if "avg_pdr" in self.valid_data.columns:
            metrics_summary.append(
                [
                    "PDR",
                    f"{self.valid_data['avg_pdr'].mean():.3f} ± {self.valid_data['avg_pdr'].std():.3f}",
                ]
            )
        if "avg_delay" in self.valid_data.columns:
            metrics_summary.append(
                [
                    "Delay",
                    f"{self.valid_data['avg_delay'].mean():.1f} ± {self.valid_data['avg_delay'].std():.1f} ms",
                ]
            )
        if "throughput" in self.valid_data.columns:
            metrics_summary.append(
                [
                    "Throughput",
                    f"{self.valid_data['throughput'].mean():.1f} ± {self.valid_data['throughput'].std():.1f} kbps",
                ]
            )

        ax4.axis("off")
        table = ax4.table(
            cellText=metrics_summary,
            colLabels=["Metric", "Mean ± Std"],
            loc="center",
            cellLoc="center",
        )
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        table.scale(1, 1.5)
        ax4.set_title("Statistical Summary", fontweight="bold")

        # Detailed metrics breakdown
        ax5 = fig.add_subplot(gs[2:, :2])
        if len(speed_groups) > 0:
            speed_0 = (
                speed_groups.get_group(speeds[0])
                if speeds[0] in speed_groups.groups
                else None
            )
            if speed_0 is not None and len(speed_0) > 0:
                detailed_metrics = [
                    "avg_pdr",
                    "avg_delay",
                    "avg_jitter",
                    "routing_overhead",
                    "mac_efficiency",
                ]
                available_metrics = [
                    m for m in detailed_metrics if m in speed_0.columns
                ]

                if available_metrics:
                    values = [speed_0[m].mean() for m in available_metrics]
                    errors = [speed_0[m].std() for m in available_metrics]

                    bars = ax5.barh(
                        available_metrics, values, xerr=errors, capsize=5, alpha=0.7
                    )
                    ax5.set_xlabel("Metric Value")
                    ax5.set_title(f"Detailed Metrics Breakdown (Speed {speeds[0]} m/s)")
                    ax5.grid(True, alpha=0.3)

                    # Add value labels
                    for bar, value in zip(bars, values):
                        width = bar.get_width()
                        ax5.text(
                            width + max(errors) * 0.1,
                            bar.get_y() + bar.get_height() / 2,
                            f"{value:.3f}",
                            ha="left",
                            va="center",
                        )

        # Performance degradation analysis
        ax6 = fig.add_subplot(gs[2:, 2:])
        if len(speeds) > 1:
            base_pdr = pdr_means[0]  # PDR at lowest speed
            base_delay = delay_means[0]

            degradation_pdr = [(base_pdr - pdr) / base_pdr * 100 for pdr in pdr_means]
            degradation_delay = [
                (delay - base_delay) / base_delay * 100 for delay in delay_means
            ]

            ax6.plot(
                speeds, degradation_pdr, "o-", label="PDR Degradation (%)", linewidth=2
            )
            ax6.plot(
                speeds, degradation_delay, "s-", label="Delay Increase (%)", linewidth=2
            )
            ax6.set_xlabel("Mobility Speed (m/s)")
            ax6.set_ylabel("Performance Change (%)")
            ax6.set_title("Performance Degradation Analysis")
            ax6.legend()
            ax6.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(
            self.output_dir / "metrics_dashboard.png", dpi=300, bbox_inches="tight"
        )
        plt.close()

    def _plot_time_series(self):
        """Generate time series plots if temporal data is available."""
        if "time" not in self.valid_data.columns:
            return

        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle("Time Series Analysis", fontsize=14, fontweight="bold")

        # PDR over time
        ax = axes[0, 0]
        for speed in sorted(self.valid_data["speed"].unique()):
            subset = self.valid_data[self.valid_data["speed"] == speed]
            ax.plot(
                subset["time"], subset["avg_pdr"], marker="o", label=f"Speed {speed}"
            )
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("Packet Delivery Ratio")
        ax.set_title("PDR Time Series")
        ax.legend()
        ax.grid(True, alpha=0.3)

        # Delay over time
        ax = axes[0, 1]
        for speed in sorted(self.valid_data["speed"].unique()):
            subset = self.valid_data[self.valid_data["speed"] == speed]
            ax.plot(
                subset["time"], subset["avg_delay"], marker="s", label=f"Speed {speed}"
            )
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("Average Delay (ms)")
        ax.set_title("Delay Time Series")
        ax.legend()
        ax.grid(True, alpha=0.3)

        # Throughput over time
        ax = axes[1, 0]
        for speed in sorted(self.valid_data["speed"].unique()):
            subset = self.valid_data[self.valid_data["speed"] == speed]
            ax.plot(
                subset["time"], subset["throughput"], marker="^", label=f"Speed {speed}"
            )
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("Throughput (kbps)")
        ax.set_title("Throughput Time Series")
        ax.legend()
        ax.grid(True, alpha=0.3)

        # Routing overhead over time
        ax = axes[1, 1]
        if "routing_overhead" in self.valid_data.columns:
            for speed in sorted(self.valid_data["speed"].unique()):
                subset = self.valid_data[self.valid_data["speed"] == speed]
                ax.plot(
                    subset["time"],
                    subset["routing_overhead"],
                    marker="d",
                    label=f"Speed {speed}",
                )
            ax.set_xlabel("Time (s)")
            ax.set_ylabel("Routing Overhead Ratio")
            ax.set_title("Routing Overhead Time Series")
            ax.legend()
            ax.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(
            self.output_dir / "time_series_analysis.png", dpi=300, bbox_inches="tight"
        )
        plt.close()


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Advanced Network Performance Plot Generator"
    )
    parser.add_argument("--results", default="results.csv", help="Results CSV file")
    parser.add_argument("--output-dir", default=".", help="Output directory for plots")
    parser.add_argument(
        "--no-interactive", action="store_true", help="Skip interactive HTML plots"
    )

    args = parser.parse_args()

    # Monkey patch for interactive plots if not available
    if args.no_interactive:

        def dummy_write_html(*args, **kwargs):
            pass

        go.Figure.write_html = dummy_write_html
        px.scatter_3d = lambda *args, **kwargs: None
        px.line = lambda *args, **kwargs: None
        px.parallel_coordinates = lambda *args, **kwargs: None

    try:
        plotter = AdvancedPlotGenerator(args.results, args.output_dir)
        plotter.generate_all_plots()
        print(f"Successfully generated plots in {args.output_dir}")
    except Exception as e:
        print(f"Error generating plots: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()

