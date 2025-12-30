#!/usr/bin/env python3
"""
Master Plot Generation Orchestrator

This script serves as the central coordinator for generating all visualization
plots required for the TCP-friendly rate control analysis. It automatically
executes each individual plotting script in sequence, ensuring that all
required visualizations are created consistently and efficiently.

The script maintains a registry of all plotting modules and handles execution
errors gracefully, providing clear feedback about which plots succeeded or failed.

Key Features:
- Automated execution of all plotting scripts
- Sequential processing with error handling
- Centralized plot generation management
- Clear success/failure reporting
- Configurable paths via config.json

Author: Computer Networks CA Phase 2
Dependencies: pathlib, subprocess, sys, json
"""

from pathlib import Path
import subprocess
import sys
import json


def load_config():
    """Load configuration from config.json file."""
    config_path = Path(__file__).resolve().parent.parent / "config.json"
    if config_path.exists():
        with open(config_path, "r") as f:
            return json.load(f)
    else:
        # Fallback defaults
        return {
            "scripts_dir": "scripts",
            "logs_dir": "logs",
            "results_dir": "results",
            "plots_dir": "plots",
        }


# Load configuration
config = load_config()

# Registry of all plotting scripts to execute
# These scripts are located in the scripts directory as specified in config
SCRIPTS = [
    "plot_rate_adaptation.py",  # UDP rate adaptation time-series
    "plot_throughput_comparison.py",  # Throughput comparison across scenarios
    "plot_fairness_analysis.py",  # Jain's Fairness Index visualization
    "plot_packet_loss.py",  # Packet loss analysis with log scale
    "plot_delay_analysis.py",  # End-to-end delay stability analysis
]


def run_script(script_name):
    """
    Execute a single plotting script and report the result.

    This function locates the specified script, verifies its existence,
    and executes it using the same Python interpreter. The script is run
    from the code directory to ensure correct file path resolution.

    Args:
        script_name (str): Name of the plotting script to execute

    Returns:
        bool: True if script executed successfully (return code 0), False otherwise
    """
    base = Path(__file__).resolve().parent  # scripts/ directory
    script = base / script_name

    # Verify script exists before attempting execution
    if not script.exists():
        print(f"ERROR: Missing script: {script}")
        return False

    print(f"Executing {script_name}...")

    # Execute the script using subprocess
    # Run from code/ directory for correct relative path resolution
    code_dir = Path(__file__).resolve().parent.parent

    # Execute either AWK scripts or Python scripts appropriately
    if script_name.endswith(".awk"):
        result = subprocess.run(["awk", "-f", str(script), "out.tr"], cwd=str(code_dir))
    else:
        result = subprocess.run([sys.executable, str(script)], cwd=str(code_dir))

    # Check execution result
    success = result.returncode == 0
    if success:
        print(f"✓ {script_name} completed successfully")
    else:
        print(f"✗ {script_name} failed with return code {result.returncode}")

    return success


def main():
    """
    Main execution function that orchestrates the complete plot generation process.

    This function provides user feedback about the generation process, executes
    all registered plotting scripts in sequence, and reports the overall outcome.
    The process is designed to be robust - individual script failures don't stop
    the execution of remaining scripts.

    Execution Flow:
    1. Display startup message with script location info
    2. Execute each plotting script in sequence
    3. Track overall success status
    4. Report final outcome with appropriate messaging
    """
    print("=" * 60)
    print("TCP-Friendly Rate Control - Plot Generation Orchestrator")
    print("=" * 60)
    print("Generating all visualization plots...")
    print(f"Scripts located in: {Path(__file__).resolve().parent}")
    print("")

    success = True  # Track overall success status

    # Execute each plotting script in sequence
    for script_name in SCRIPTS:
        script_success = run_script(script_name)
        success = success and script_success  # All must succeed for overall success

    print("")
    print("=" * 60)

    # Report final outcome
    plots_dir = config.get("plots_dir", "plots")
    if success:
        print("🎉 SUCCESS: All plots generated successfully!")
        print(f"Generated files are located in the '{plots_dir}/' directory:")
        print("  - throughput_comparison.png/pdf")
        print("  - fairness_analysis.png/pdf")
        print("  - udp_rate_adaptation.png/pdf")
        print("  - packet_loss_analysis.png/pdf")
        print("  - delay_analysis.png/pdf")
    else:
        print("⚠️  WARNING: Some plots failed to generate.")
        print("Check the output above for specific error messages.")
        print("Successful plots are available in the 'plots/' directory.")

    print("=" * 60)


if __name__ == "__main__":
    main()
