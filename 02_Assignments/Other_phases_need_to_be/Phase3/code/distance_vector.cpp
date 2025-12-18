// distance_vector.cpp
// Simple synchronous Distance-Vector simulation with optional poison reverse.
// Build: g++ -std=c++17 distance_vector.cpp -o distance_vector
// Usage: ./distance_vector sample_topo.txt --max-iter 50 --poison

#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <utility>
#include <limits>
#include <cstdlib>
using namespace std;
const int INF = 1000000000;

struct Edge { int u,v,w; };

int main(int argc, char** argv){
    if(argc < 2){
        cerr<<"Usage: "<<argv[0]<<" topo.txt [--max-iter N] [--poison]\n";
        return 1;
    }
    string fname = argv[1];
    int max_iter = 100;
    bool poison = false;
    for(int i=2;i<argc;i++){
        string s=argv[i];
        if(s=="--poison") poison = true;
        if(s=="--max-iter" && i+1<argc){ max_iter = stoi(argv[++i]); }
    }

    ifstream in(fname);
    if(!in){ cerr<<"Failed to open "<<fname<<"\n"; return 1; }
    int N,M; in>>N>>M;
    vector<vector<pair<int,int>>> adj(N);
    for(int i=0;i<M;i++){
        int u,v,w; in>>u>>v>>w;
        adj[u].push_back({v,w});
        adj[v].push_back({u,w}); // treat as undirected for simplicity
    }

    // distance tables: dist[node][dest] = cost, next[node][dest] = next hop
    vector<vector<int>> dist(N, vector<int>(N, INF));
    vector<vector<int>> next_hop(N, vector<int>(N, -1));

    for(int i=0;i<N;i++){
        dist[i][i]=0;
        next_hop[i][i]=i;
        for(auto [v,w]: adj[i]){
            dist[i][v]=w;
            next_hop[i][v]=v;
        }
    }

    auto print_tables = [&](int iter){
        cout<<"--- Iteration "<<iter<<" ---\n";
        for(int i=0;i<N;i++){
            cout<<"Node "<<i<<":\n";
            cout<<"Dest\tCost\tNext\n";
            for(int d=0;d<N;d++){
                cout<<d<<"\t";
                if(dist[i][d]>=INF) cout<<"INF\t";
                else cout<<dist[i][d]<<"\t";
                if(next_hop[i][d]<0) cout<<"-\n"; else cout<<next_hop[i][d]<<"\n";
            }
            cout<<"\n";
        }
    };

    print_tables(0);

    for(int iter=1; iter<=max_iter; ++iter){
        bool changed=false;
        // synchronous: gather copies of neighbors' tables
        vector<vector<int>> old_dist = dist;
        vector<vector<int>> old_next = next_hop;

        for(int u=0;u<N;u++){
            // send table from u to all neighbors v
            for(auto [v,w_uv]: adj[u]){
                // neighbor v receives u's dist vector
                for(int dest=0; dest<N; dest++){
                    int via_cost = (old_dist[u][dest]>=INF ? INF : old_dist[u][dest] + w_uv);
                    // poison reverse: if u's route to dest goes through v, then advertise INF to v
                    int advertised = via_cost;
                    if(poison && old_next[u][dest]==v) advertised = INF;
                    if(advertised < dist[v][dest]){
                        dist[v][dest] = advertised;
                        next_hop[v][dest] = (advertised>=INF ? -1 : u);
                        changed = true;
                    }
                }
            }
        }

        print_tables(iter);
        if(!changed){ cout<<"Converged at iteration "<<iter<<"\n"; break; }
        if(iter==max_iter) cout<<"Max iterations reached.\n";
    }

    return 0;
}


