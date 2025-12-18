#!/bin/bash
# test_build.sh - Test that all components build successfully

set -e

echo "Testing Phase4 Build System"
echo "==========================="

# Clean previous build
make clean

# Test individual components
echo "Testing individual component builds..."

make distance_vector
echo "✓ Distance Vector built"

make link_state
echo "✓ Link State built"

make path_vector
echo "✓ Path Vector built"

make qos_routing
echo "✓ QoS Routing built"

make network_simulator
echo "✓ Network Simulator built"

make performance_analysis
echo "✓ Performance Analysis built"

# Test full build
echo ""
echo "Testing full build..."
make clean
make all
echo "✓ Full build completed"

# Verify binaries exist
echo ""
echo "Verifying binaries..."
for bin in distance_vector link_state path_vector qos_routing network_simulator performance_analysis; do
    if [ -x "bin/$bin" ]; then
        echo "✓ $bin executable found"
    else
        echo "✗ $bin executable missing"
        exit 1
    fi
done

echo ""
echo "Build tests passed! All components ready."
echo "You can now run:"
echo "  ./scripts/run_demos.sh        # Run all demonstrations"
echo "  ./scripts/generate_plots.sh  # Generate analysis plots"

