#!/usr/bin/env python3
"""
Interactive Learning Exercises for AODV and Distance Vector Routing

This module provides hands-on exercises to help understand:
1. AODV route discovery mechanisms
2. Distance vector convergence processes
3. Network performance analysis
4. Protocol optimization techniques

Each exercise includes:
- Theoretical background
- Interactive simulations
- Performance analysis
- Self-assessment questions
"""

import numpy as np
import matplotlib.pyplot as plt
import networkx as nx
from typing import Dict, List, Tuple, Optional, Any
import random
import time
from dataclasses import dataclass
from abc import ABC, abstractmethod
import json


@dataclass
class NetworkNode:
    """Represents a node in the network."""
    id: int
    position: Tuple[float, float]
    neighbors: List[int]
    energy: float = 100.0
    sequence_number: int = 0

    def distance_to(self, other: 'NetworkNode') -> float:
        """Calculate Euclidean distance to another node."""
        return np.sqrt((self.position[0] - other.position[0])**2 +
                      (self.position[1] - other.position[1])**2)


@dataclass
class AODVRouteRequest:
    """AODV RREQ message structure."""
    src_id: int
    src_seq: int
    dst_id: int
    dst_seq: int
    hop_count: int
    broadcast_id: int
    originator_ip: str
    timestamp: float


@dataclass
class AODVRouteReply:
    """AODV RREP message structure."""
    src_id: int
    dst_id: int
    dst_seq: int
    hop_count: int
    lifetime: float
    timestamp: float


class NetworkSimulator(ABC):
    """Base class for network simulations."""

    def __init__(self, num_nodes: int = 5, area_size: Tuple[float, float] = (100, 100)):
        self.num_nodes = num_nodes
        self.area_size = area_size
        self.nodes: Dict[int, NetworkNode] = {}
        self.current_time = 0.0
        self.initialize_network()

    def initialize_network(self):
        """Initialize network topology."""
        # Create nodes
        for i in range(self.num_nodes):
            position = (random.uniform(0, self.area_size[0]),
                       random.uniform(0, self.area_size[1]))
            self.nodes[i] = NetworkNode(id=i, position=position, neighbors=[])

        # Create random connections (adjacency)
        transmission_range = min(self.area_size) / 4
        for i in range(self.num_nodes):
            for j in range(i+1, self.num_nodes):
                if self.nodes[i].distance_to(self.nodes[j]) <= transmission_range:
                    self.nodes[i].neighbors.append(j)
                    self.nodes[j].neighbors.append(i)

    def visualize_network(self, highlight_nodes: List[int] = None,
                         highlight_edges: List[Tuple[int, int]] = None):
        """Visualize the network topology."""
        plt.figure(figsize=(10, 8))

        # Create graph
        G = nx.Graph()
        pos = {}

        for node_id, node in self.nodes.items():
            G.add_node(node_id)
            pos[node_id] = node.position

            # Add edges
            for neighbor in node.neighbors:
                if neighbor > node_id:  # Avoid duplicate edges
                    G.add_edge(node_id, neighbor)

        # Draw network
        nx.draw(G, pos, with_labels=True, node_color='lightblue',
               node_size=500, font_size=16, font_weight='bold')

        # Highlight specific nodes
        if highlight_nodes:
            nx.draw_networkx_nodes(G, pos, nodelist=highlight_nodes,
                                 node_color='red', node_size=600)

        # Highlight specific edges
        if highlight_edges:
            nx.draw_networkx_edges(G, pos, edgelist=highlight_edges,
                                 edge_color='red', width=3)

        plt.title(f"Network Topology ({self.num_nodes} nodes)")
        plt.axis('equal')
        plt.grid(True, alpha=0.3)
        plt.show()

    @abstractmethod
    def run_simulation(self):
        """Run the specific simulation."""
        pass


class AODVExercise(NetworkSimulator):
    """Interactive AODV route discovery exercise."""

    def __init__(self, num_nodes: int = 6):
        super().__init__(num_nodes)
        self.route_cache: Dict[Tuple[int, int], List[int]] = {}
        self.rreq_history: List[AODVRouteRequest] = []
        self.rrep_history: List[AODVRouteReply] = []

    def demonstrate_route_discovery(self, src_id: int, dst_id: int,
                                  step_by_step: bool = True):
        """Demonstrate AODV route discovery process."""
        print(f"\n=== AODV Route Discovery: Node {src_id} → Node {dst_id} ===")

        # Check if route already exists
        if (src_id, dst_id) in self.route_cache:
            print("Route already exists in cache!")
            route = self.route_cache[(src_id, dst_id)]
            print(f"Cached route: {' → '.join(map(str, route))}")
            return route

        # Step 1: Source broadcasts RREQ
        rreq = AODVRouteRequest(
            src_id=src_id,
            src_seq=self.nodes[src_id].sequence_number,
            dst_id=dst_id,
            dst_seq=0,  # Unknown destination sequence
            hop_count=0,
            broadcast_id=random.randint(1, 1000),
            originator_ip=f"192.168.1.{src_id}",
            timestamp=self.current_time
        )

        print(f"\n1. Source Node {src_id} broadcasts RREQ:")
        print(f"   RREQ: src={rreq.src_id}, dst={rreq.dst_id}, hop_count={rreq.hop_count}")

        self.rreq_history.append(rreq)

        # Step 2: Flood RREQ through network
        visited = set([src_id])
        queue = [(src_id, [src_id])]  # (current_node, path)

        found_route = None

        while queue and not found_route:
            current_node, path = queue.pop(0)

            if step_by_step:
                print(f"\n   Node {current_node} receives RREQ")
                print(f"   Current path: {' → '.join(map(str, path))}")
                input("   Press Enter to continue...")

            # Check if destination reached
            if current_node == dst_id:
                found_route = path
                break

            # Forward to neighbors
            for neighbor in self.nodes[current_node].neighbors:
                if neighbor not in visited:
                    visited.add(neighbor)
                    new_path = path + [neighbor]

                    if step_by_step:
                        print(f"   Forwarding to neighbor {neighbor}")
                        self.visualize_network(highlight_nodes=[current_node, neighbor],
                                              highlight_edges=[(current_node, neighbor)])

                    queue.append((neighbor, new_path))

        # Step 3: Send RREP back if route found
        if found_route:
            print("
2. Route found! Sending RREP back...")

            # Create RREP
            rrep = AODVRouteReply(
                src_id=src_id,
                dst_id=dst_id,
                dst_seq=self.nodes[dst_id].sequence_number,
                hop_count=len(found_route) - 1,
                lifetime=30.0,  # 30 seconds
                timestamp=self.current_time
            )

            self.rrep_history.append(rrep)

            # Cache the route
            self.route_cache[(src_id, dst_id)] = found_route
            self.route_cache[(dst_id, src_id)] = list(reversed(found_route))

            print(f"   RREP: hop_count={rrep.hop_count}, lifetime={rrep.lifetime}s")
            print(f"   Final route: {' → '.join(map(str, found_route))}")

            return found_route
        else:
            print("\n2. No route found to destination!")
            return None

    def run_interactive_exercise(self):
        """Run interactive AODV learning exercise."""
        print("=== AODV Route Discovery Interactive Exercise ===")
        print("This exercise will help you understand how AODV discovers routes on-demand.")

        # Show initial network
        print("\nInitial network topology:")
        self.visualize_network()

        # Let user choose source and destination
        while True:
            try:
                src = int(input(f"\nChoose source node (0-{self.num_nodes-1}): "))
                dst = int(input(f"Choose destination node (0-{self.num_nodes-1}): "))

                if src == dst:
                    print("Source and destination must be different!")
                    continue

                if src not in self.nodes or dst not in self.nodes:
                    print("Invalid node IDs!")
                    continue

                break
            except ValueError:
                print("Please enter valid node numbers!")

        # Run route discovery
        step_by_step = input("\nShow step-by-step process? (y/n): ").lower() == 'y'
        route = self.demonstrate_route_discovery(src, dst, step_by_step)

        # Show final result
        if route:
            print(f"\n✓ Route successfully discovered: {' → '.join(map(str, route))}")
            self.visualize_network(highlight_nodes=route,
                                 highlight_edges=[(route[i], route[i+1]) for i in range(len(route)-1)])
        else:
            print("\n✗ No route could be found!")

        # Quiz
        self.run_aodv_quiz()

    def run_aodv_quiz(self):
        """Run AODV knowledge assessment quiz."""
        print("\n=== AODV Knowledge Quiz ===")

        questions = [
            {
                "question": "What does AODV stand for?",
                "options": ["A. Ad hoc On-Demand Distance Vector",
                           "B. Advanced Optimized Distance Vector",
                           "C. Automatic On-Demand Vector routing"],
                "answer": "A",
                "explanation": "AODV stands for Ad hoc On-Demand Distance Vector routing protocol."
            },
            {
                "question": "When does AODV initiate route discovery?",
                "options": ["A. Periodically for all destinations",
                           "B. Only when a route is needed",
                           "C. When network topology changes"],
                "answer": "B",
                "explanation": "AODV is a reactive protocol that discovers routes on-demand."
            },
            {
                "question": "What message type does AODV use to discover routes?",
                "options": ["A. HELLO", "B. RREQ", "C. UPDATE"],
                "answer": "B",
                "explanation": "RREQ (Route Request) messages are broadcast to discover routes."
            }
        ]

        score = 0
        for i, q in enumerate(questions, 1):
            print(f"\nQuestion {i}: {q['question']}")
            for option in q['options']:
                print(f"  {option}")

            answer = input("Your answer: ").strip().upper()
            if answer == q['answer']:
                print("✓ Correct!")
                score += 1
            else:
                print("✗ Incorrect!")
            print(f"   Explanation: {q['explanation']}")

        print(f"\nQuiz complete! Score: {score}/{len(questions)}")


class DVExercise(NetworkSimulator):
    """Interactive Distance Vector routing exercise."""

    def __init__(self, num_nodes: int = 5):
        super().__init__(num_nodes)
        self.distance_tables: Dict[int, Dict[int, int]] = {}
        self.next_hop_tables: Dict[int, Dict[int, int]] = {}
        self.initialize_dv_tables()

    def initialize_dv_tables(self):
        """Initialize distance vector tables."""
        for node_id in self.nodes:
            self.distance_tables[node_id] = {}
            self.next_hop_tables[node_id] = {}

            # Initialize self-distance
            self.distance_tables[node_id][node_id] = 0
            self.next_hop_tables[node_id][node_id] = node_id

            # Initialize neighbor distances
            for neighbor in self.nodes[node_id].neighbors:
                distance = int(self.nodes[node_id].distance_to(self.nodes[neighbor]))
                self.distance_tables[node_id][neighbor] = distance
                self.next_hop_tables[node_id][neighbor] = neighbor

            # Set infinity for unknown destinations
            for other_id in self.nodes:
                if other_id not in self.distance_tables[node_id]:
                    self.distance_tables[node_id][other_id] = float('inf')
                    self.next_hop_tables[node_id][other_id] = -1

    def demonstrate_dv_convergence(self, max_iterations: int = 10,
                                 step_by_step: bool = True):
        """Demonstrate DV convergence process."""
        print("
=== Distance Vector Convergence Demonstration ===")

        converged = False
        iteration = 0

        while not converged and iteration < max_iterations:
            iteration += 1
            print(f"\n--- Iteration {iteration} ---")

            converged = True
            changes_made = []

            # Each node sends its distance vector to neighbors
            for sender_id in self.nodes:
                for receiver_id in self.nodes[sender_id].neighbors:
                    if step_by_step:
                        print(f"\nNode {sender_id} sends DV to neighbor {receiver_id}")
                        self.print_distance_table(sender_id)

                    # Receiver updates its table based on sender's information
                    updated = self.update_from_neighbor(sender_id, receiver_id)

                    if updated:
                        converged = False
                        changes_made.append(f"{receiver_id} updated from {sender_id}")

            if changes_made:
                print(f"Changes in iteration {iteration}:")
                for change in changes_made:
                    print(f"  - {change}")
            else:
                print("No changes in this iteration")

            if step_by_step:
                input("\nPress Enter for next iteration...")

        if converged:
            print(f"\n✓ Convergence achieved in {iteration} iterations!")
        else:
            print(f"\n⚠ Maximum iterations ({max_iterations}) reached without convergence")

        # Show final tables
        print("\nFinal Distance Vector Tables:")
        for node_id in sorted(self.nodes.keys()):
            print(f"\nNode {node_id}:")
            self.print_distance_table(node_id)

    def update_from_neighbor(self, sender_id: int, receiver_id: int) -> bool:
        """Update receiver's table based on sender's distance vector."""
        updated = False

        # Get link cost between receiver and sender
        link_cost = int(self.nodes[receiver_id].distance_to(self.nodes[sender_id]))

        # Update distances using Bellman-Ford equation
        for dest_id in self.nodes:
            if dest_id == receiver_id:
                continue  # Don't update self

            # D_receiver(dest) = min( D_receiver(dest),
            #                         D_sender(dest) + link_cost )
            current_distance = self.distance_tables[receiver_id][dest_id]
            sender_distance = self.distance_tables[sender_id][dest_id]

            if sender_distance != float('inf'):
                new_distance = sender_distance + link_cost

                if new_distance < current_distance:
                    self.distance_tables[receiver_id][dest_id] = new_distance
                    self.next_hop_tables[receiver_id][dest_id] = sender_id
                    updated = True

        return updated

    def print_distance_table(self, node_id: int):
        """Print distance table for a node."""
        print(f"  Dest\tDistance\tNext Hop")
        for dest_id in sorted(self.nodes.keys()):
            distance = self.distance_tables[node_id][dest_id]
            next_hop = self.next_hop_tables[node_id][dest_id]

            dist_str = str(distance) if distance != float('inf') else "∞"
            next_hop_str = str(next_hop) if next_hop != -1 else "-"

            print(f"  {dest_id}\t{dist_str}\t\t{next_hop_str}")

    def run_interactive_exercise(self):
        """Run interactive DV learning exercise."""
        print("=== Distance Vector Routing Interactive Exercise ===")
        print("This exercise will help you understand DV convergence.")

        # Show initial network
        print("\nInitial network topology:")
        self.visualize_network()

        # Show initial tables
        print("\nInitial Distance Vector Tables:")
        for node_id in sorted(self.nodes.keys()):
            print(f"\nNode {node_id}:")
            self.print_distance_table(node_id)

        # Run convergence
        step_by_step = input("\nShow step-by-step convergence? (y/n): ").lower() == 'y'
        self.demonstrate_dv_convergence(step_by_step=step_by_step)

        # Quiz
        self.run_dv_quiz()

    def run_dv_quiz(self):
        """Run DV knowledge assessment quiz."""
        print("\n=== Distance Vector Knowledge Quiz ===")

        questions = [
            {
                "question": "What is the main problem DV routing tries to solve?",
                "options": ["A. Finding shortest paths in graphs",
                           "B. Distributed shortest path computation",
                           "C. Centralized network control"],
                "answer": "B",
                "explanation": "DV enables distributed computation of shortest paths."
            },
            {
                "question": "What causes the count-to-infinity problem?",
                "options": ["A. Network congestion",
                           "B. Routing loops",
                           "C. Link failures"],
                "answer": "B",
                "explanation": "Routing loops cause distances to increase to infinity."
            },
            {
                "question": "What does split horizon prevent?",
                "options": ["A. Link failures",
                           "B. Information traveling back to source",
                           "C. Network partitions"],
                "answer": "B",
                "explanation": "Split horizon prevents advertising routes back to the source."
            }
        ]

        score = 0
        for i, q in enumerate(questions, 1):
            print(f"\nQuestion {i}: {q['question']}")
            for option in q['options']:
                print(f"  {option}")

            answer = input("Your answer: ").strip().upper()
            if answer == q['answer']:
                print("✓ Correct!")
                score += 1
            else:
                print("✗ Incorrect!")
            print(f"   Explanation: {q['explanation']}")

        print(f"\nQuiz complete! Score: {score}/{len(questions)}")


class PerformanceAnalysisExercise:
    """Interactive performance analysis exercise."""

    def __init__(self):
        self.results_data = self.generate_sample_data()

    def generate_sample_data(self) -> Dict[str, Any]:
        """Generate sample performance data for analysis."""
        speeds = [0, 5, 10, 15, 20]
        data = {}

        for speed in speeds:
            # Generate realistic performance metrics
            base_pdr = 0.95 * np.exp(-0.02 * speed)
            base_delay = 50 + 5 * speed
            base_overhead = 0.1 + 0.02 * speed

            # Add noise
            pdr_noise = np.random.normal(0, 0.03, 5)
            delay_noise = np.random.normal(0, 10, 5)
            overhead_noise = np.random.normal(0, 0.02, 5)

            data[speed] = {
                'pdr': np.clip(base_pdr + pdr_noise, 0, 1),
                'delay': base_delay + delay_noise,
                'overhead': base_overhead + overhead_noise
            }

        return data

    def analyze_performance_trends(self):
        """Analyze performance trends across mobility speeds."""
        print("=== Performance Analysis Exercise ===")
        print("Analyzing how network performance changes with mobility...")

        speeds = sorted(self.results_data.keys())

        # Calculate averages
        avg_pdr = [np.mean(self.results_data[speed]['pdr']) for speed in speeds]
        avg_delay = [np.mean(self.results_data[speed]['delay']) for speed in speeds]
        avg_overhead = [np.mean(self.results_data[speed]['overhead']) for speed in speeds]

        # Plot results
        fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15, 5))

        # PDR plot
        ax1.plot(speeds, avg_pdr, 'bo-', linewidth=2, markersize=8)
        ax1.set_xlabel('Node Speed (m/s)')
        ax1.set_ylabel('Packet Delivery Ratio')
        ax1.set_title('PDR vs Mobility Speed')
        ax1.grid(True, alpha=0.3)

        # Delay plot
        ax2.plot(speeds, avg_delay, 'ro-', linewidth=2, markersize=8)
        ax2.set_xlabel('Node Speed (m/s)')
        ax2.set_ylabel('Average Delay (ms)')
        ax2.set_title('Delay vs Mobility Speed')
        ax2.grid(True, alpha=0.3)

        # Overhead plot
        ax3.plot(speeds, avg_overhead, 'go-', linewidth=2, markersize=8)
        ax3.set_xlabel('Node Speed (m/s)')
        ax3.set_ylabel('Routing Overhead Ratio')
        ax3.set_title('Overhead vs Mobility Speed')
        ax3.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.show()

        # Analysis questions
        print("\n=== Performance Analysis Questions ===")
        print("1. What trend do you observe in PDR as mobility increases?")
        print("2. How does delay change with mobility?")
        print("3. Why does routing overhead increase with speed?")
        print("4. What are the trade-offs between different metrics?")

    def run_statistical_analysis(self):
        """Demonstrate statistical analysis techniques."""
        print("\n=== Statistical Analysis Exercise ===")

        # Extract data for statistical tests
        speeds = sorted(self.results_data.keys())
        pdr_data = [self.results_data[speed]['pdr'] for speed in speeds]

        # Perform ANOVA
        try:
            from scipy import stats
            f_stat, p_value = stats.f_oneway(*pdr_data)
            print(".4f")
            print(f"ANOVA p-value: {p_value:.4f}")
            print(f"Significant difference: {'Yes' if p_value < 0.05 else 'No'}")
        except ImportError:
            print("SciPy not available for statistical tests")

        # Calculate effect sizes
        for i in range(len(speeds)-1):
            speed1, speed2 = speeds[i], speeds[i+1]
            data1 = self.results_data[speed1]['pdr']
            data2 = self.results_data[speed2]['pdr']

            mean1, mean2 = np.mean(data1), np.mean(data2)
            std1, std2 = np.std(data1), np.std(data2)

            if std1 > 0 and std2 > 0:
                effect_size = (mean1 - mean2) / np.sqrt((std1**2 + std2**2) / 2)
                print(".3f")


def main():
    """Main interactive learning interface."""
    print("=== AODV & Distance Vector Interactive Learning Platform ===")
    print("Choose an exercise to begin learning:")

    exercises = {
        '1': ('AODV Route Discovery', AODVExercise),
        '2': ('Distance Vector Convergence', DVExercise),
        '3': ('Performance Analysis', PerformanceAnalysisExercise)
    }

    while True:
        print("\nAvailable Exercises:")
        for key, (name, _) in exercises.items():
            print(f"  {key}. {name}")

        print("  q. Quit")

        choice = input("\nSelect exercise (1-3) or 'q' to quit: ").strip().lower()

        if choice == 'q':
            print("Thank you for learning!")
            break
        elif choice in exercises:
            exercise_name, exercise_class = exercises[choice]

            try:
                if choice in ['1', '2']:
                    exercise = exercise_class()
                    exercise.run_interactive_exercise()
                else:  # Performance analysis
                    exercise = exercise_class()
                    exercise.analyze_performance_trends()
                    exercise.run_statistical_analysis()
            except Exception as e:
                print(f"Error running exercise: {e}")

            input("\nPress Enter to continue...")
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()