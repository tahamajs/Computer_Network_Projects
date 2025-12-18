// distance_vector.cpp
// Advanced Distance-Vector Routing Simulator with Multiple Algorithms and Analysis
// Supports: Synchronous/Asynchronous updates, Poison Reverse, Split Horizon,
// Triggered Updates, Multiple Topologies, Convergence Analysis, Performance Benchmarking
//
// Build: g++ -std=c++17 -O2 -pthread distance_vector.cpp -o distance_vector
// Usage: ./distance_vector [options] topology.txt

#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <utility>
#include <limits>
#include <cstdlib>
#include <chrono>
#include <thread>
#include <mutex>
#include <condition_variable>
#include <queue>
#include <atomic>
#include <random>
#include <algorithm>
#include <sstream>
#include <iomanip>
#include <unordered_map>
#include <unordered_set>
#include <functional>
using namespace std;
using namespace chrono;

const int INF = 1000000000;
const double INF_DOUBLE = 1e100;

// Configuration structure
struct DVConfig {
    bool synchronous = true;
    bool poison_reverse = false;
    bool split_horizon = false;
    bool triggered_updates = false;
    int max_iterations = 100;
    double update_interval = 1.0; // seconds between updates
    int random_seed = 42;
    bool verbose = true;
    bool convergence_analysis = true;
    bool performance_benchmark = false;
    string topology_file;
    string output_file = "dv_results.json";
};

// Topology structures
struct Edge {
    int u, v, w;
    double reliability = 1.0; // Link reliability (0-1)
    bool active = true;
};

struct Topology {
    int num_nodes;
    vector<Edge> edges;
    vector<vector<pair<int, int>>> adj; // node -> (neighbor, weight)
    string name;

    void build_adjacency_list() {
        adj.assign(num_nodes, {});
        for (const auto& edge : edges) {
            if (edge.active) {
                adj[edge.u].emplace_back(edge.v, edge.w);
                adj[edge.v].emplace_back(edge.u, edge.w);
            }
        }
    }
};

// Distance Vector Node
class DVNode {
public:
    int id;
    vector<int> distance_table;
    vector<int> next_hop_table;
    vector<int> predecessor_table; // For convergence analysis
    vector<long long> last_update_time;
    vector<int> route_changes;
    vector<double> convergence_history;

    // Statistics
    int messages_sent = 0;
    int messages_received = 0;
    double total_energy = 0.0;
    int triggered_updates = 0;

    DVNode(int node_id, int num_nodes)
        : id(node_id), distance_table(num_nodes, INF),
          next_hop_table(num_nodes, -1), predecessor_table(num_nodes, -1),
          last_update_time(num_nodes, 0), route_changes(num_nodes, 0) {
        distance_table[id] = 0;
        next_hop_table[id] = id;
    }

    void initialize_direct_links(const vector<pair<int, int>>& neighbors) {
        for (const auto& [neighbor, weight] : neighbors) {
            if (weight < distance_table[neighbor]) {
                distance_table[neighbor] = weight;
                next_hop_table[neighbor] = neighbor;
                last_update_time[neighbor] = duration_cast<milliseconds>(
                    system_clock::now().time_since_epoch()).count();
            }
        }
    }

    bool update_route(int dest, int new_cost, int new_next_hop, int via_node) {
        if (new_cost < distance_table[dest]) {
            predecessor_table[dest] = next_hop_table[dest];
            distance_table[dest] = new_cost;
            next_hop_table[dest] = new_next_hop;
            route_changes[dest]++;
            last_update_time[dest] = duration_cast<milliseconds>(
                system_clock::now().time_since_epoch()).count();
            return true;
        }
        return false;
    }

    vector<pair<int, int>> get_advertisement(int to_node, bool poison_reverse,
                                           bool split_horizon) const {
        vector<pair<int, int>> advertisement;

        for (int dest = 0; dest < distance_table.size(); ++dest) {
            int advertised_cost = distance_table[dest];

            // Poison reverse: advertise infinity if route goes through receiver
            if (poison_reverse && next_hop_table[dest] == to_node) {
                advertised_cost = INF;
            }
            // Split horizon: don't advertise routes learned from receiver
            else if (split_horizon && next_hop_table[dest] == to_node) {
                continue; // Skip this route
            }

            advertisement.emplace_back(dest, advertised_cost);
        }

        return advertisement;
    }

    string to_string() const {
        ostringstream oss;
        oss << "Node " << id << ":\n";
        oss << "Dest\tCost\tNext\tChanges\tLastUpdate\n";
        for (size_t d = 0; d < distance_table.size(); ++d) {
            oss << d << "\t";
            if (distance_table[d] >= INF) oss << "INF\t";
            else oss << distance_table[d] << "\t";

            if (next_hop_table[d] < 0) oss << "-\t";
            else oss << next_hop_table[d] << "\t";

            oss << route_changes[d] << "\t";
            if (last_update_time[d] > 0) {
                oss << last_update_time[d] << "\n";
            } else {
                oss << "-\n";
            }
        }
        return oss.str();
    }
};

// Message structures for asynchronous communication
struct DVMessage {
    int from_node;
    int to_node;
    vector<pair<int, int>> advertisement; // (dest, cost) pairs
    long long timestamp;

    DVMessage(int from_, int to_, const vector<pair<int, int>>& adv)
        : from_node(from_), to_node(to_), advertisement(adv),
          timestamp(duration_cast<milliseconds>(
              system_clock::now().time_since_epoch()).count()) {}
};

struct ConvergenceMetrics {
    int iterations_to_converge = 0;
    double convergence_time = 0.0;
    int total_messages = 0;
    int total_route_changes = 0;
    double average_route_changes = 0.0;
    vector<double> convergence_progress;
    bool converged = false;

    string to_string() const {
        ostringstream oss;
        oss << fixed << setprecision(3);
        oss << "Convergence Analysis:\n";
        oss << "  Iterations to converge: " << iterations_to_converge << "\n";
        oss << "  Convergence time: " << convergence_time << " ms\n";
        oss << "  Total messages: " << total_messages << "\n";
        oss << "  Total route changes: " << total_route_changes << "\n";
        oss << "  Average route changes per node: " << average_route_changes << "\n";
        oss << "  Converged: " << (converged ? "Yes" : "No") << "\n";
        return oss.str();
    }
};

// Main Distance Vector Simulator
class DVSimulator {
private:
    DVConfig config;
    Topology topology;
    vector<DVNode> nodes;
    ConvergenceMetrics convergence_metrics;

    // Asynchronous communication
    mutex message_mutex;
    condition_variable message_cv;
    queue<DVMessage> message_queue;
    atomic<bool> running{false};
    vector<thread> node_threads;

    // Performance tracking
    steady_clock::time_point start_time;
    vector<double> iteration_times;

    // Random number generation
    mt19937 rng;

public:
    DVSimulator(const DVConfig& cfg) : config(cfg), rng(config.random_seed) {
        load_topology();
        initialize_nodes();
    }

    ~DVSimulator() {
        stop_async_simulation();
    }

    void run_simulation() {
        start_time = steady_clock::now();

        if (config.verbose) {
            cout << "Starting Distance Vector Simulation\n";
            cout << "Topology: " << topology.name << " (" << topology.num_nodes << " nodes, "
                 << topology.edges.size() << " edges)\n";
            cout << "Configuration: " << config_to_string() << "\n";
            print_initial_tables();
        }

        if (config.synchronous) {
            run_synchronous_simulation();
        } else {
            run_asynchronous_simulation();
        }

        if (config.convergence_analysis) {
            analyze_convergence();
        }

        if (config.verbose) {
            print_final_tables();
            cout << convergence_metrics.to_string();
        }

        if (config.performance_benchmark) {
            run_performance_benchmark();
        }

        save_results();
    }

private:
    void load_topology() {
        ifstream in(config.topology_file);
        if (!in) {
            throw runtime_error("Failed to open topology file: " + config.topology_file);
        }

        // Read topology format: num_nodes num_edges [name]
        string line;
        getline(in, line);
        stringstream ss(line);
        ss >> topology.num_nodes;
        int num_edges;
        ss >> num_edges;
        ss >> topology.name;

        topology.edges.resize(num_edges);
        for (int i = 0; i < num_edges; ++i) {
            in >> topology.edges[i].u >> topology.edges[i].v >> topology.edges[i].w;
        }

        topology.build_adjacency_list();
    }

    void initialize_nodes() {
        nodes.reserve(topology.num_nodes);
        for (int i = 0; i < topology.num_nodes; ++i) {
            nodes.emplace_back(i, topology.num_nodes);
            nodes.back().initialize_direct_links(topology.adj[i]);
        }
    }

    void run_synchronous_simulation() {
        vector<vector<int>> old_distance_tables;
        bool converged = false;

        for (int iter = 0; iter < config.max_iterations && !converged; ++iter) {
            auto iter_start = steady_clock::now();

            // Store old state for convergence check
            old_distance_tables.clear();
            for (const auto& node : nodes) {
                old_distance_tables.push_back(node.distance_table);
            }

            // Perform one synchronous update round
            converged = perform_synchronous_update();

            // Track convergence progress
            if (config.convergence_analysis) {
                double progress = calculate_convergence_progress(old_distance_tables);
                convergence_metrics.convergence_progress.push_back(progress);
            }

            iteration_times.push_back(
                duration_cast<microseconds>(steady_clock::now() - iter_start).count() / 1000.0);

            if (config.verbose) {
                cout << "\n--- Iteration " << (iter + 1) << " ---\n";
                if (converged) {
                    cout << "Converged at iteration " << (iter + 1) << "\n";
                }
            }

            convergence_metrics.iterations_to_converge = iter + 1;
        }

        if (!converged) {
            cout << "Maximum iterations reached without convergence\n";
        }

        convergence_metrics.converged = converged;
        convergence_metrics.convergence_time =
            duration_cast<milliseconds>(steady_clock::now() - start_time).count();
    }

    bool perform_synchronous_update() {
        bool changed = false;
        int message_count = 0;

        // For each node u, advertise its distance vector to all neighbors v and
        // immediately let v process the advertisement. This preserves the
        // neighbor weight (w_uv) in scope and avoids storing complex nested types.
        for (int u = 0; u < topology.num_nodes; ++u) {
            for (const auto& [v, w_uv] : topology.adj[u]) {
                // node u advertises to neighbor v
                auto adv = nodes[u].get_advertisement(v, config.poison_reverse, config.split_horizon);
                message_count++;

                // neighbor v processes advertisement from u
                for (const auto& pr : adv) {
                    int dest = pr.first;
                    int advertised_cost = pr.second;
                    int via_cost = (advertised_cost >= INF ? INF : advertised_cost + w_uv);
                    if (nodes[v].update_route(dest, via_cost, u, u)) {
                        changed = true;
                        convergence_metrics.total_route_changes++;
                        if (config.triggered_updates) {
                            nodes[v].triggered_updates++;
                        }
                    }
                }
                nodes[v].messages_received++;
            }
        }

        convergence_metrics.total_messages += message_count;
        return !changed;
    }

    void run_asynchronous_simulation() {
        running = true;
        node_threads.reserve(topology.num_nodes);

        // Start node threads
        for (int i = 0; i < topology.num_nodes; ++i) {
            node_threads.emplace_back(&DVSimulator::node_worker, this, i);
        }

        // Wait for convergence or timeout
        auto start = steady_clock::now();
        while (running &&
               duration_cast<seconds>(steady_clock::now() - start).count() < 300) { // 5 min timeout

            this_thread::sleep_for(milliseconds(100));

            if (check_convergence_async()) {
                running = false;
                convergence_metrics.converged = true;
                break;
            }
        }

        stop_async_simulation();
        convergence_metrics.convergence_time =
            duration_cast<milliseconds>(steady_clock::now() - start).count();
    }

    void node_worker(int node_id) {
        uniform_real_distribution<double> dist(0.5, 1.5); // Random update intervals

        while (running) {
            // Send updates to neighbors
            for (const auto& [neighbor, weight] : topology.adj[node_id]) {
                auto advertisement = nodes[node_id].get_advertisement(
                    neighbor, config.poison_reverse, config.split_horizon);

                {
                    lock_guard<mutex> lock(message_mutex);
                    message_queue.emplace(node_id, neighbor, advertisement);
                }
                message_cv.notify_one();

                nodes[node_id].messages_sent++;
            }

            // Process incoming messages
            process_incoming_messages(node_id);

            // Sleep before next update
            double sleep_time = config.update_interval * dist(rng);
            this_thread::sleep_for(milliseconds(static_cast<int>(sleep_time * 1000)));
        }
    }

    void process_incoming_messages(int node_id) {
        lock_guard<mutex> lock(message_mutex);
        queue<DVMessage> temp_queue;

        while (!message_queue.empty()) {
            DVMessage msg = message_queue.front();
            message_queue.pop();

            if (msg.to_node == node_id) {
                // Process the advertisement
                for (const auto& [dest, advertised_cost] : msg.advertisement) {
                    // Find weight to sender
                    int w_uv = INF;
                    for (const auto& [neighbor, weight] : topology.adj[node_id]) {
                        if (neighbor == msg.from_node) {
                            w_uv = weight;
                            break;
                        }
                    }

                    int via_cost = (advertised_cost >= INF ? INF : advertised_cost + w_uv);
                    if (nodes[node_id].update_route(dest, via_cost, msg.from_node, msg.from_node)) {
                        convergence_metrics.total_route_changes++;
                        nodes[node_id].triggered_updates++;
                    }
                }
                nodes[node_id].messages_received++;
            } else {
                temp_queue.push(msg);
            }
        }

        // Put back unprocessed messages
        while (!temp_queue.empty()) {
            message_queue.push(temp_queue.front());
            temp_queue.pop();
        }
    }

    void stop_async_simulation() {
        running = false;
        message_cv.notify_all();

        for (auto& thread : node_threads) {
            if (thread.joinable()) {
                thread.join();
            }
        }
        node_threads.clear();
    }

    bool check_convergence_async() const {
        // Check if all nodes have stable routing tables
        for (int i = 0; i < topology.num_nodes; ++i) {
            // Simple heuristic: no route changes in last N seconds
            auto now = duration_cast<milliseconds>(
                system_clock::now().time_since_epoch()).count();

            for (int dest = 0; dest < topology.num_nodes; ++dest) {
                if (now - nodes[i].last_update_time[dest] < 5000) { // 5 seconds
                    return false;
                }
            }
        }
        return true;
    }

    double calculate_convergence_progress(const vector<vector<int>>& old_tables) const {
        int total_routes = topology.num_nodes * topology.num_nodes;
        int stable_routes = 0;

        for (int node = 0; node < topology.num_nodes; ++node) {
            for (int dest = 0; dest < topology.num_nodes; ++dest) {
                if (nodes[node].distance_table[dest] == old_tables[node][dest]) {
                    stable_routes++;
                }
            }
        }

        return static_cast<double>(stable_routes) / total_routes;
    }

    void analyze_convergence() {
        convergence_metrics.average_route_changes =
            static_cast<double>(convergence_metrics.total_route_changes) / topology.num_nodes;

        // Calculate convergence rate
        if (!convergence_metrics.convergence_progress.empty()) {
            double initial_progress = convergence_metrics.convergence_progress[0];
            double final_progress = convergence_metrics.convergence_progress.back();
            double convergence_rate = (final_progress - initial_progress) /
                                    convergence_metrics.convergence_progress.size();
            // Could store this for further analysis
        }
    }

    void run_performance_benchmark() {
        cout << "\n=== Performance Benchmark ===\n";

        // Memory usage estimation
        size_t memory_per_node = sizeof(DVNode) + topology.num_nodes * (3 * sizeof(int) + sizeof(long long));
        size_t total_memory = memory_per_node * topology.num_nodes;
        cout << "Estimated memory usage: " << (total_memory / 1024.0) << " KB\n";

        // Average iteration time
        if (!iteration_times.empty()) {
            double avg_time = accumulate(iteration_times.begin(), iteration_times.end(), 0.0) /
                            iteration_times.size();
            cout << "Average iteration time: " << avg_time << " ms\n";
        }

        // Communication complexity
        cout << "Total messages exchanged: " << convergence_metrics.total_messages << "\n";
        cout << "Messages per node: " << (convergence_metrics.total_messages /
                                          static_cast<double>(topology.num_nodes)) << "\n";

        // Routing table stability
        int total_route_changes = 0;
        for (const auto& node : nodes) {
            total_route_changes += accumulate(node.route_changes.begin(), node.route_changes.end(), 0);
        }
        cout << "Total route changes: " << total_route_changes << "\n";
    }

    void save_results() {
        ofstream out(config.output_file);
        if (!out) {
            cerr << "Failed to open output file: " << config.output_file << "\n";
            return;
        }

        out << "{\n";
        out << "  \"topology\": {\n";
        out << "    \"name\": \"" << topology.name << "\",\n";
        out << "    \"nodes\": " << topology.num_nodes << ",\n";
        out << "    \"edges\": " << topology.edges.size() << "\n";
        out << "  },\n";

        out << "  \"configuration\": " << config_to_json() << ",\n";

        out << "  \"convergence\": {\n";
        out << "    \"iterations\": " << convergence_metrics.iterations_to_converge << ",\n";
        out << "    \"time_ms\": " << convergence_metrics.convergence_time << ",\n";
        out << "    \"converged\": " << (convergence_metrics.converged ? "true" : "false") << ",\n";
        out << "    \"total_messages\": " << convergence_metrics.total_messages << ",\n";
        out << "    \"total_route_changes\": " << convergence_metrics.total_route_changes << "\n";
        out << "  },\n";

        out << "  \"final_routes\": [\n";
        for (int i = 0; i < topology.num_nodes; ++i) {
            out << "    {\n";
            out << "      \"node\": " << i << ",\n";
            out << "      \"routes\": [\n";
            for (int d = 0; d < topology.num_nodes; ++d) {
                out << "        {\"dest\": " << d << ", \"cost\": ";
                if (nodes[i].distance_table[d] >= INF) out << "\"INF\"";
                else out << nodes[i].distance_table[d];
                out << ", \"next_hop\": ";
                if (nodes[i].next_hop_table[d] < 0) out << "\"-\"";
                else out << nodes[i].next_hop_table[d];
                out << "}";
                if (d < topology.num_nodes - 1) out << ",";
                out << "\n";
            }
            out << "      ]\n";
            out << "    }";
            if (i < topology.num_nodes - 1) out << ",";
            out << "\n";
        }
        out << "  ]\n";
        out << "}\n";
    }

    string config_to_string() const {
        ostringstream oss;
        oss << "Sync=" << (config.synchronous ? "Yes" : "No");
        oss << ", PoisonReverse=" << (config.poison_reverse ? "Yes" : "No");
        oss << ", SplitHorizon=" << (config.split_horizon ? "Yes" : "No");
        oss << ", TriggeredUpdates=" << (config.triggered_updates ? "Yes" : "No");
        return oss.str();
    }

    string config_to_json() const {
        ostringstream oss;
        oss << "{\n";
        oss << "    \"synchronous\": " << (config.synchronous ? "true" : "false") << ",\n";
        oss << "    \"poison_reverse\": " << (config.poison_reverse ? "true" : "false") << ",\n";
        oss << "    \"split_horizon\": " << (config.split_horizon ? "true" : "false") << ",\n";
        oss << "    \"triggered_updates\": " << (config.triggered_updates ? "true" : "false") << ",\n";
        oss << "    \"max_iterations\": " << config.max_iterations << "\n";
        oss << "  }";
        return oss.str();
    }

    void print_initial_tables() {
        cout << "\nInitial Routing Tables:\n";
        for (const auto& node : nodes) {
            cout << node.to_string() << "\n";
        }
    }

    void print_final_tables() {
        cout << "\nFinal Routing Tables:\n";
        for (const auto& node : nodes) {
            cout << node.to_string() << "\n";
        }
    }
};

// Predefined topologies for testing
vector<Topology> create_test_topologies() {
    vector<Topology> topologies;

    // Simple line topology
    {
        Topology line;
        line.name = "Line";
        line.num_nodes = 4;
        line.edges = {
            {0, 1, 1}, {1, 2, 1}, {2, 3, 1}
        };
        line.build_adjacency_list();
        topologies.push_back(line);
    }

    // Star topology
    {
        Topology star;
        star.name = "Star";
        star.num_nodes = 5;
        for (int i = 1; i < 5; ++i) {
            star.edges.push_back({0, i, 1});
        }
        star.build_adjacency_list();
        topologies.push_back(star);
    }

    // Ring topology
    {
        Topology ring;
        ring.name = "Ring";
        ring.num_nodes = 5;
        for (int i = 0; i < 5; ++i) {
            ring.edges.push_back({i, (i + 1) % 5, 1});
        }
        ring.build_adjacency_list();
        topologies.push_back(ring);
    }

    return topologies;
}

int main(int argc, char** argv) {
    if (argc < 2) {
        cout << "Advanced Distance Vector Routing Simulator\n";
        cout << "Usage: " << argv[0] << " topology.txt [options]\n\n";
        cout << "Options:\n";
        cout << "  --async                 Asynchronous updates\n";
        cout << "  --poison-reverse        Enable poison reverse\n";
        cout << "  --split-horizon         Enable split horizon\n";
        cout << "  --triggered-updates     Enable triggered updates\n";
        cout << "  --max-iter N           Maximum iterations (default: 100)\n";
        cout << "  --update-interval S    Update interval in seconds (default: 1.0)\n";
        cout << "  --seed N               Random seed (default: 42)\n";
        cout << "  --quiet                Suppress verbose output\n";
        cout << "  --benchmark            Run performance benchmark\n";
        cout << "  --output FILE          Output JSON file (default: dv_results.json)\n";
        cout << "  --test-all             Test all predefined topologies\n";
        return 0;
    }

    DVConfig config;
    config.topology_file = argv[1];

    // Parse command line arguments
    for (int i = 2; i < argc; ++i) {
        string arg = argv[i];
        if (arg == "--async") config.synchronous = false;
        else if (arg == "--poison-reverse") config.poison_reverse = true;
        else if (arg == "--split-horizon") config.split_horizon = true;
        else if (arg == "--triggered-updates") config.triggered_updates = true;
        else if (arg == "--benchmark") config.performance_benchmark = true;
        else if (arg == "--quiet") config.verbose = false;
        else if (arg == "--test-all") {
            // Test all predefined topologies
            auto topologies = create_test_topologies();
            for (const auto& topo : topologies) {
                cout << "\n=== Testing " << topo.name << " Topology ===\n";

                // Create temporary topology file
                ofstream temp_topo("temp_topo.txt");
                temp_topo << topo.num_nodes << " " << topo.edges.size() << " " << topo.name << "\n";
                for (const auto& edge : topo.edges) {
                    temp_topo << edge.u << " " << edge.v << " " << edge.w << "\n";
                }
                temp_topo.close();

                config.topology_file = "temp_topo.txt";
                config.output_file = "dv_results_" + topo.name + ".json";

                try {
                    DVSimulator simulator(config);
                    simulator.run_simulation();
                } catch (const exception& e) {
                    cerr << "Error testing " << topo.name << ": " << e.what() << "\n";
                }
            }

            // Clean up
            remove("temp_topo.txt");
            return 0;
        }
        else if (arg == "--max-iter" && i + 1 < argc) config.max_iterations = stoi(argv[++i]);
        else if (arg == "--update-interval" && i + 1 < argc) config.update_interval = stod(argv[++i]);
        else if (arg == "--seed" && i + 1 < argc) config.random_seed = stoi(argv[++i]);
        else if (arg == "--output" && i + 1 < argc) config.output_file = argv[++i];
    }

    try {
        DVSimulator simulator(config);
        simulator.run_simulation();
        cout << "\nSimulation completed successfully!\n";
        cout << "Results saved to: " << config.output_file << "\n";
    } catch (const exception& e) {
        cerr << "Simulation failed: " << e.what() << "\n";
        return 1;
    }

    return 0;
}


