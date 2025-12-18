# Phase4 Advanced Networking - Makefile

CXX = g++
CXXFLAGS = -std=c++17 -O2 -Wall -Wextra -I.

# Binary directory
BINDIR = bin

# Source directories
ROUTING_DIR = src/routing
SIMULATION_DIR = src/simulation

# Targets
TARGETS = distance_vector link_state path_vector qos_routing network_simulator performance_analysis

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

clean:
	rm -rf $(BINDIR)

help:
	@echo "Phase4 Advanced Networking Build System"
	@echo ""
	@echo "Targets:"
	@echo "  all                 - Build all components"
	@echo "  distance_vector     - Build DV routing"
	@echo "  link_state         - Build LS routing"
	@echo "  path_vector        - Build PV routing"
	@echo "  qos_routing        - Build QoS routing"
	@echo "  network_simulator  - Build network simulator"
	@echo "  performance_analysis - Build analysis tool"
	@echo "  clean              - Remove all binaries"
	@echo "  help               - Show this help"
	@echo ""
	@echo "Usage:"
	@echo "  make all           # Build everything"
	@echo "  make distance_vector # Build specific component"
	@echo "  ./bin/distance_vector # Run component"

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
