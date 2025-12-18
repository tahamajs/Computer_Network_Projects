# Phase4 Advanced Networking - Makefile

CXX = g++
CXXFLAGS = -std=c++17 -O2 -Wall -Wextra -I.

# Binary directory
BINDIR = bin

# Source directories
ROUTING_DIR = src/routing
SIMULATION_DIR = src/simulation

# Targets
TARGETS = distance_vector link_state path_vector qos_routing network_simulator performance_analysis byzantine ml_routing blockchain sdn_routing neuromorphic swarm_routing holographic

.PHONY: all clean dirs $(TARGETS)

all: dirs $(TARGETS)

dirs:
	mkdir -p $(BINDIR)

distance_vector: dirs $(ROUTING_DIR)/distance_vector/distance_vector.cpp
	$(CXX) $(CXXFLAGS) $(word 2,$^) -o $(BINDIR)/$@

link_state: dirs $(ROUTING_DIR)/link_state/link_state.cpp
	$(CXX) $(CXXFLAGS) $(word 2,$^) -o $(BINDIR)/$@

path_vector: dirs $(ROUTING_DIR)/path_vector/path_vector.cpp
	$(CXX) $(CXXFLAGS) $(word 2,$^) -o $(BINDIR)/$@

qos_routing: dirs $(ROUTING_DIR)/qos_routing/qos_routing.cpp
	$(CXX) $(CXXFLAGS) $(word 2,$^) -o $(BINDIR)/$@

network_simulator: dirs $(SIMULATION_DIR)/network_simulator.cpp
	$(CXX) $(CXXFLAGS) $(word 2,$^) -o $(BINDIR)/$@

performance_analysis: dirs $(SIMULATION_DIR)/performance_analysis.cpp
	$(CXX) $(CXXFLAGS) $(word 2,$^) -o $(BINDIR)/$@

byzantine: dirs $(ROUTING_DIR)/byzantine_routing.cpp
	$(CXX) $(CXXFLAGS) $(word 2,$^) -o $(BINDIR)/$@

ml_routing: dirs $(ROUTING_DIR)/ml_routing.cpp
	$(CXX) $(CXXFLAGS) $(word 2,$^) -o $(BINDIR)/$@

blockchain: dirs $(ROUTING_DIR)/blockchain_routing.cpp
	$(CXX) $(CXXFLAGS) $(word 2,$^) -o $(BINDIR)/$@

sdn_routing: dirs $(ROUTING_DIR)/sdn_routing.cpp
	$(CXX) $(CXXFLAGS) $(word 2,$^) -o $(BINDIR)/$@

neuromorphic: dirs $(ROUTING_DIR)/neuromorphic_routing.cpp
	$(CXX) $(CXXFLAGS) $(word 2,$^) -o $(BINDIR)/$@

swarm_routing: dirs $(ROUTING_DIR)/swarm_routing.cpp
	$(CXX) $(CXXFLAGS) $(word 2,$^) -o $(BINDIR)/$@

holographic: dirs $(ROUTING_DIR)/holographic_routing.cpp
	$(CXX) $(CXXFLAGS) $(word 2,$^) -o $(BINDIR)/$@

clean:
	rm -rf $(BINDIR)

help:
	@echo "Phase4 Advanced Networking Build System"
	@echo ""
	@echo "Core Components:"
	@echo "  distance_vector     - Distance Vector with hold-down timers"
	@echo "  link_state         - Link State with LSP flooding"
	@echo "  path_vector        - Path Vector (BGP-like)"
	@echo "  qos_routing        - QoS-aware constraint routing"
	@echo "  network_simulator  - Event-driven network simulation"
	@echo "  performance_analysis - Protocol comparison tool"
	@echo ""
	@echo "Advanced Components:"
	@echo "  byzantine          - Byzantine fault tolerance"
	@echo "  ml_routing         - Machine learning enhanced routing"
	@echo "  blockchain         - Blockchain consensus routing"
	@echo "  sdn_routing        - SDN/NFV programmable networking"
	@echo "  neuromorphic       - Brain-inspired spiking neural routing"
	@echo "  swarm_routing      - Ant colony and particle swarm routing"
	@echo "  holographic        - Multi-dimensional holographic routing"
	@echo ""
	@echo "Build Targets:"
	@echo "  all                - Build all components"
	@echo "  clean              - Remove all binaries"
	@echo "  test               - Run basic tests"
	@echo ""
	@echo "Demo Targets:"
	@echo "  demos              - Run all protocol demonstrations"
	@echo "  ns2                - Run NS-2 wireless experiments"
	@echo "  plots              - Generate analysis plots"
	@echo ""
	@echo "Usage:"
	@echo "  make all                    # Build everything"
	@echo "  make distance_vector        # Build specific component"
	@echo "  make demos                  # Run demonstrations"
	@echo "  ./bin/distance_vector       # Run component"
	@echo "  ./scripts/run_demos.sh      # Full demo suite"

# Run demonstrations
.PHONY: demos ns2 plots

demos:
	./scripts/run_demos.sh

ns2:
	./scripts/run_ns2_experiments.sh

plots:
	./scripts/generate_plots.sh

# Development targets
.PHONY: test test-dv test-ls

test: test-dv test-ls

test-dv: distance_vector
	@echo "Testing Distance Vector..."
	./$(BINDIR)/distance_vector > /dev/null && echo "✓ DV test passed"

test-ls: link_state
	@echo "Testing Link State..."
	./$(BINDIR)/link_state topologies/ring_topo.txt > /dev/null && echo "✓ LS test passed"

