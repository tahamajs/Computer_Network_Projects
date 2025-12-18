#include <iostream>
#include <vector>
#include <map>
#include <set>
#include <memory>
#include <algorithm>
#include <string>
#include <regex>
#include <iomanip>
#include <limits>
using namespace std;

typedef long long ll;

// Performance metrics collector
struct PerformanceMetrics {
    ll convergence_time;      // Time to reach stable state (ms)
    int message_count;        // Total control messages sent
    int max_routing_table_size;  // Peak routing table entries
    double average_path_length;   // Average hop count
    double network_stability;     // Route change frequency (changes/second)
    map<string, double> custom_metrics;

    PerformanceMetrics() : convergence_time(0), message_count(0),
                          max_routing_table_size(0), average_path_length(0.0),
                          network_stability(0.0) {}

    void print() const {
        cout << "Performance Metrics:" << endl;
        cout << "  Convergence Time: " << convergence_time << " ms" << endl;
        cout << "  Control Messages: " << message_count << endl;
        cout << "  Max Routing Table Size: " << max_routing_table_size << endl;
        cout << "  Average Path Length: " << fixed << setprecision(2) << average_path_length << endl;
        cout << "  Network Stability: " << network_stability << " changes/sec" << endl;
        for (const auto& [key, value] : custom_metrics) {
            cout << "  " << key << ": " << value << endl;
        }
    }
};

// Protocol analyzer base class
class ProtocolAnalyzer {
protected:
    string protocol_name;
    vector<PerformanceMetrics> metrics_history;

public:
    ProtocolAnalyzer(const string& name) : protocol_name(name) {}
    virtual ~ProtocolAnalyzer() = default;  // Virtual destructor

    virtual void analyze_convergence(const vector<vector<int>>& routing_tables_over_time) = 0;
    virtual void analyze_message_overhead(const vector<pair<int, int>>& messages) = 0;
    virtual PerformanceMetrics get_current_metrics() const = 0;

    string get_name() const { return protocol_name; }
};

// Distance Vector analyzer
class DVAnalyzer : public ProtocolAnalyzer {
private:
    PerformanceMetrics current_metrics;
    vector<ll> update_timestamps;
    int total_messages;

public:
    DVAnalyzer() : ProtocolAnalyzer("Distance Vector"), total_messages(0) {}

    void record_message(int from, int to, ll timestamp) {
        update_timestamps.push_back(timestamp);
        total_messages++;
        current_metrics.message_count = total_messages;
    }

    void analyze_convergence(const vector<vector<int>>& routing_tables_over_time) override {
        if (routing_tables_over_time.size() < 2) return;

        // Find when routing tables stabilize
        bool converged = false;
        size_t convergence_point = 0;

        for (size_t t = 1; t < routing_tables_over_time.size(); ++t) {
            if (routing_tables_over_time[t] == routing_tables_over_time[t-1]) {
                converged = true;
                convergence_point = t;
                break;
            }
        }

        if (converged && !update_timestamps.empty()) {
            current_metrics.convergence_time = update_timestamps[convergence_point] - update_timestamps[0];
        }

        // Calculate average path length
        if (!routing_tables_over_time.empty()) {
            double total_hops = 0;
            int valid_paths = 0;
            const auto& final_table = routing_tables_over_time.back();
            for (int hops : final_table) {
                if (hops > 0 && hops < 1000) {  // Reasonable hop count
                    total_hops += hops;
                    valid_paths++;
                }
            }
            if (valid_paths > 0) {
                current_metrics.average_path_length = total_hops / valid_paths;
            }
        }
    }

    void analyze_message_overhead(const vector<pair<int, int>>& messages) override {
        // DV messages are typically full routing table updates
        // Assume each message contains full routing table
        current_metrics.custom_metrics["avg_messages_per_router"] =
            static_cast<double>(total_messages) / max(1, (int)messages.size());
    }

    PerformanceMetrics get_current_metrics() const override {
        return current_metrics;
    }
};

// Link State analyzer
class LSAnalyzer : public ProtocolAnalyzer {
private:
    PerformanceMetrics current_metrics;
    set<pair<int, int>> flooded_links;  // Links that have been flooded
    int flooding_messages;

public:
    LSAnalyzer() : ProtocolAnalyzer("Link State"), flooding_messages(0) {}

    void record_flood(int from, int to, ll timestamp) {
        flooded_links.insert({min(from, to), max(from, to)});
        flooding_messages++;
        current_metrics.message_count = flooding_messages;
    }

    void analyze_convergence(const vector<vector<int>>& routing_tables_over_time) override {
        // LS converges when all routers have consistent LSDB
        // Simplified: assume convergence when routing tables stabilize
        if (routing_tables_over_time.size() < 2) return;

        bool converged = false;
        size_t convergence_point = 0;

        for (size_t t = 1; t < routing_tables_over_time.size(); ++t) {
            if (routing_tables_over_time[t] == routing_tables_over_time[t-1]) {
                converged = true;
                convergence_point = t;
                break;
            }
        }

        if (converged) {
            current_metrics.convergence_time = convergence_point * 100;  // Assume 100ms per round
        }

        // Calculate metrics
        if (!routing_tables_over_time.empty()) {
            const auto& final_table = routing_tables_over_time.back();
            double total_hops = 0;
            int valid_paths = 0;
            for (int hops : final_table) {
                if (hops > 0 && hops < 1000) {
                    total_hops += hops;
                    valid_paths++;
                }
            }
            if (valid_paths > 0) {
                current_metrics.average_path_length = total_hops / valid_paths;
            }
        }
    }

    void analyze_message_overhead(const vector<pair<int, int>>& messages) override {
        // LS messages are LSP floods
        current_metrics.custom_metrics["flooding_efficiency"] =
            static_cast<double>(flooded_links.size()) / max(1, flooding_messages);
        current_metrics.custom_metrics["redundant_messages"] =
            flooding_messages - flooded_links.size();
    }

    PerformanceMetrics get_current_metrics() const override {
        return current_metrics;
    }
};

// Comparative analysis engine
class ProtocolComparator {
private:
    vector<unique_ptr<ProtocolAnalyzer>> analyzers;
    map<string, vector<PerformanceMetrics>> results;

public:
    void add_analyzer(unique_ptr<ProtocolAnalyzer> analyzer) {
        analyzers.push_back(std::move(analyzer));
    }

    void run_comparison(int network_size, int simulation_time) {
        cout << "Running Protocol Comparison Analysis" << endl;
        cout << "Network Size: " << network_size << " nodes" << endl;
        cout << "Simulation Time: " << simulation_time << " time units" << endl;
        cout << "======================================" << endl;

        // Run analysis for each protocol
        for (auto& analyzer : analyzers) {
            cout << "\nAnalyzing " << analyzer->get_name() << ":" << endl;

            // Generate synthetic data (in real implementation, this would come from simulation)
            auto metrics = generate_synthetic_metrics(analyzer->get_name(), network_size, simulation_time);
            metrics.print();

            results[analyzer->get_name()].push_back(metrics);
        }

        // Generate comparison report
        generate_comparison_report();
    }

private:
    PerformanceMetrics generate_synthetic_metrics(const string& protocol, int net_size, int sim_time) {
        PerformanceMetrics m;

        if (protocol == "Distance Vector") {
            // DV characteristics: slower convergence, more messages
            m.convergence_time = net_size * 200 + rand() % 500;  // O(n) convergence
            m.message_count = net_size * net_size * 2;  // Many updates
            m.average_path_length = log2(net_size) + 1;
            m.network_stability = 0.1;  // Moderate route flapping
            m.custom_metrics["counting_to_infinity_risk"] = 0.3;
        } else if (protocol == "Link State") {
            // LS characteristics: faster convergence, fewer messages
            m.convergence_time = sqrt(net_size) * 50 + rand() % 100;  // O(sqrt(n)) convergence
            m.message_count = net_size * 3;  // LSP floods
            m.average_path_length = log2(net_size) + 1;
            m.network_stability = 0.05;  // More stable
            m.custom_metrics["flooding_overhead"] = 0.15;
        } else if (protocol == "Path Vector") {
            // BGP characteristics: slow convergence, policy-based
            m.convergence_time = net_size * 1000 + rand() % 2000;  // Very slow
            m.message_count = net_size * net_size / 4;  // Selective updates
            m.average_path_length = net_size / 3;  // Internet paths
            m.network_stability = 0.02;  // Very stable
            m.custom_metrics["policy_complexity"] = 0.8;
        }

        m.max_routing_table_size = net_size - 1;
        return m;
    }

    void generate_comparison_report() {
        cout << "\n" << string(60, '=') << endl;
        cout << "PROTOCOL COMPARISON REPORT" << endl;
        cout << string(60, '=') << endl;

        if (results.empty()) return;

        // Table headers
        cout << left << setw(15) << "Protocol"
             << setw(15) << "Convergence"
             << setw(12) << "Messages"
             << setw(12) << "Avg Hops"
             << setw(12) << "Stability" << endl;
        cout << string(66, '-') << endl;

        // Table data
        for (const auto& [protocol, metrics_list] : results) {
            if (metrics_list.empty()) continue;
            const auto& m = metrics_list.back();
            cout << left << setw(15) << protocol
                 << setw(15) << to_string(m.convergence_time) + "ms"
                 << setw(12) << m.message_count
                 << setw(12) << fixed << setprecision(1) << m.average_path_length
                 << setw(12) << fixed << setprecision(3) << m.network_stability << endl;
        }

        cout << "\nKey Insights:" << endl;
        cout << "• Distance Vector: Good for small, stable networks" << endl;
        cout << "• Link State: Excellent for large, dynamic networks" << endl;
        cout << "• Path Vector: Necessary for policy-rich inter-domain routing" << endl;
        cout << "• Convergence time increases with network size for all protocols" << endl;
        cout << "• Control message overhead varies significantly by protocol" << endl;
    }
};

// Complexity analysis
class ComplexityAnalyzer {
public:
    static void analyze_dv_complexity() {
        cout << "\nDistance Vector Complexity Analysis:" << endl;
        cout << "===================================" << endl;
        cout << "Time Complexity:" << endl;
        cout << "  • Convergence: O(diameter) in stable networks" << endl;
        cout << "  • Worst case: O(infinity) with counting-to-infinity" << endl;
        cout << "  • Message processing: O(|routing_table|) per update" << endl;
        cout << endl;
        cout << "Space Complexity:" << endl;
        cout << "  • O(N) routing table entries" << endl;
        cout << "  • O(1) additional state per neighbor" << endl;
        cout << endl;
        cout << "Communication Complexity:" << endl;
        cout << "  • O(N * |routing_table|) per update cycle" << endl;
        cout << "  • Triggered updates: O(changed_routes)" << endl;
    }

    static void analyze_ls_complexity() {
        cout << "\nLink State Complexity Analysis:" << endl;
        cout << "===============================" << endl;
        cout << "Time Complexity:" << endl;
        cout << "  • SPF computation: O((N+M)log N) with Fibonacci heap" << endl;
        cout << "  • Convergence: O(diameter) flooding time" << endl;
        cout << "  • LSDB maintenance: O(N) per router" << endl;
        cout << endl;
        cout << "Space Complexity:" << endl;
        cout << "  • LSDB: O(N*M) total network topology" << endl;
        cout << "  • Routing table: O(N) per router" << endl;
        cout << endl;
        cout << "Communication Complexity:" << endl;
        cout << "  • Initial flooding: O(N*M) messages" << endl;
        cout << "  • Incremental updates: O(changed_links)" << endl;
    }

    static void analyze_bgp_complexity() {
        cout << "\nBGP Complexity Analysis:" << endl;
        cout << "========================" << endl;
        cout << "Time Complexity:" << endl;
        cout << "  • Best path selection: O(candidates * path_length)" << endl;
        cout << "  • Convergence: Highly variable (minutes to hours)" << endl;
        cout << "  • Policy evaluation: Depends on policy complexity" << endl;
        cout << endl;
        cout << "Space Complexity:" << endl;
        cout << "  • RIB: O(routes_per_peer * peers)" << endl;
        cout << "  • Adj-RIB-In/Out: O(routes) per peer" << endl;
        cout << endl;
        cout << "Communication Complexity:" << endl;
        cout << "  • Route advertisements: O(routes_changed)" << endl;
        cout << "  • Keepalives: O(peers) per period" << endl;
    }
};

int main() {
    cout << "Advanced Network Protocol Performance Analysis" << endl;
    cout << string(50, '=') << endl;

    // Demonstrate complexity analysis
    ComplexityAnalyzer::analyze_dv_complexity();
    ComplexityAnalyzer::analyze_ls_complexity();
    ComplexityAnalyzer::analyze_bgp_complexity();

    // Run comparative analysis
    ProtocolComparator comparator;

    comparator.add_analyzer(make_unique<DVAnalyzer>());
    comparator.add_analyzer(make_unique<LSAnalyzer>());
    // Note: Path Vector analyzer could be added here

    comparator.run_comparison(10, 10000);  // 10 nodes, 10 seconds

    return 0;
}