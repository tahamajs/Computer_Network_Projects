// Simple Distance Vector Simulator
// Usage:
//  g++ -std=c++17 -O2 -o distance_vector distance_vector.cpp
//  ./distance_vector < example_topology.txt
//
// Input format:
//  First line: N (number of nodes)
//  Next N lines: N integers each (cost matrix). Use 9999 for INF (no direct link).
//
#include <bits/stdc++.h>
using namespace std;
const int INF = 9999;

struct Entry {
    int cost;
    int next;
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int N;
    if (!(cin >> N)) {
        cerr << "Expected integer N (number of nodes)\n";
        return 1;
    }
    vector<vector<int>> cost(N, vector<int>(N));
    for (int i = 0; i < N; ++i) {
        for (int j = 0; j < N; ++j) {
            cin >> cost[i][j];
        }
    }

    // Initialize routing tables
    vector<vector<Entry>> table(N, vector<Entry>(N));
    for (int i = 0; i < N; ++i) {
        for (int j = 0; j < N; ++j) {
            if (i == j) {
                table[i][j] = {0, i};
            } else if (cost[i][j] < INF) {
                table[i][j] = {cost[i][j], j};
            } else {
                table[i][j] = {INF, -1};
            }
        }
    }

    auto print_tables = [&](int iter) {
        cout << "=== Iteration " << iter << " ===\n";
        for (int i = 0; i < N; ++i) {
            cout << "Node " << i << " routing table:\n";
            cout << "dest\tcost\tnext\n";
            for (int d = 0; d < N; ++d) {
                cout << d << "\t";
                if (table[i][d].cost >= INF) cout << "INF\t";
                else cout << table[i][d].cost << "\t";
                if (table[i][d].next == -1) cout << "-\n";
                else cout << table[i][d].next << "\n";
            }
            cout << "\n";
        }
    };

    // Iterative asynchronous updates until convergence
    bool changed = true;
    int iter = 0;
    while (changed && iter < 100) {
        changed = false;
        ++iter;
        // Each node sends its vector to neighbors (synchronous sweep)
        for (int u = 0; u < N; ++u) {
            for (int v = 0; v < N; ++v) {
                if (cost[u][v] < INF && u != v) {
                    // u and v are neighbors; v receives u's vector
                    for (int d = 0; d < N; ++d) {
                        int viaCost = (cost[u][v] >= INF || table[v][d].cost >= INF) ? INF : cost[u][v] + table[v][d].cost;
                        // From perspective of u: consider route u -> v -> d
                        if (viaCost < table[u][d].cost) {
                            table[u][d].cost = viaCost;
                            table[u][d].next = v;
                            changed = true;
                        }
                    }
                }
            }
        }
        print_tables(iter);
    }

    cout << "Converged after " << iter << " iterations.\n";
    return 0;
}

