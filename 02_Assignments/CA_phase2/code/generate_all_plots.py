#!/usr/bin/env python3
"""
Master Visualization Generator for CA Phase 2
Beautiful Python implementation to generate all analysis plots automatically
"""

import subprocess
import sys
import os
import time
from pathlib import Path

def run_command(cmd, description):
    """Run a command with proper error handling and output"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True,
                              capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"   Error output: {e.stderr}")
        return False

def check_dependencies():
    """Check if required dependencies are available"""
    print("🔍 Checking dependencies...")

    # Check Python modules
    required_modules = ['matplotlib', 'numpy']
    missing_modules = []

    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing_modules.append(module)

    if missing_modules:
        print(f"❌ Missing required Python modules: {', '.join(missing_modules)}")
        print("💡 Install with: pip install matplotlib numpy")
        return False

    # Check if result files exist
    required_files = [
        'tcp_only_results.txt',
        'uncontrolled_udp_results.txt',
        'controlled_udp_results.txt'
    ]

    missing_files = [f for f in required_files if not os.path.exists(f)]

    if missing_files:
        print(f"❌ Missing result files: {', '.join(missing_files)}")
        print("💡 Run ./run_complete_analysis.sh first to generate simulation results")
        return False

    print("✅ All dependencies satisfied")
    return True

def generate_visualization(script_name, plot_name):
    """Generate a single visualization"""
    base_dir = Path(__file__).resolve().parent
    script_path = base_dir / f"plot_{script_name}.py"

    if not script_path.exists():
        print(f"❌ Plot script not found: {script_path}")
        return False

    return run_command(f"python3 \"{script_path}\"", f"Generating {plot_name}")

def main():
    """Main function to generate all visualizations"""

    print("=" * 60)
    print("🎨 CA Phase 2 - Complete Visualization Generator")
    print("=" * 60)
    print()

    # Check dependencies
    if not check_dependencies():
        print("\n❌ Cannot proceed due to missing dependencies")
        sys.exit(1)

    print("\n🚀 Starting visualization generation...")
    print()

    # Track success/failure
    results = {}
    start_time = time.time()

    # Generate visualizations
    visualizations = [
        ("rate_adaptation", "UDP Rate Adaptation Analysis"),
        ("throughput_comparison", "Throughput Comparison Analysis"),
        ("fairness_analysis", "Jain's Fairness Index Analysis"),
        ("packet_loss", "Packet Loss Analysis"),
        ("delay_analysis", "Delay Analysis")
    ]

    for script_name, plot_name in visualizations:
        success = generate_visualization(script_name, plot_name)
        results[plot_name] = success
        print()

    # Summary
    end_time = time.time()
    duration = end_time - start_time

    print("=" * 60)
    print("📊 VISUALIZATION GENERATION SUMMARY")
    print("=" * 60)

    successful = sum(1 for success in results.values() if success)
    total = len(results)

    print(f"⏱️  Total time: {duration:.2f} seconds")
    print(f"📈 Success rate: {successful}/{total} plots generated")
    print()

    # List generated files
    print("📁 Generated visualization files:")
    output_files = [
        "udp_rate_adaptation.png",
        "udp_rate_adaptation.pdf",
        "throughput_comparison.png",
        "throughput_comparison.pdf",
        "fairness_analysis.png",
        "fairness_analysis.pdf",
        "packet_loss_analysis.png",
        "packet_loss_analysis.pdf",
        "delay_analysis.png",
        "delay_analysis.pdf"
    ]

    generated_count = 0
    for file in output_files:
        if os.path.exists(file):
            file_size = os.path.getsize(file) / 1024  # KB
            print(f"   ✅ {file} ({file_size:.1f} KB)")
            generated_count += 1
        else:
            print(f"   ❌ {file} (not generated)")

    print(f"\n📊 Total files generated: {generated_count}/{len(output_files)}")
    print()

    # Detailed results
    print("🎯 Detailed Results:")
    for plot_name, success in results.items():
        status = "✅ SUCCESS" if success else "❌ FAILED"
        print(f"   {status}: {plot_name}")

    print()
    print("=" * 60)

    if successful == total:
        print("🎉 ALL VISUALIZATIONS GENERATED SUCCESSFULLY!")
        print()
        print("📖 Next steps:")
        print("   1. View PNG files for high-quality images")
        print("   2. Use PDF files for publication-quality vector graphics")
        print("   3. Include plots in your CA Phase 2 report")
        print("   4. Update report.tex with new figure references")
    else:
        print(f"⚠️  {successful}/{total} visualizations completed successfully")
        print("💡 Check error messages above and ensure all dependencies are installed")

    print("=" * 60)

if __name__ == "__main__":
    main()