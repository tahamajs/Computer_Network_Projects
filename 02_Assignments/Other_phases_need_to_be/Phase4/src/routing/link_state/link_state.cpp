// link_state.cpp - Link State Routing Implementation
// Build: g++ -std=c++17 link_state.cpp -o link_state
// Usage: ./link_state ring_topo.txt

#include <iostream>
#include <fstream>
#include <vector>
#include <map>
#include <queue>
#include <set>
#include <string>
#include <limits>
#include <utility>
using namespace std;

const int INF = 1e9;

struct LinkStatePacket {
    int router_id;
    int sequence_number;
    map<int, int> neighbors;  // neighbor_id -> cost
};

class LinkStateRouter {
private:
    int my_id;
    vector<vector<pair<int, int>>> adj;  // physical topology
    set<pair<int, int>> flooded;      // (dest, seq) pairs already flooded

public:
    map<int, LinkStatePacket> lsdb;  // router_id -> latest LSP
    map<int, int> routing_table;     // dest -> next_hop

public:
    LinkStateRouter(int id, const vector<vector<pair<int, int>>>& topology)
        : my_id(id), adj(topology) {
        // Safety check
        if (my_id >= (int)adj.size()) {
            cerr << "Error: Router ID " << my_id << " is out of range for topology size " << adj.size() << endl;
            return;
        }

        // Initialize LSDB with self
        LinkStatePacket self_lsp;
        self_lsp.router_id = my_id;
        self_lsp.sequence_number = 1;
        for (auto& neighbor : adj[my_id]) {
            self_lsp.neighbors[neighbor.first] = neighbor.second;
        }
        lsdb[my_id] = self_lsp;
    }

    void receive_lsp(const LinkStatePacket& lsp, int from_router) {
        // Check if this LSP is newer
        if (lsdb.count(lsp.router_id) == 0 ||
            lsp.sequence_number > lsdb[lsp.router_id].sequence_number) {

            lsdb[lsp.router_id] = lsp;
            cout << "Router " << my_id << " updated LSDB for " << lsp.router_id << endl;

            // Flood to other neighbors
            flood_lsp(lsp, from_router);
        }
    }

    void flood_lsp(const LinkStatePacket& lsp, int exclude_router) {
        pair<int, int> flood_key = {lsp.router_id, lsp.sequence_number};
        if (flooded.count(flood_key)) return;
        flooded.insert(flood_key);

        for (auto& neighbor : adj[my_id]) {
            int next_hop = neighbor.first;
            if (next_hop != exclude_router) {
                // In simulation, we'd send to neighbor router
                cout << "Router " << my_id << " floods LSP from " << lsp.router_id
                     << " to " << next_hop << endl;
            }
        }
    }

    void run_dijkstra() {
        vector<int> dist(lsdb.size(), INF);
        vector<int> prev(lsdb.size(), -1);
        dist[my_id] = 0;

        using pii = pair<int, int>;  // {distance, node}
        priority_queue<pii, vector<pii>, greater<pii>> pq;
        pq.push({0, my_id});

        while (!pq.empty()) {
            int u = pq.top().second;
            int d = pq.top().first;
            pq.pop();

            if (d > dist[u]) continue;

            // Iterate over neighbors from LSDB
            if (lsdb.count(u)) {
                for (auto& neighbor : lsdb[u].neighbors) {
                    int v = neighbor.first;
                    int weight = neighbor.second;

                    if (dist[u] + weight < dist[v]) {
                        dist[v] = dist[u] + weight;
                        prev[v] = u;
                        pq.push({dist[v], v});
                    }
                }
            }
        }

        // Build routing table
        routing_table.clear();
        for (int dest = 0; dest < (int)dist.size(); ++dest) {
            if (dist[dest] < INF) {
                int next_hop = dest;
                int current = dest;
                while (prev[current] != my_id && prev[current] != -1) {
                    next_hop = prev[current];
                    current = prev[current];
                }
                routing_table[dest] = next_hop;
            }
        }
    }

    void print_routing_table() {
        cout << "Router " << my_id << " Routing Table:" << endl;
        cout << "Dest\tNext Hop\tCost" << endl;
        for (auto& entry : routing_table) {
            int dest = entry.first;
            int next_hop = entry.second;
            // Calculate cost from LSDB
            int cost = INF;
            if (lsdb.count(my_id) && lsdb[my_id].neighbors.count(dest)) {
                cost = lsdb[my_id].neighbors[dest];
            }
            cout << dest << "\t" << next_hop << "\t\t" << cost << endl;
        }
    }
};

int main(int argc, char** argv) {
    if (argc < 2) {
        cerr << "Usage: " << argv[0] << " topo.txt" << endl;
        return 1;
    }

    string fname = argv[1];
    cout << "Reading topology from: " << fname << endl;
    ifstream in(fname);
    if (!in) {
        cerr << "Failed to open " << fname << endl;
        return 1;
    }

    int N, M;
    in >> N >> M;
    cout << "Topology: " << N << " nodes, " << M << " edges" << endl;
    vector<vector<pair<int, int>>> adj(N);

    for (int i = 0; i < M; i++) {
        int u, v, w;
        in >> u >> v >> w;
        adj[u].push_back({v, w});
        adj[v].push_back({u, w});
    }

    // Create routers and have them originate their LSPs
    vector<LinkStateRouter*> routers;
    for (int i = 0; i < N; i++) {
        routers.push_back(new LinkStateRouter(i, adj));
        // Each router originates its own LSP
        LinkStatePacket self_lsp;
        self_lsp.router_id = i;
        self_lsp.sequence_number = 1;
        for (auto& neighbor : adj[i]) {
            self_lsp.neighbors[neighbor.first] = neighbor.second;
        }
        routers[i]->lsdb[i] = self_lsp;
    }

    // Simulate LSP flooding (simplified synchronous rounds)
    cout << "=== Initial LSP Flooding ===" << endl;
    for (int round = 0; round < 5; round++) {
        cout << "\n--- Round " << round << " ---" << endl;
        for (int i = 0; i < N; i++) {
            if (routers[i]->lsdb.count(i)) {
                LinkStatePacket& lsp = routers[i]->lsdb[i];
                for (int j = 0; j < N; j++) {
                    if (i != j) {
                        routers[j]->receive_lsp(lsp, i);
                    }
                }
            }
        }
    }

    // Run Dijkstra on each router
    cout << "\n=== Computing Shortest Paths ===" << endl;
    for (int i = 0; i < N; i++) {
        routers[i]->run_dijkstra();
        routers[i]->print_routing_table();
        cout << endl;
    }

    // Cleanup
    for (auto r : routers) delete r;

    return 0;
}