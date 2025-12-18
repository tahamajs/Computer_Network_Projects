#include <iostream>
#include <vector>
#include <map>
#include <unordered_map>
#include <unordered_set>
#include <queue>
#include <algorithm>
#include <memory>
#include <functional>

using namespace std;

// Software-Defined Networking (SDN) and Network Function Virtualization (NFV) Implementation

// OpenFlow-style Flow Rule
struct FlowRule {
    int priority;
    unordered_map<string, string> match_fields;
    vector<string> actions;
    int timeout;  // Seconds
    int cookie;   // Unique identifier

    bool matches_packet(const unordered_map<string, string>& packet_headers) const {
        for (const auto& field : match_fields) {
            auto it = packet_headers.find(field.first);
            if (it == packet_headers.end() || it->second != field.second) {
                return false;
            }
        }
        return true;
    }
};

// Virtual Network Function (VNF)
class VirtualNetworkFunction {
protected:
    string name;
    int processing_capacity;  // Packets per second
    double current_load;

public:
    VirtualNetworkFunction(const string& n, int capacity)
        : name(n), processing_capacity(capacity), current_load(0.0) {}

    virtual ~VirtualNetworkFunction() {}

    virtual bool process_packet(unordered_map<string, string>& packet) = 0;

    bool can_handle_load(double additional_load) const {
        return (current_load + additional_load) <= 1.0;
    }

    void update_load(double load_change) {
        current_load = max(0.0, min(1.0, current_load + load_change));
    }

    string get_name() const { return name; }
    double get_load() const { return current_load; }
};

// Firewall VNF
class FirewallVNF : public VirtualNetworkFunction {
private:
    unordered_set<string> blocked_ips;
    unordered_set<string> blocked_ports;

public:
    FirewallVNF() : VirtualNetworkFunction("Firewall", 10000) {
        // Initialize with some blocked addresses
        blocked_ips = {"192.168.1.100", "10.0.0.5"};
        blocked_ports = {"23", "3389"};  // Telnet, RDP
    }

    bool process_packet(unordered_map<string, string>& packet) override {
        auto src_ip = packet.find("src_ip");
        auto dst_port = packet.find("dst_port");

        if (src_ip != packet.end() && blocked_ips.count(src_ip->second)) {
            cout << "Firewall blocked packet from " << src_ip->second << endl;
            return false;  // Drop packet
        }

        if (dst_port != packet.end() && blocked_ports.count(dst_port->second)) {
            cout << "Firewall blocked packet to port " << dst_port->second << endl;
            return false;  // Drop packet
        }

        update_load(0.01);  // Small processing load
        return true;  // Allow packet
    }
};

// Load Balancer VNF
class LoadBalancerVNF : public VirtualNetworkFunction {
private:
    vector<string> backend_servers;
    int next_server;

public:
    LoadBalancerVNF() : VirtualNetworkFunction("LoadBalancer", 5000), next_server(0) {
        backend_servers = {"10.0.0.10", "10.0.0.11", "10.0.0.12"};
    }

    bool process_packet(unordered_map<string, string>& packet) override {
        auto dst_ip = packet.find("dst_ip");
        if (dst_ip != packet.end() && dst_ip->second == "10.0.0.100") {  // VIP
            // Load balancing decision
            string selected_server = backend_servers[next_server];
            packet["dst_ip"] = selected_server;

            next_server = (next_server + 1) % backend_servers.size();

            cout << "Load balancer redirected to " << selected_server << endl;
        }

        update_load(0.02);
        return true;
    }
};

// Service Chain
struct ServiceChain {
    string name;
    vector<shared_ptr<VirtualNetworkFunction>> vnfs;
    string entry_point;
    string exit_point;

    bool process_packet(unordered_map<string, string> packet) {
        cout << "Processing packet through service chain: " << name << endl;

        for (auto& vnf : vnfs) {
            cout << "  -> " << vnf->get_name()
                 << " (load: " << (vnf->get_load() * 100) << "%)" << endl;

            if (!vnf->process_packet(packet)) {
                cout << "  Packet dropped by " << vnf->get_name() << endl;
                return false;
            }
        }

        cout << "  Packet successfully processed through chain" << endl;
        return true;
    }
};

// SDN Switch
class SDN_Switch {
private:
    int switch_id;
    unordered_map<int, FlowRule> flow_table;  // Cookie -> Rule
    function<void(unordered_map<string, string>)> packet_out_handler;

public:
    SDN_Switch(int id) : switch_id(id) {}

    void set_packet_out_handler(function<void(unordered_map<string, string>)> handler) {
        packet_out_handler = handler;
    }

    void install_flow_rule(const FlowRule& rule) {
        flow_table[rule.cookie] = rule;
        cout << "Switch " << switch_id << " installed flow rule (cookie: "
             << rule.cookie << ", priority: " << rule.priority << ")" << endl;
    }

    void remove_flow_rule(int cookie) {
        if (flow_table.erase(cookie)) {
            cout << "Switch " << switch_id << " removed flow rule (cookie: "
                 << cookie << ")" << endl;
        }
    }

    bool process_packet(unordered_map<string, string> packet) {
        // Find matching flow rule (highest priority first)
        FlowRule* matching_rule = nullptr;
        int highest_priority = -1;

        for (auto& rule_pair : flow_table) {
            if (rule_pair.second.matches_packet(packet) &&
                rule_pair.second.priority > highest_priority) {
                matching_rule = &rule_pair.second;
                highest_priority = rule_pair.second.priority;
            }
        }

        if (matching_rule) {
            // Apply actions
            cout << "Switch " << switch_id << " applying flow rule (cookie: "
                 << matching_rule->cookie << ")" << endl;

            for (const string& action : matching_rule->actions) {
                if (action == "FORWARD") {
                    // Forward to next hop
                    cout << "  Forwarding packet" << endl;
                } else if (action == "DROP") {
                    cout << "  Dropping packet" << endl;
                    return false;
                } else if (action.find("OUTPUT:") == 0) {
                    // Output to specific port
                    string port = action.substr(7);
                    cout << "  Outputting to port " << port << endl;
                }
            }
            return true;
        } else {
            // No matching rule - send to controller
            cout << "Switch " << switch_id << " no matching flow rule, sending to controller" << endl;
            if (packet_out_handler) {
                packet_out_handler(packet);
            }
            return false;
        }
    }

    void print_flow_table() const {
        cout << "Flow Table for Switch " << switch_id << ":" << endl;
        for (const auto& rule_pair : flow_table) {
            cout << "  Cookie: " << rule_pair.first
                 << ", Priority: " << rule_pair.second.priority
                 << ", Actions: ";
            for (size_t i = 0; i < rule_pair.second.actions.size(); ++i) {
                cout << rule_pair.second.actions[i];
                if (i < rule_pair.second.actions.size() - 1) cout << ",";
            }
            cout << endl;
        }
    }
};

// SDN Controller
class SDN_Controller {
private:
    vector<SDN_Switch*> switches;
    vector<ServiceChain> service_chains;
    unordered_map<string, vector<int>> topology;  // IP -> path of switch IDs

    // Routing algorithms
    function<vector<int>(int, int)> shortest_path;
    function<vector<int>(int, int)> load_balanced_path;

public:
    SDN_Controller() {
        // Initialize routing algorithms
        shortest_path = [this](int src, int dst) { return compute_shortest_path(src, dst); };
        load_balanced_path = [this](int src, int dst) { return compute_load_balanced_path(src, dst); };
    }

    void add_switch(SDN_Switch* sw) {
        switches.push_back(sw);
        sw->set_packet_out_handler([this](unordered_map<string, string> packet) {
            this->handle_packet_in(packet);
        });
    }

    void add_service_chain(const ServiceChain& chain) {
        service_chains.push_back(chain);
        cout << "Added service chain: " << chain.name << endl;
    }

    void install_path(int source, int destination, const vector<int>& switch_path,
                     const string& service_chain_name = "") {

        // Find service chain
        ServiceChain* chain = nullptr;
        for (auto& sc : service_chains) {
            if (sc.name == service_chain_name) {
                chain = &sc;
                break;
            }
        }

        // Install flow rules along the path
        for (size_t i = 0; i < switch_path.size(); ++i) {
            int switch_id = switch_path[i];
            SDN_Switch* sw = switches[switch_id];

            if (!sw) continue;

            // Create flow rule
            FlowRule rule;
            rule.priority = 100;
            rule.match_fields["dst_ip"] = to_string(destination);
            rule.cookie = source * 1000 + destination * 10 + i;  // Unique cookie

            if (i < switch_path.size() - 1) {
                // Not the last switch - forward to next
                rule.actions = {"FORWARD", "OUTPUT:" + to_string(switch_path[i+1])};
            } else {
                // Last switch - deliver to destination
                rule.actions = {"FORWARD", "OUTPUT:FINAL"};
            }

            rule.timeout = 300;  // 5 minutes

            sw->install_flow_rule(rule);

            // Apply service chain if specified
            if (chain && !chain->vnfs.empty()) {
                unordered_map<string, string> test_packet = {
                    {"src_ip", to_string(source)},
                    {"dst_ip", to_string(destination)},
                    {"src_port", "12345"},
                    {"dst_port", "80"}
                };

                chain->process_packet(test_packet);
            }
        }

        cout << "Installed path from " << source << " to " << destination
             << " through switches: ";
        for (int sw : switch_path) cout << sw << " ";
        cout << endl;
    }

    void handle_packet_in(const unordered_map<string, string>& packet) {
        // Controller logic for unknown packets
        cout << "Controller received packet_in" << endl;

        auto src_ip = packet.find("src_ip");
        auto dst_ip = packet.find("dst_ip");

        if (src_ip != packet.end() && dst_ip != packet.end()) {
            int src = stoi(src_ip->second);
            int dst = stoi(dst_ip->second);

            // Compute path (use load balancing for demo)
            vector<int> path = load_balanced_path(src, dst);

            if (!path.empty()) {
                install_path(src, dst, path, "web_chain");
            }
        }
    }

    vector<int> compute_shortest_path(int src, int dst) {
        // Simplified shortest path (in practice, use Dijkstra)
        return {0, 1, 2};  // Fixed path for demo
    }

    vector<int> compute_load_balanced_path(int src, int dst) {
        // Load-balanced path selection
        vector<vector<int>> candidate_paths = {
            {0, 1, 2},
            {0, 3, 4, 2},
            {0, 5, 6, 2}
        };

        // Select path with least load (simplified)
        return candidate_paths[0];
    }

    void print_network_state() {
        cout << "SDN Network State:" << endl;
        cout << "Switches: " << switches.size() << endl;
        cout << "Service Chains: " << service_chains.size() << endl;

        for (size_t i = 0; i < switches.size(); ++i) {
            cout << "\nSwitch " << i << ":" << endl;
            switches[i]->print_flow_table();
        }
    }
};

// Demonstration of SDN/NFV routing
void demonstrate_sdn_nfv() {
    cout << "Software-Defined Networking (SDN) and Network Function Virtualization (NFV)" << endl;
    cout << "=============================================================================" << endl;

    // Create SDN controller
    SDN_Controller controller;

    // Create switches
    vector<SDN_Switch*> switches;
    for (int i = 0; i < 4; ++i) {
        switches.push_back(new SDN_Switch(i));
        controller.add_switch(switches.back());
    }

    // Create service chains
    ServiceChain web_chain;
    web_chain.name = "web_chain";
    web_chain.vnfs.push_back(make_shared<FirewallVNF>());
    web_chain.vnfs.push_back(make_shared<LoadBalancerVNF>());

    controller.add_service_chain(web_chain);

    cout << "\n=== Installing Paths ===" << endl;

    // Install some paths
    controller.install_path(10, 20, {0, 1, 2}, "web_chain");
    controller.install_path(30, 40, {0, 3, 2});

    cout << "\n=== Network State ===" << endl;
    controller.print_network_state();

    cout << "\n=== Processing Packets ===" << endl;

    // Process some packets
    unordered_map<string, string> packet1 = {
        {"src_ip", "10"}, {"dst_ip", "20"},
        {"src_port", "12345"}, {"dst_port", "80"}
    };

    unordered_map<string, string> packet2 = {
        {"src_ip", "192"}, {"dst_ip", "168"},
        {"src_port", "12345"}, {"dst_port", "23"}  // Blocked port
    };

    switches[0]->process_packet(packet1);
    switches[0]->process_packet(packet2);

    // Clean up
    for (auto sw : switches) {
        delete sw;
    }

    cout << "\nSDN/NFV enables programmable networking with virtualized functions" << endl;
    cout << "Dynamic flow installation and service chaining demonstrated" << endl;
}

int main() {
    demonstrate_sdn_nfv();
    return 0;
}
