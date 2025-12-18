#include <iostream>
#include <vector>
#include <queue>
#include <map>
#include <unordered_map>
#include <functional>
#include <random>
#include <algorithm>
#include <string>
#include <limits>
using namespace std;

typedef long long ll;

// Event types for the discrete event simulator
enum EventType {
    PACKET_ARRIVAL,
    LINK_FAILURE,
    LINK_RECOVERY,
    ROUTING_UPDATE,
    NODE_FAILURE,
    NODE_RECOVERY
};

struct Event {
    ll timestamp;
    EventType type;
    int source;
    int destination;
    int packet_id;
    string data;

    Event(ll ts, EventType t, int src, int dst = -1, int pid = -1, string d = "")
        : timestamp(ts), type(t), source(src), destination(dst), packet_id(pid), data(d) {}

    bool operator>(const Event& other) const {
        return timestamp > other.timestamp;
    }
};

class NetworkSimulator {
private:
    priority_queue<Event, vector<Event>, greater<Event>> event_queue;
    ll current_time;
    map<int, vector<pair<int, int>>> topology;  // node -> [(neighbor, cost)]
    map<pair<int, int>, bool> link_status;  // (node1, node2) -> is_up
    map<int, bool> node_status;  // node -> is_up
    vector<function<void(const Event&)>> event_handlers;

public:
    NetworkSimulator() : current_time(0) {}

    void add_node(int node_id) {
        topology[node_id] = {};
        node_status[node_id] = true;
    }

    void add_link(int node1, int node2, int cost) {
        topology[node1].push_back({node2, cost});
        topology[node2].push_back({node1, cost});
        link_status[{min(node1, node2), max(node1, node2)}] = true;
    }

    void schedule_event(ll delay, EventType type, int source, int dest = -1, int packet_id = -1, string data = "") {
        event_queue.push(Event(current_time + delay, type, source, dest, packet_id, data));
    }

    void register_event_handler(function<void(const Event&)> handler) {
        event_handlers.push_back(handler);
    }

    // Traffic generation: Poisson process
    void generate_traffic(int source, int dest, double rate, ll duration) {
        // Inter-arrival times follow exponential distribution
        default_random_engine generator;
        exponential_distribution<double> inter_arrival(1.0 / rate);

        ll time = current_time;
        int packet_count = 0;

        while (time < current_time + duration && packet_count < 1000) {  // Limit packets
            time += (ll)(inter_arrival(generator) * 1000);  // Convert to milliseconds
            schedule_event(time - current_time, PACKET_ARRIVAL, source, dest, packet_count++,
                          "DATA:" + to_string(rand() % 1000) + "bytes");
        }
    }

    // Link failure simulation
    void fail_link(int node1, int node2, ll duration) {
        auto link_key = make_pair(min(node1, node2), max(node1, node2));
        if (link_status[link_key]) {
            link_status[link_key] = false;
            schedule_event(0, LINK_FAILURE, node1, node2);
            schedule_event(duration, LINK_RECOVERY, node1, node2);
        }
    }

    // Node failure simulation
    void fail_node(int node, ll duration) {
        if (node_status[node]) {
            node_status[node] = false;
            schedule_event(0, NODE_FAILURE, node);
            schedule_event(duration, NODE_RECOVERY, node);
        }
    }

    // Packet forwarding simulation
    vector<int> find_path(int source, int dest) {
        // Simple Dijkstra for path finding (could be replaced with routing protocol)
        map<int, int> dist, prev;
        priority_queue<pair<int, int>, vector<pair<int, int>>, greater<pair<int, int>>> pq;

        for (auto& node : topology) {
            dist[node.first] = INT_MAX;
            prev[node.first] = -1;
        }
        dist[source] = 0;
        pq.push({0, source});

        while (!pq.empty()) {
            auto [cost, u] = pq.top(); pq.pop();
            if (cost > dist[u]) continue;

            for (auto& [v, edge_cost] : topology[u]) {
                if (!link_status[{min(u, v), max(u, v)}] || !node_status[v]) continue;
                if (dist[u] + edge_cost < dist[v]) {
                    dist[v] = dist[u] + edge_cost;
                    prev[v] = u;
                    pq.push({dist[v], v});
                }
            }
        }

        // Reconstruct path
        vector<int> path;
        for (int at = dest; at != -1; at = prev[at]) {
            path.push_back(at);
        }
        reverse(path.begin(), path.end());
        return path[0] == source ? path : vector<int>{};
    }

    void run(ll max_time) {
        cout << "Starting network simulation..." << endl;

        while (!event_queue.empty() && current_time < max_time) {
            Event event = event_queue.top();
            event_queue.pop();
            current_time = event.timestamp;

            // Call all event handlers
            for (auto& handler : event_handlers) {
                handler(event);
            }

            // Process event
            switch (event.type) {
                case PACKET_ARRIVAL: {
                    cout << "[" << current_time << "ms] Packet " << event.packet_id
                         << " arrived at " << event.source << " destined for " << event.destination << endl;

                    // Find and simulate forwarding path
                    auto path = find_path(event.source, event.destination);
                    if (path.empty()) {
                        cout << "  No path found - packet dropped!" << endl;
                    } else {
                        cout << "  Path: ";
                        for (size_t i = 0; i < path.size(); ++i) {
                            cout << path[i];
                            if (i < path.size() - 1) cout << " -> ";
                        }
                        cout << endl;

                        // Schedule forwarding delays (simulate propagation + processing)
                        ll delay = 10;  // Base processing delay
                        for (size_t i = 0; i < path.size() - 1; ++i) {
                            delay += 5;  // Propagation delay between hops
                        }
                        schedule_event(delay, PACKET_ARRIVAL, event.destination, -1, event.packet_id,
                                     "FORWARDED:" + event.data);
                    }
                    break;
                }

                case LINK_FAILURE:
                    cout << "[" << current_time << "ms] Link failed: " << event.source
                         << " <-> " << event.destination << endl;
                    break;

                case LINK_RECOVERY:
                    link_status[{min(event.source, event.destination), max(event.source, event.destination)}] = true;
                    cout << "[" << current_time << "ms] Link recovered: " << event.source
                         << " <-> " << event.destination << endl;
                    break;

                case NODE_FAILURE:
                    cout << "[" << current_time << "ms] Node failed: " << event.source << endl;
                    break;

                case NODE_RECOVERY:
                    node_status[event.source] = true;
                    cout << "[" << current_time << "ms] Node recovered: " << event.source << endl;
                    break;

                default:
                    break;
            }
        }

        cout << "Simulation completed at " << current_time << "ms" << endl;
    }
};

// Example usage with fault injection
void demonstrate_simulation() {
    NetworkSimulator sim;

    // Create a 6-node topology (ring with a cross link)
    for (int i = 0; i < 6; ++i) {
        sim.add_node(i);
    }

    // Ring topology
    for (int i = 0; i < 6; ++i) {
        sim.add_link(i, (i + 1) % 6, 10);
    }

    // Cross link
    sim.add_link(1, 4, 15);

    // Event logging handler
    sim.register_event_handler([](const Event& e) {
        static map<EventType, string> type_names = {
            {PACKET_ARRIVAL, "PACKET"},
            {LINK_FAILURE, "LINK_FAIL"},
            {LINK_RECOVERY, "LINK_RECOVER"},
            {NODE_FAILURE, "NODE_FAIL"},
            {NODE_RECOVERY, "NODE_RECOVER"}
        };
        // Optional: additional logging here
    });

    // Generate traffic from node 0 to node 3
    sim.generate_traffic(0, 3, 0.1, 10000);  // 0.1 packets/ms for 10 seconds

    // Schedule some failures
    sim.schedule_event(2000, LINK_FAILURE, 1, 2);  // Fail link 1-2 at 2s
    sim.schedule_event(6000, LINK_RECOVERY, 1, 2); // Recover at 6s

    sim.schedule_event(4000, NODE_FAILURE, 4);     // Fail node 4 at 4s
    sim.schedule_event(8000, NODE_RECOVERY, 4);    // Recover at 8s

    // Run simulation
    sim.run(10000);  // 10 seconds
}

int main() {
    cout << "Network Simulator Framework Demo" << endl;
    cout << "=================================" << endl;
    demonstrate_simulation();
    return 0;
}