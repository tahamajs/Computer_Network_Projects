#!/bin/bash
# build_all.sh - Build all C++ components for Phase4

set -e

echo "Building Phase4 Advanced Networking Components"
echo "==============================================="

# Create bin directory
mkdir -p bin

# Build Distance Vector
echo "Building Distance Vector..."
g++ -std=c++17 -O2 -I. src/routing/distance_vector/distance_vector.cpp -o bin/distance_vector

# Build Link State
echo "Building Link State..."
g++ -std=c++17 -O2 -I. src/routing/link_state/link_state.cpp -o bin/link_state

# Build Path Vector
echo "Building Path Vector..."
g++ -std=c++17 -O2 -I. src/routing/path_vector/path_vector.cpp -o bin/path_vector

# Build QoS Routing
echo "Building QoS Routing..."
g++ -std=c++17 -O2 -I. src/routing/qos_routing/qos_routing.cpp -o bin/qos_routing

# Build Network Simulator
echo "Building Network Simulator..."
g++ -std=c++17 -O2 -I. src/simulation/network_simulator.cpp -o bin/network_simulator

# Build Performance Analysis
echo "Building Performance Analysis..."
g++ -std=c++17 -O2 -I. src/simulation/performance_analysis.cpp -o bin/performance_analysis

echo "All components built successfully!"
echo "Executables are in bin/ directory:"
ls -la bin/
