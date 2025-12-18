#include <iostream>
#include <vector>
#include <unordered_map>
#include <map>
#include <queue>
#include <algorithm>
#include <limits>
#include <utility>
#include <functional>
#include <string>
#include <cmath>
using namespace std;

const int INF = 1e9;

struct LSP {
    int router_id;
    int seq;
    unordered_map<int,int> neighbors; // neighbor -> cost
};

struct LSRouter {
    int id;
    int seq_counter = 1;
    unordered_map<int, unordered_map<int,int>> LSDB; // router -> (neighbor->cost)
    unordered_map<int,int> dist;
    unordered_map<int,int> next_hop;
    int n;

    LSRouter(int id_, int n_) {
        id = id_;
        n = n_;
    }

    LSP originate(const unordered_map<int,int>& my_neighbors) {
        LSP p;
        p.router_id = id;
        p.seq = seq_counter++;
        p.neighbors = my_neighbors;
        // store own LSP immediately
        LSDB[id] = my_neighbors;
        return p;
    }

    // process an incoming LSP; return true if LSDB changed
    bool receive_lsp(const LSP& p) {
        auto it = LSDB.find(p.router_id);
        if (it == LSDB.end() || it->second != p.neighbors) {
            LSDB[p.router_id] = p.neighbors;
            return true;
        }
        return false;
    }

    // run Dijkstra on local LSDB
    void run_dijkstra() {
        // build adjacency
        unordered_map<int, vector<pair<int,int>>> G;
        for (auto &kv : LSDB) {
            int u = kv.first;
            for (auto &p : kv.second) {
                int v = p.first; int w = p.second;
                G[u].push_back({v,w});
            }
        }
        // initialize
        dist.clear(); next_hop.clear();
        for (auto &kv : LSDB) {
            dist[kv.first] = INF;
            next_hop[kv.first] = -1;
        }
        if (dist.find(id)==dist.end()) dist[id]=0;
        dist[id]=0;

        using pii = pair<int,int>;
        priority_queue<pii, vector<pii>, greater<pii>> pq;
        pq.push({0,id});
        while(!pq.empty()){
            auto [d,u]=pq.top(); pq.pop();
            if (d!=dist[u]) continue;
            for (auto &e:G[u]) {
                int v=e.first, w=e.second;
                if (dist.find(v)==dist.end() || dist[v] > d + w) {
                    dist[v]=d+w;
                    pq.push({dist[v], v});
                    // set next hop
                    // if u==id then v is direct neighbor
                    if (u==id) next_hop[v]=v;
                    else next_hop[v]=next_hop[u];
                }
            }
        }
    }

    void print_routing_table() {
        cout << "LS Router " << id << " routes:\n";
        for (auto &kv : dist) {
            cout << " dest=" << kv.first << " cost=" << kv.second << " next=" << next_hop[kv.first] << "\n";
        }
    }
};

// Simple simulator: create N routers, each with neighbor lists; simulate LSP flooding and compare convergence time to DV
int run_link_state_simulation(int N) {
    // initial ring topology
    vector<unordered_map<int,int>> neighbors(N);
    for (int i=0;i<N;i++){
        int j=(i+1)%N;
        neighbors[i][j]=1;
        neighbors[j][i]=1;
    }

    // create routers
    vector<LSRouter> routers;
    for (int i=0;i<N;i++) routers.emplace_back(i,N);

    // each originates its LSP
    struct FloodMsg { LSP pkt; int from; };
    queue<FloodMsg> q;
    for (int i=0;i<N;i++) {
        LSP p = routers[i].originate(neighbors[i]);
        q.push({p, i});
    }

    // flooding loop
    int msgs=0;
    while(!q.empty()) {
        auto m = q.front(); q.pop();
        msgs++;
        // deliver to all routers except origin
        for (int r=0;r<N;r++) {
            if (r==m.pkt.router_id) continue;
            bool changed = routers[r].receive_lsp(m.pkt);
            if (changed) {
                // re-flood from r: originate its own updated LSP reflecting its LSDB (we'll forward the same pkt for simplicity)
                for (int nb=0; nb<N; nb++) {
                    if (nb==r) continue;
                    q.push({m.pkt, r});
                }
            }
        }
    }

    // run Dijkstra locally and print tables
    for (int i=0;i<N;i++) {
        routers[i].run_dijkstra();
        routers[i].print_routing_table();
    }

    // simulate a link failure between 1 and 2
    cout << "Simulating link failure 1-2\n";
    neighbors[1].erase(2);
    neighbors[2].erase(1);

    // routers 1 and 2 originate new LSPs
    while (!q.empty()) q.pop();
    for (int i=0;i<N;i++) {
        LSP p = routers[i].originate(neighbors[i]);
        q.push({p,i});
    }
    int msgs2=0;
    while(!q.empty()) {
        auto m = q.front(); q.pop();
        msgs2++;
        for (int r=0;r<N;r++) {
            if (r==m.pkt.router_id) continue;
            bool changed = routers[r].receive_lsp(m.pkt);
            if (changed) {
                for (int nb=0; nb<N; nb++) {
                    if (nb==r) continue;
                    q.push({m.pkt, r});
                }
            }
        }
    }

    // re-run Dijkstra and print
    for (int i=0;i<N;i++) {
        routers[i].run_dijkstra();
        routers[i].print_routing_table();
    }

    cout << "LSP messages before failure: " << msgs << " | after failure: " << msgs2 << "\n";
    return msgs2;
}

int main() {
    cout << "Link State Simulator (Dijkstra + LSP Flooding)\n";
    int msgs = run_link_state_simulation(10);
    cout << "LSP messages after failure: " << msgs << "\n";
    return 0;
}

