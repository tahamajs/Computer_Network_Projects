#include <iostream>
#include <vector>
#include <map>
#include <unordered_map>
#include <unordered_set>
#include <algorithm>
#include <string>
#include <limits>
using namespace std;

const int INF = 1e9;

struct PathVectorUpdate {
    int origin_as;
    vector<int> as_path;  // Complete path of AS numbers
    vector<int> communities;  // BGP communities for policy
    int local_pref;  // Local preference
    int med;  // Multi-Exit Discriminator
    int next_hop;
};

struct PathVectorRouter {
    int as_id;
    map<int, PathVectorUpdate> routing_table;  // destination AS -> best route
    map<int, int> neighbors;  // neighbor AS -> link cost
    map<int, vector<PathVectorUpdate>> candidate_routes;  // dest -> list of candidates

    PathVectorRouter(int id) : as_id(id) {}

    void add_neighbor(int neighbor_as, int cost) {
        neighbors[neighbor_as] = cost;
    }

    // BGP Best Path Selection Algorithm
    bool is_better_route(const PathVectorUpdate& new_route, const PathVectorUpdate& current) {
        // 1. Highest Local Preference
        if (new_route.local_pref != current.local_pref) {
            return new_route.local_pref > current.local_pref;
        }
        // 2. Shortest AS Path
        if (new_route.as_path.size() != current.as_path.size()) {
            return new_route.as_path.size() < current.as_path.size();
        }
        // 3. Lowest Origin Type (IGP < EGP < Incomplete)
        // Simplified: assume all IGP for now
        // 4. Lowest MED
        if (new_route.med != current.med) {
            return new_route.med < current.med;
        }
        // 5. Prefer eBGP over iBGP (simplified)
        // 6. Lowest IGP cost to next hop
        // 7. Other tie-breakers...
        return false;  // Keep current if tie
    }

    void receive_update(int from_as, const PathVectorUpdate& update) {
        // Check for AS path loop
        if (find(update.as_path.begin(), update.as_path.end(), as_id) != update.as_path.end()) {
            return;  // Loop detected, ignore
        }

        int dest = update.origin_as;
        candidate_routes[dest].push_back(update);

        // Find best route among candidates
        PathVectorUpdate best_route = update;
        for (const auto& candidate : candidate_routes[dest]) {
            if (is_better_route(candidate, best_route)) {
                best_route = candidate;
            }
        }

        // Update routing table if better
        auto it = routing_table.find(dest);
        if (it == routing_table.end() || is_better_route(best_route, it->second)) {
            routing_table[dest] = best_route;
            // Propagate to neighbors (except sender)
            propagate_update(from_as, best_route);
        }
    }

    void propagate_update(int exclude_as, const PathVectorUpdate& route) {
        for (auto& neighbor : neighbors) {
            if (neighbor.first != exclude_as) {
                // Create new update with updated path
                PathVectorUpdate new_update = route;
                new_update.as_path.push_back(as_id);
                new_update.next_hop = as_id;
                // In real BGP, this would be sent to the neighbor
                cout << "AS " << as_id << " sends update to AS " << neighbor.first
                     << " for dest " << route.origin_as << endl;
            }
        }
    }

    void originate_route(int destination, int local_pref = 100, int med = 0) {
        PathVectorUpdate route;
        route.origin_as = destination;
        route.as_path = {as_id};
        route.local_pref = local_pref;
        route.med = med;
        route.next_hop = as_id;

        routing_table[destination] = route;
        propagate_update(-1, route);  // Send to all neighbors
    }

    void print_routing_table() const {
        cout << "AS " << as_id << " Routing Table:" << endl;
        for (const auto& entry : routing_table) {
            cout << "  Dest AS " << entry.first << ": Path=[";
            for (size_t i = 0; i < entry.second.as_path.size(); ++i) {
                cout << entry.second.as_path[i];
                if (i < entry.second.as_path.size() - 1) cout << ",";
            }
            cout << "] NextHop=" << entry.second.next_hop
                 << " LocalPref=" << entry.second.local_pref << endl;
        }
    }
};

// Multi-AS topology simulation
void simulate_path_vector() {
    // Create 5 ASes in a complex topology
    vector<PathVectorRouter> routers;
    for (int i = 0; i < 5; ++i) {
        routers.emplace_back(i);
    }

    // Add interconnections (simplified peering relationships)
    routers[0].add_neighbor(1, 1);
    routers[0].add_neighbor(2, 2);
    routers[1].add_neighbor(3, 1);
    routers[2].add_neighbor(3, 1);
    routers[2].add_neighbor(4, 1);
    routers[3].add_neighbor(4, 1);

    // Each AS originates a route to itself
    for (int i = 0; i < 5; ++i) {
        routers[i].originate_route(i);
    }

    // Simulate some updates (in practice, this would be event-driven)
    cout << "Initial routing tables:" << endl;
    for (auto& router : routers) {
        router.print_routing_table();
        cout << endl;
    }

    // Demonstrate loop prevention: AS 0 tries to send route through AS 1
    // which would create a loop if not detected
    PathVectorUpdate loop_route;
    loop_route.origin_as = 0;
    loop_route.as_path = {1, 2, 0};  // Loop: 1->2->0->1
    loop_route.local_pref = 50;
    loop_route.med = 0;
    loop_route.next_hop = 2;

    cout << "Testing loop prevention: AS 0 receives route with path [1,2,0]" << endl;
    routers[0].receive_update(1, loop_route);
    routers[0].print_routing_table();
}

int main() {
    cout << "Path Vector (BGP-like) Routing Simulation" << endl;
    cout << "==========================================" << endl;
    simulate_path_vector();
    return 0;
}