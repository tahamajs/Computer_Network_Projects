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

const int INF = 16;

struct RouteEntry {
    int cost;
    int next_hop;
    int hold_down; // number of remaining hold-down cycles
    RouteEntry(): cost(INF), next_hop(-1), hold_down(0) {}
};

struct Update {
    int from;
    vector<int> costs; // indexed by destination
};

struct Router {
    int id;
    int n; // total routers
    vector<RouteEntry> table;
    vector<pair<int,int>> neighbors; // (neighbor_id, cost)
    int update_count = 0;
    bool poison_reverse = true;
    int hold_down_cycles = 3;

    Router(int id_, int n_, bool poison=true) {
        id = id_;
        n = n_;
        poison_reverse = poison;
        table.resize(n);
        for (int i = 0; i < n; ++i) {
            table[i].cost = (i==id?0:INF);
            table[i].next_hop = (i==id?id:-1);
            table[i].hold_down = 0;
        }
    }

    void add_neighbor(int nid, int cost) {
        neighbors.push_back({nid,cost});
        table[nid].cost = cost;
        table[nid].next_hop = nid;
    }

    // prepare update to send to neighbor 'to'
    Update prepare_update(int to) {
        Update u;
        u.from = id;
        u.costs.assign(n, INF);
        for (int d = 0; d < n; ++d) {
            int advertised = table[d].cost;
            if (poison_reverse && table[d].next_hop == to) {
                advertised = INF; // poison
            }
            u.costs[d] = advertised;
        }
        return u;
    }

    // decrease hold-down timers at the end of a round
    void tick_hold_downs() {
        for (int d = 0; d < n; ++d) {
            if (table[d].hold_down > 0) table[d].hold_down--;
        }
    }

    // apply update received from neighbor
    bool apply_update(const Update &u, int link_cost) {
        bool changed = false;
        for (int d = 0; d < n; ++d) {
            if (d == id) continue;
            int received = u.costs[d];
            int via_cost = (received >= INF ? INF : min(INF, received + link_cost));

            // If we're in hold-down for destination d, refuse worse routes
            if (table[d].hold_down > 0) {
                // Accept only strictly better routes (lower cost)
                if (via_cost < table[d].cost) {
                    table[d].cost = via_cost;
                    table[d].next_hop = (via_cost >= INF ? -1 : u.from);
                    changed = true;
                }
                continue;
            }

            if (via_cost < table[d].cost) {
                table[d].cost = via_cost;
                table[d].next_hop = (via_cost >= INF ? -1 : u.from);
                changed = true;
            } else if (table[d].next_hop == u.from && table[d].cost != via_cost) {
                // update when next hop is the same neighbor but cost changed
                table[d].cost = via_cost;
                if (via_cost >= INF) {
                    table[d].next_hop = -1;
                    // enter hold-down to avoid accepting transient bad info
                    table[d].hold_down = hold_down_cycles;
                }
                changed = true;
            }
        }
        if (changed) update_count++;
        return changed;
    }

    void log_table() const {
        cout << "Router " << id << " table:";
        for (int i = 0; i < n; ++i) {
            cout << " [" << i << " cost=" << table[i].cost << " via=" << table[i].next_hop;
            if (table[i].hold_down>0) cout << " HD=" << table[i].hold_down;
            cout << "]";
        }
        cout << "\n";
    }
};

// Event-driven DV simulator with hold-down and poison reverse toggle
int run_simulation(bool poison_reverse) {
    const int N = 10;
    vector<Router> R;
    for (int i = 0; i < N; ++i) R.emplace_back(i, N, poison_reverse);

    // create ring topology: 0-1-2-...-9-0 with cost 1
    vector<vector<int>> link_cost(N, vector<int>(N, INF));
    for (int i = 0; i < N; ++i) {
        int j = (i+1)%N;
        link_cost[i][j] = link_cost[j][i] = 1;
        R[i].add_neighbor(j, 1);
        R[j].add_neighbor(i, 1);
    }

    // initial convergence: flood updates until stable
    int rounds = 0;
    bool changed = true;
    while (changed && rounds < 100) {
        changed = false;
        vector<vector<Update>> outgoing(N);
        for (int i = 0; i < N; ++i) {
            for (auto [nb,c] : R[i].neighbors) {
                outgoing[nb].push_back(R[i].prepare_update(nb));
            }
        }
        for (int v = 0; v < N; ++v) {
            for (auto &u : outgoing[v]) {
                if (R[v].apply_update(u, link_cost[v][u.from])) changed = true;
            }
        }
        for (int i = 0; i < N; ++i) R[i].tick_hold_downs();
        rounds++;
    }

    cout << "Initial convergence rounds: " << rounds << "\n";
    for (int i = 0; i < N; ++i) R[i].log_table();

    // simulate link failure: break link between 1 and 2
    cout << "Simulating link failure between 1 and 2\n";
    link_cost[1][2] = link_cost[2][1] = INF;
    for (auto &p : R[1].neighbors) if (p.first==2) p.second = INF;
    for (auto &p : R[2].neighbors) if (p.first==1) p.second = INF;

    // re-run convergence and count updates
    rounds = 0;
    changed = true;
    int total_updates = 0;
    while (changed && rounds < 200) {
        changed = false;
        vector<vector<Update>> outgoing(N);
        for (int i = 0; i < N; ++i) {
            for (auto [nb,c] : R[i].neighbors) {
                outgoing[nb].push_back(R[i].prepare_update(nb));
            }
        }
        for (int v = 0; v < N; ++v) {
            for (auto &u : outgoing[v]) {
                if (R[v].apply_update(u, link_cost[v][u.from])) changed = true;
                total_updates++;
            }
        }
        for (int i = 0; i < N; ++i) R[i].tick_hold_downs();
        rounds++;
    }

    cout << "Post-failure convergence rounds: " << rounds << "\n";
    cout << "Total update messages exchanged (counted at receiver): " << total_updates << "\n";
    for (int i = 0; i < N; ++i) R[i].log_table();

    return total_updates;
}

int main() {
    cout << "Distance Vector simulation (INF=" << INF << ")\n";
    cout << "Run with Poison Reverse = true\n";
    int upd_poison = run_simulation(true);
    cout << "-----\n";
    cout << "Run with Poison Reverse = false\n";
    int upd_no_poison = run_simulation(false);
    cout << "-----\n";
    cout << "Updates with poison: " << upd_poison << " | without poison: " << upd_no_poison << "\n";
    return 0;
}

