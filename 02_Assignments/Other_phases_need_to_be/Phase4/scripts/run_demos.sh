#!/bin/bash
# run_demos.sh - Run all routing protocol demonstrations

set -e

echo "Running Phase4 Routing Protocol Demonstrations"
echo "==============================================="

# Create results directory
mkdir -p results

# Run Distance Vector
echo "Running Distance Vector with Hold-Down Timers..."
./bin/distance_vector > results/dv_holddown.log 2>&1
echo "DV log saved to results/dv_holddown.log"

# Run Link State
echo "Running Link State with LSP Flooding..."
./bin/link_state topologies/ring_topo.txt > results/ls_flooding.log 2>&1
echo "LS log saved to results/ls_flooding.log"

# Run Path Vector
echo "Running Path Vector (BGP-like)..."
./bin/path_vector > results/pv_loop_prevention.log 2>&1
echo "PV log saved to results/pv_loop_prevention.log"

# Run QoS Routing
echo "Running QoS-Aware Routing..."
./bin/qos_routing > results/qos_constraint_routing.log 2>&1
echo "QoS log saved to results/qos_constraint_routing.log"

# Run Network Simulator
echo "Running Network Simulator with Fault Injection..."
./bin/network_simulator > results/network_fault_simulation.log 2>&1
echo "Simulator log saved to results/network_fault_simulation.log"

# Run Performance Analysis
echo "Running Protocol Performance Comparison..."
./bin/performance_analysis > results/protocol_comparison.log 2>&1
echo "Analysis log saved to results/protocol_comparison.log"

# Run Byzantine Fault Tolerance Demo
echo "Running Byzantine Fault Tolerance Demo..."
./bin/byzantine > results/byzantine_demo.log 2>&1
echo "Byzantine demo log saved"

# Run Machine Learning Routing Demo
echo "Running Machine Learning Routing Demo..."
./bin/ml_routing > results/ml_routing_demo.log 2>&1
echo "ML routing demo log saved"

# Run Blockchain Routing Demo
echo "Running Blockchain Routing Demo..."
./bin/blockchain > results/blockchain_demo.log 2>&1
echo "Blockchain demo log saved"

# Run SDN/NFV Routing Demo
echo "Running SDN/NFV Routing Demo..."
./bin/sdn_routing > results/sdn_demo.log 2>&1
echo "SDN demo log saved"

# Run Neuromorphic Routing Demo
echo "Running Neuromorphic Routing Demo..."
./bin/neuromorphic > results/neuromorphic_demo.log 2>&1
echo "Neuromorphic demo log saved"

# Run Swarm Intelligence Demo
echo "Running Swarm Intelligence Routing Demo..."
./bin/swarm_routing > results/swarm_demo.log 2>&1
echo "Swarm intelligence demo log saved"

# Run Holographic Routing Demo
echo "Running Holographic Routing Demo..."
./bin/holographic > results/holographic_demo.log 2>&1
echo "Holographic demo log saved"

echo "All demonstrations completed!"
echo "Results are in results/ directory:"
ls -la results/
