#!/usr/bin/env python3
"""
Advanced Synthetic NS-2 Trace Generator
Creates realistic network simulation traces with complex mobility models,
interference patterns, multi-flow traffic, and various network conditions.
"""

import numpy as np
import pandas as pd
from pathlib import Path
import random
import math
from typing import Dict, List, Tuple, Optional, Any, NamedTuple
from dataclasses import dataclass
import argparse
import json
from scipy.stats import truncnorm, poisson, pareto, expon
import warnings

warnings.filterwarnings("ignore")


class Position(NamedTuple):
    x: float
    y: float
    z: float = 0.0


class Node:
    def __init__(self, node_id: int, initial_pos: Position, max_speed: float):
        self.id = node_id
        self.position = initial_pos
        self.velocity = Position(0, 0, 0)
        self.max_speed = max_speed
        self.energy = 100.0  # Initial energy level
        self.last_update = 0.0
        self.mobility_model = None
        self.neighbor_cache = set()
        self.route_cache = {}  # Destination -> (next_hop, timestamp)

    def update_position(self, time: float, area_bounds: Tuple[float, float]):
        """Update node position based on mobility model."""
        if self.mobility_model:
            self.position, self.velocity = self.mobility_model.update_position(
                self.position, self.velocity, time - self.last_update, area_bounds
            )
        self.last_update = time

        # Energy consumption based on movement
        speed = math.sqrt(self.velocity.x**2 + self.velocity.y**2 + self.velocity.z**2)
        energy_cost = speed * 0.01 * (time - self.last_update)
        self.energy = max(0, self.energy - energy_cost)


class MobilityModel:
    """Base class for mobility models."""

    def update_position(
        self,
        current_pos: Position,
        current_vel: Position,
        time_delta: float,
        bounds: Tuple[float, float],
    ) -> Tuple[Position, Position]:
        raise NotImplementedError


class RandomWaypointMobility(MobilityModel):
    def __init__(self, max_speed: float, pause_time: float = 1.0):
        self.max_speed = max_speed
        self.pause_time = pause_time
        self.destination = None
        self.pause_until = 0

    def update_position(
        self,
        current_pos: Position,
        current_vel: Position,
        time_delta: float,
        bounds: Tuple[float, float],
    ) -> Tuple[Position, Position]:
        current_time = 0  # Simplified time tracking

        if current_time < self.pause_until:
            return current_pos, Position(0, 0, 0)

        if self.destination is None or self._reached_destination(current_pos):
            self.destination = Position(
                random.uniform(0, bounds[0]), random.uniform(0, bounds[1]), 0
            )
            self.pause_until = current_time + self.pause_time

        # Move towards destination
        dx = self.destination.x - current_pos.x
        dy = self.destination.y - current_pos.y
        distance = math.sqrt(dx**2 + dy**2)

        if distance > 0:
            speed = (
                min(self.max_speed, distance / time_delta)
                if time_delta > 0
                else self.max_speed
            )
            vx = (dx / distance) * speed
            vy = (dy / distance) * speed

            new_x = current_pos.x + vx * time_delta
            new_y = current_pos.y + vy * time_delta

            # Keep within bounds
            new_x = max(0, min(bounds[0], new_x))
            new_y = max(0, min(bounds[1], new_y))

            return Position(new_x, new_y, 0), Position(vx, vy, 0)

        return current_pos, Position(0, 0, 0)

    def _reached_destination(self, pos: Position) -> bool:
        if self.destination is None:
            return True
        distance = math.sqrt(
            (pos.x - self.destination.x) ** 2 + (pos.y - self.destination.y) ** 2
        )
        return distance < 5.0  # 5 meter threshold


class GaussMarkovMobility(MobilityModel):
    def __init__(self, max_speed: float, alpha: float = 0.5, variance: float = 10.0):
        self.max_speed = max_speed
        self.alpha = alpha  # Memory factor (0-1)
        self.variance = variance

    def update_position(
        self,
        current_pos: Position,
        current_vel: Position,
        time_delta: float,
        bounds: Tuple[float, float],
    ) -> Tuple[Position, Position]:
        # Gauss-Markov mobility: velocity has memory
        noise_x = random.gauss(0, self.variance)
        noise_y = random.gauss(0, self.variance)

        new_vx = self.alpha * current_vel.x + (1 - self.alpha) * noise_x
        new_vy = self.alpha * current_vel.y + (1 - self.alpha) * noise_y

        # Limit speed
        speed = math.sqrt(new_vx**2 + new_vy**2)
        if speed > self.max_speed:
            new_vx = (new_vx / speed) * self.max_speed
            new_vy = (new_vy / speed) * self.max_speed

        new_x = current_pos.x + new_vx * time_delta
        new_y = current_pos.y + new_vy * time_delta

        # Reflect off boundaries
        if new_x < 0 or new_x > bounds[0]:
            new_vx = -new_vx
            new_x = max(0, min(bounds[0], new_x))
        if new_y < 0 or new_y > bounds[1]:
            new_vy = -new_vy
            new_y = max(0, min(bounds[1], new_y))

        return Position(new_x, new_y, 0), Position(new_vx, new_vy, 0)


class Packet:
    def __init__(
        self,
        pkt_id: int,
        src: int,
        dst: int,
        size: int,
        flow_id: int,
        pkt_type: str = "cbr",
        seq_num: int = 0,
    ):
        self.id = pkt_id
        self.src = src
        self.dst = dst
        self.size = size
        self.flow_id = flow_id
        self.type = pkt_type
        self.seq_num = seq_num
        self.send_time = 0.0
        self.recv_time = None
        self.dropped = False
        self.drop_reason = None
        self.hops = []
        self.energy_cost = 0.0


@dataclass
class TrafficPattern:
    src: int
    dst: int
    rate: float  # packets per second
    size_dist: str  # 'constant', 'exponential', 'pareto'
    size_params: Dict[str, float]
    start_time: float
    duration: float
    flow_id: int


class InterferenceModel:
    def __init__(
        self, interference_prob: float = 0.1, interference_strength: float = 0.3
    ):
        self.interference_prob = interference_prob
        self.interference_strength = interference_strength

    def should_drop_packet(
        self,
        transmitter_pos: Position,
        receiver_pos: Position,
        interferers: List[Position],
    ) -> bool:
        """Determine if packet should be dropped due to interference."""
        if random.random() > self.interference_prob:
            return False

        # Calculate interference based on proximity to other transmitters
        total_interference = 0
        for interferer_pos in interferers:
            distance = math.sqrt(
                (transmitter_pos.x - interferer_pos.x) ** 2
                + (transmitter_pos.y - interferer_pos.y) ** 2
            )
            if distance > 0:
                total_interference += 1.0 / (distance**2)

        # Signal strength inversely proportional to distance
        signal_distance = math.sqrt(
            (transmitter_pos.x - receiver_pos.x) ** 2
            + (transmitter_pos.y - receiver_pos.y) ** 2
        )
        signal_strength = 1.0 / (signal_distance**2) if signal_distance > 0 else 1000

        # Packet dropped if interference exceeds signal strength
        return total_interference * self.interference_strength > signal_strength


class AODVSimulator:
    def __init__(
        self,
        num_nodes: int,
        area_size: Tuple[float, float],
        mobility_model: str,
        max_speed: float,
        sim_time: float,
    ):
        self.num_nodes = num_nodes
        self.area_size = area_size
        self.sim_time = sim_time
        self.current_time = 0.0
        self.time_step = 0.1  # 100ms time steps

        # Initialize nodes
        self.nodes = []
        for i in range(num_nodes):
            initial_pos = Position(
                random.uniform(0, area_size[0]), random.uniform(0, area_size[1]), 0
            )

            node = Node(i, initial_pos, max_speed)

            # Assign mobility model
            if mobility_model == "random_waypoint":
                node.mobility_model = RandomWaypointMobility(max_speed)
            elif mobility_model == "gauss_markov":
                node.mobility_model = GaussMarkovMobility(max_speed)
            else:
                node.mobility_model = RandomWaypointMobility(max_speed)

            self.nodes.append(node)

        # Simulation components
        self.packets = []
        self.traffic_patterns = []
        self.routing_table = {}  # (src, dst) -> route_info
        self.interference_model = InterferenceModel()
        self.transmission_range = 250.0  # meters
        self.packet_id_counter = 0

        # Statistics
        self.stats = {
            "packets_sent": 0,
            "packets_recv": 0,
            "packets_dropped": 0,
            "route_discoveries": 0,
            "control_overhead": 0,
            "total_energy": 0,
        }

    def add_traffic_pattern(self, pattern: TrafficPattern):
        """Add a traffic pattern to the simulation."""
        self.traffic_patterns.append(pattern)

    def simulate(self) -> List[str]:
        """Run the simulation and return NS-2 trace lines."""
        trace_lines = []
        trace_lines.append("# Advanced Synthetic AODV Trace")
        trace_lines.append(
            f"# Simulation time: {self.sim_time}s, Nodes: {self.num_nodes}"
        )
        trace_lines.append(f"# Area: {self.area_size[0]}x{self.area_size[1]}m")

        while self.current_time < self.sim_time:
            # Update node positions
            for node in self.nodes:
                node.update_position(self.current_time, self.area_size)

            # Generate packets according to traffic patterns
            self._generate_packets()

            # Process packet transmissions and routing
            self._process_transmissions(trace_lines)

            # Update routing tables (simplified AODV)
            self._update_routing()

            # Collect statistics
            self._collect_statistics()

            self.current_time += self.time_step

        print(f"Simulation completed. Stats: {self.stats}")
        return trace_lines

    def _generate_packets(self):
        """Generate packets based on traffic patterns."""
        for pattern in self.traffic_patterns:
            if (
                pattern.start_time
                <= self.current_time
                <= pattern.start_time + pattern.duration
            ):
                # Poisson arrival process
                if random.random() < pattern.rate * self.time_step:
                    # Generate packet size
                    if pattern.size_dist == "constant":
                        size = pattern.size_params.get("size", 512)
                    elif pattern.size_dist == "exponential":
                        # exponential with mean -> scale parameter = mean
                        mean = pattern.size_params.get("mean", 512)
                        size = int(expon.rvs(scale=mean))
                    elif pattern.size_dist == "pareto":
                        size = int(
                            pareto.rvs(
                                pattern.size_params.get("shape", 1.5),
                                scale=pattern.size_params.get("scale", 100),
                            )
                        )
                    else:
                        size = 512

                    packet = Packet(
                        pkt_id=self.packet_id_counter,
                        src=pattern.src,
                        dst=pattern.dst,
                        size=size,
                        flow_id=pattern.flow_id,
                        seq_num=random.randint(1, 10000),
                    )
                    packet.send_time = self.current_time

                    self.packets.append(packet)
                    self.packet_id_counter += 1

    def _process_transmissions(self, trace_lines: List[str]):
        """Process packet transmissions with interference and routing."""
        active_packets = [
            p for p in self.packets if p.recv_time is None and not p.dropped
        ]

        for packet in active_packets:
            src_node = self.nodes[packet.src]
            dst_node = self.nodes[packet.dst]

            # Find route (simplified)
            route = self._find_route(packet.src, packet.dst)
            if not route:
                # Route discovery
                self.stats["route_discoveries"] += 1
                self.stats["control_overhead"] += 10  # RREQ/RREP overhead
                packet.dropped = True
                packet.drop_reason = "NO_ROUTE"
                continue

            # Transmit along route
            success = True
            energy_cost = 0

            for i in range(len(route) - 1):
                from_node = self.nodes[route[i]]
                to_node = self.nodes[route[i + 1]]

                # Check transmission range
                distance = math.sqrt(
                    (from_node.position.x - to_node.position.x) ** 2
                    + (from_node.position.y - to_node.position.y) ** 2
                )

                if distance > self.transmission_range:
                    success = False
                    break

                # Check interference
                interferers = [
                    n.position
                    for n in self.nodes
                    if n.id != from_node.id and n.id != to_node.id
                ]
                if self.interference_model.should_drop_packet(
                    from_node.position, to_node.position, interferers
                ):
                    success = False
                    break

                # Energy cost
                energy_cost += (
                    packet.size * 0.001 * (distance / self.transmission_range)
                )

            if success:
                packet.recv_time = self.current_time + random.uniform(
                    0.001, 0.01
                )  # Transmission delay
                packet.energy_cost = energy_cost

                # Generate NS-2 style trace line
                trace_line = self._format_trace_line(packet, route)
                trace_lines.append(trace_line)

                self.stats["packets_recv"] += 1
                self.stats["total_energy"] += energy_cost
            else:
                packet.dropped = True
                packet.drop_reason = "LINK_FAILURE"
                self.stats["packets_dropped"] += 1

    def _find_route(self, src: int, dst: int) -> List[int]:
        """Find route using simplified AODV-like algorithm."""
        # Simple shortest path for demonstration
        # In real AODV, this would involve route discovery
        visited = set()
        queue = [(src, [src])]

        while queue:
            current, path = queue.pop(0)
            if current in visited:
                continue
            visited.add(current)

            if current == dst:
                return path

            # Add neighbors within transmission range
            for node in self.nodes:
                if node.id not in visited:
                    distance = math.sqrt(
                        (self.nodes[current].position.x - node.position.x) ** 2
                        + (self.nodes[current].position.y - node.position.y) ** 2
                    )
                    if distance <= self.transmission_range:
                        queue.append((node.id, path + [node.id]))

        return []

    def _update_routing(self):
        """Update routing tables periodically."""
        # Simplified routing table maintenance
        pass

    def _collect_statistics(self):
        """Collect periodic statistics."""
        self.stats["packets_sent"] = len(
            [p for p in self.packets if p.send_time <= self.current_time]
        )

    def _format_trace_line(self, packet: Packet, route: List[int]) -> str:
        """Format packet event as NS-2 trace line."""
        event_type = "r" if packet.recv_time else "d"

        # NS-2 trace format: event time - - pkt_type - size - - fid - src - dst - seq - pid
        trace_line = "s" if event_type == "r" else "d"
        trace_line += f" {packet.send_time:.6f}"
        trace_line += f" {packet.src} {packet.src if len(route) < 2 else route[1]}"
        trace_line += f" cbr {packet.size} ------- {packet.flow_id}"
        trace_line += f" {packet.src} {packet.dst} {packet.seq_num} {packet.id}"

        return trace_line


def create_realistic_traffic_patterns(
    num_nodes: int, sim_time: float
) -> List[TrafficPattern]:
    """Create realistic traffic patterns for evaluation."""
    patterns = []

    # CBR (Constant Bit Rate) flows
    for i in range(min(3, num_nodes // 2)):
        src = random.randint(0, num_nodes - 1)
        dst = random.randint(0, num_nodes - 1)
        while dst == src:
            dst = random.randint(0, num_nodes - 1)

        pattern = TrafficPattern(
            src=src,
            dst=dst,
            rate=4.0,  # 4 packets/second
            size_dist="constant",
            size_params={"size": 512},
            start_time=random.uniform(0, sim_time * 0.5),
            duration=sim_time * 0.8,
            flow_id=i,
        )
        patterns.append(pattern)

    # TCP-like flows with variable packet sizes
    for i in range(min(2, num_nodes // 3)):
        src = random.randint(0, num_nodes - 1)
        dst = random.randint(0, num_nodes - 1)
        while dst == src:
            dst = random.randint(0, num_nodes - 1)

        pattern = TrafficPattern(
            src=src,
            dst=dst,
            rate=10.0,  # Higher rate
            size_dist="pareto",
            size_params={"shape": 1.5, "scale": 100},
            start_time=random.uniform(0, sim_time * 0.3),
            duration=sim_time * 0.9,
            flow_id=i + 10,
        )
        patterns.append(pattern)

    return patterns


def generate_synthetic_trace(
    speed: float,
    seed: int,
    sim_time: float = 200.0,
    mobility_model: str = "random_waypoint",
    output_file: Optional[str] = None,
) -> str:
    """Generate a single synthetic trace file."""

    random.seed(seed)
    np.random.seed(seed)

    # Simulation parameters
    num_nodes = 15
    area_size = (1000.0, 1000.0)  # 1000x1000 meter area
    max_speed = speed

    # Create simulator
    simulator = AODVSimulator(num_nodes, area_size, mobility_model, max_speed, sim_time)

    # Add realistic traffic patterns
    traffic_patterns = create_realistic_traffic_patterns(num_nodes, sim_time)
    for pattern in traffic_patterns:
        simulator.add_traffic_pattern(pattern)

    # Run simulation
    trace_lines = simulator.simulate()

    # Write trace file
    if output_file is None:
        output_file = f"phase3_aodv_{int(speed)}_{seed}.tr"

    output_path = Path(output_file)
    with output_path.open("w") as f:
        for line in trace_lines:
            f.write(line + "\n")

    print(f"Generated synthetic trace: {output_file}")
    print(f"Statistics: {simulator.stats}")

    return str(output_path)


def main():
    parser = argparse.ArgumentParser(
        description="Advanced Synthetic AODV Trace Generator"
    )
    parser.add_argument(
        "--speeds",
        nargs="+",
        type=float,
        default=[0, 5, 10, 20],
        help="Mobility speeds to simulate",
    )
    parser.add_argument(
        "--seeds",
        nargs="+",
        type=int,
        default=[1, 2, 3],
        help="Random seeds for reproducibility",
    )
    parser.add_argument(
        "--sim-time", type=float, default=200.0, help="Simulation time in seconds"
    )
    parser.add_argument(
        "--mobility-model",
        choices=["random_waypoint", "gauss_markov"],
        default="random_waypoint",
        help="Mobility model",
    )
    parser.add_argument(
        "--output-dir", default="synthetic_traces", help="Output directory"
    )
    parser.add_argument("--config", help="JSON configuration file")

    args = parser.parse_args()

    # Load configuration if provided
    config = {}
    if args.config:
        with open(args.config) as f:
            config = json.load(f)

    # Override with command line args
    config.update(vars(args))

    # Create output directory
    output_dir = Path(config["output_dir"])
    output_dir.mkdir(exist_ok=True)

    # Generate traces for all speed/seed combinations
    generated_files = []

    for speed in config["speeds"]:
        for seed in config["seeds"]:
            output_file = output_dir / f"phase3_aodv_{int(speed)}_{seed}.tr"
            try:
                file_path = generate_synthetic_trace(
                    speed=speed,
                    seed=seed,
                    sim_time=config["sim_time"],
                    mobility_model=config["mobility_model"],
                    output_file=str(output_file),
                )
                generated_files.append(file_path)
            except Exception as e:
                print(f"Error generating trace for speed={speed}, seed={seed}: {e}")

    print("\nGenerated files:")
    for file in generated_files:
        print(f"  {file}")

    # Create metadata file
    metadata = {
        "generated_files": generated_files,
        "parameters": {
            "speeds": config["speeds"],
            "seeds": config["seeds"],
            "sim_time": config["sim_time"],
            "mobility_model": config["mobility_model"],
            "num_nodes": 15,
            "area_size": [1000, 1000],
        },
        "timestamp": pd.Timestamp.now().isoformat(),
    }

    metadata_file = output_dir / "generation_metadata.json"
    with metadata_file.open("w") as f:
        json.dump(metadata, f, indent=2)

    print(f"Metadata saved to: {metadata_file}")


if __name__ == "__main__":
    main()

