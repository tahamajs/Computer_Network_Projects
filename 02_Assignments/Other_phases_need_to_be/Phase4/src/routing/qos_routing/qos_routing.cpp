#include <iostream>
#include <vector>
#include <map>
#include <unordered_map>
#include <algorithm>
#include <string>
#include <limits>
using namespace std;

const int INF = 1e9;

// QoS requirements for different traffic classes
struct QoSRequirements {
    int bandwidth;     // Required bandwidth in Mbps
    int delay;         // Maximum delay in ms
    int jitter;        // Maximum jitter in ms
    int loss_rate;     // Maximum packet loss rate (per million)
    int priority;      // Traffic priority (1-5, 5 being highest)

    QoSRequirements(int bw=0, int d=INF, int j=INF, int l=10000, int p=1)
        : bandwidth(bw), delay(d), jitter(j), loss_rate(l), priority(p) {}
};

// Link state with QoS metrics
struct QoSLink {
    int capacity;      // Link capacity in Mbps
    int current_load;  // Current load in Mbps
    int propagation_delay;  // Propagation delay in ms
    int packet_loss_rate;   // Packet loss rate (per million)
    bool is_up;

    int available_bandwidth() const { return capacity - current_load; }
    int current_delay() const { return propagation_delay; }
    double current_loss_rate() const { return packet_loss_rate / 1000000.0; }
};

class QoSRouter {
private:
    int id;
    map<int, QoSLink> links;  // neighbor -> link state
    map<int, vector<pair<int, vector<int>>>> qos_routes;  // dest -> [(cost, path)]

public:
    QoSRouter(int router_id) : id(router_id) {}

    void add_link(int neighbor, const QoSLink& link) {
        links[neighbor] = link;
    }

    void update_link_load(int neighbor, int additional_load) {
        if (links.count(neighbor)) {
            links[neighbor].current_load += additional_load;
        }
    }

    // Constraint-based routing: find path satisfying QoS requirements
    vector<int> find_qos_path(int destination, const QoSRequirements& reqs) {
        // Use constrained shortest path algorithm
        map<int, int> min_cost;
        map<int, int> prev;
        map<int, vector<int>> path_to;

        for (auto& link : links) {
            min_cost[link.first] = INF;
            prev[link.first] = -1;
        }
        min_cost[id] = 0;
        path_to[id] = {id};

        // Dijkstra with constraints
        using T = tuple<int, int, vector<int>>;  // (cost, node, path)
        priority_queue<T, vector<T>, greater<T>> pq;
        pq.push({0, id, {id}});

        while (!pq.empty()) {
            auto [cost, u, path] = pq.top(); pq.pop();
            if (cost > min_cost[u]) continue;

            for (auto& [v, link] : links) {
                if (!link.is_up) continue;

                // Check QoS constraints
                if (link.available_bandwidth() < reqs.bandwidth) continue;
                if (link.current_delay() > reqs.delay) continue;
                if (link.current_loss_rate() * 1000000 > reqs.loss_rate) continue;

                // Calculate path QoS metrics
                vector<int> new_path = path;
                new_path.push_back(v);

                // Estimate end-to-end metrics (simplified)
                int path_delay = 0;
                int min_bandwidth = INF;
                double path_loss = 1.0;

                for (size_t i = 0; i < new_path.size() - 1; ++i) {
                    int curr = new_path[i];
                    int next = new_path[i + 1];
                    // In real implementation, get link from curr to next
                    // For simplicity, using direct links from current node
                    if (links.count(next)) {
                        path_delay += links[next].propagation_delay;
                        min_bandwidth = min(min_bandwidth, links[next].available_bandwidth());
                        path_loss *= (1.0 - links[next].current_loss_rate());
                    }
                }

                if (path_delay > reqs.delay) continue;
                if (min_bandwidth < reqs.bandwidth) continue;
                if ((1.0 - path_loss) * 1000000 > reqs.loss_rate) continue;

                int new_cost = cost + 1;  // Simple hop count, could be more sophisticated
                if (new_cost < min_cost[v]) {
                    min_cost[v] = new_cost;
                    prev[v] = u;
                    path_to[v] = new_path;
                    pq.push({new_cost, v, new_path});
                }
            }
        }

        return path_to.count(destination) ? path_to[destination] : vector<int>{};
    }

    // Admission control: check if flow can be admitted
    bool admit_flow(const vector<int>& path, const QoSRequirements& reqs) {
        if (path.empty()) return false;

        // Check if path still satisfies constraints (may have changed)
        for (size_t i = 0; i < path.size() - 1; ++i) {
            int curr = path[i];
            int next = path[i + 1];
            // In distributed system, this would query the actual link state
            if (links.count(next)) {
                if (links[next].available_bandwidth() < reqs.bandwidth) {
                    return false;
                }
            }
        }

        // Reserve bandwidth along the path
        for (size_t i = 0; i < path.size() - 1; ++i) {
            int curr = path[i];
            int next = path[i + 1];
            if (links.count(next)) {
                update_link_load(next, reqs.bandwidth);
            }
        }

        return true;
    }

    void print_link_states() const {
        cout << "Router " << id << " link states:" << endl;
        for (const auto& [neighbor, link] : links) {
            cout << "  To " << neighbor << ": "
                 << "Capacity=" << link.capacity << "Mbps, "
                 << "Load=" << link.current_load << "Mbps, "
                 << "Delay=" << link.propagation_delay << "ms, "
                 << "Loss=" << link.packet_loss_rate << "ppm, "
                 << "Status=" << (link.is_up ? "UP" : "DOWN") << endl;
        }
    }
};

// Traffic classes
enum TrafficClass { BEST_EFFORT, SILVER, GOLD, PLATINUM };

QoSRequirements get_requirements(TrafficClass cls) {
    switch (cls) {
        case BEST_EFFORT: return QoSRequirements(0, 1000, 100, 10000, 1);
        case SILVER:      return QoSRequirements(10, 100, 20, 1000, 3);
        case GOLD:        return QoSRequirements(50, 50, 10, 100, 4);
        case PLATINUM:    return QoSRequirements(100, 20, 5, 10, 5);
        default:          return QoSRequirements();
    }
}

void demonstrate_qos_routing() {
    // Create a small network with QoS-capable links
    vector<QoSRouter> routers;
    for (int i = 0; i < 5; ++i) {
        routers.emplace_back(i);
    }

    // Configure links with different QoS capabilities
    // Router 0 connections
    routers[0].add_link(1, {100, 20, 5, 100, true});   // High capacity, low delay
    routers[0].add_link(2, {50, 10, 10, 500, true});   // Medium capacity, higher delay

    // Router 1 connections
    routers[1].add_link(0, {100, 20, 5, 100, true});
    routers[1].add_link(3, {75, 30, 8, 200, true});

    // Router 2 connections
    routers[2].add_link(0, {50, 10, 10, 500, true});
    routers[2].add_link(3, {75, 25, 12, 300, true});
    routers[2].add_link(4, {25, 15, 20, 1000, true});  // Lower capacity link

    // Router 3 connections
    routers[3].add_link(1, {75, 30, 8, 200, true});
    routers[3].add_link(2, {75, 25, 12, 300, true});
    routers[3].add_link(4, {100, 0, 3, 50, true});     // Premium link

    // Router 4 connections
    routers[4].add_link(2, {25, 15, 20, 1000, true});
    routers[4].add_link(3, {100, 0, 3, 50, true});

    cout << "QoS-Aware Routing Demonstration" << endl;
    cout << "=================================" << endl;

    // Show initial link states
    routers[0].print_link_states();
    cout << endl;

    // Test different traffic classes
    vector<pair<TrafficClass, string>> tests = {
        {BEST_EFFORT, "Best Effort"},
        {SILVER, "Silver"},
        {GOLD, "Gold"},
        {PLATINUM, "Platinum"}
    };

    for (auto& [cls, name] : tests) {
        auto reqs = get_requirements(cls);
        cout << "Finding path for " << name << " traffic (BW=" << reqs.bandwidth
             << "Mbps, Delay<=" << reqs.delay << "ms):" << endl;

        auto path = routers[0].find_qos_path(4, reqs);
        if (path.empty()) {
            cout << "  No suitable path found!" << endl;
        } else {
            cout << "  Path: ";
            for (size_t i = 0; i < path.size(); ++i) {
                cout << path[i];
                if (i < path.size() - 1) cout << " -> ";
            }
            cout << endl;

            // Try to admit the flow
            if (routers[0].admit_flow(path, reqs)) {
                cout << "  Flow admitted successfully" << endl;
            } else {
                cout << "  Flow admission failed" << endl;
            }
        }
        cout << endl;
    }

    // Show updated link states after admissions
    cout << "Link states after flow admissions:" << endl;
    routers[0].print_link_states();
}

int main() {
    demonstrate_qos_routing();
    return 0;
}