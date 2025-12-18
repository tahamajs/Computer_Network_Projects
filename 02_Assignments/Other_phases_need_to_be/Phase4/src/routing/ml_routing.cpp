#include <iostream>
#include <vector>
#include <map>
#include <random>
#include <algorithm>
#include <cmath>
#include <numeric>
#include <unordered_map>
#include <unordered_set>
#include <queue>

using namespace std;

// Machine Learning-Enhanced Routing Implementation
// Combines reinforcement learning with traditional routing

struct NetworkState {
    int current_node;
    int destination;
    vector<double> link_utilizations;  // Current link loads
    vector<double> queue_lengths;      // Queue states
    double time_of_day;               // Temporal patterns
    int traffic_class;                // QoS requirements

    // Convert to feature vector for ML
    vector<double> to_features() const {
        vector<double> features;
        features.push_back(current_node);
        features.push_back(destination);
        features.push_back(time_of_day);
        features.push_back(traffic_class);
        features.insert(features.end(), link_utilizations.begin(), link_utilizations.end());
        features.insert(features.end(), queue_lengths.begin(), queue_lengths.end());
        return features;
    }
};

struct RoutingAction {
    int next_hop;
    double estimated_cost;
    double confidence;  // ML prediction confidence
};

class QLearningRouter {
private:
    int router_id;
    int n_nodes;
    unordered_map<string, double> q_table;  // State-Action -> Q-value
    unordered_map<string, int> visit_count; // For exploration

    // Q-learning parameters
    double alpha = 0.1;   // Learning rate
    double gamma = 0.9;   // Discount factor
    double epsilon = 0.1; // Exploration rate

    mt19937 rng;

public:
    QLearningRouter(int id, int nodes) : router_id(id), n_nodes(nodes) {
        rng.seed(time(nullptr) + router_id);
    }

    string get_state_key(const NetworkState& state) {
        string key = to_string(state.current_node) + "_" +
                    to_string(state.destination) + "_" +
                    to_string(state.traffic_class);
        return key;
    }

    string get_action_key(int next_hop) {
        return to_string(next_hop);
    }

    double get_q_value(const string& state_key, const string& action_key) {
        string key = state_key + "_" + action_key;
        return q_table[key];
    }

    void update_q_value(const string& state_key, const string& action_key,
                       double reward, const string& next_state_key) {
        string current_key = state_key + "_" + action_key;
        double current_q = q_table[current_key];

        // Find best action for next state
        double max_next_q = 0.0;
        for (int next_action = 0; next_action < n_nodes; ++next_action) {
            if (next_action == router_id) continue;
            string next_action_key = to_string(next_action);
            max_next_q = max(max_next_q, q_table[next_state_key + "_" + next_action_key]);
        }

        // Q-learning update
        double new_q = current_q + alpha * (reward + gamma * max_next_q - current_q);
        q_table[current_key] = new_q;

        // Update visit count for exploration
        visit_count[current_key]++;
    }

    RoutingAction select_action(const NetworkState& state) {
        string state_key = get_state_key(state);

        // Epsilon-greedy action selection
        uniform_real_distribution<> dist(0.0, 1.0);
        bool explore = dist(rng) < epsilon;

        vector<pair<double, int>> action_values;

        for (int next_hop = 0; next_hop < n_nodes; ++next_hop) {
            if (next_hop == router_id) continue;

            string action_key = get_action_key(next_hop);
            double q_value = get_q_value(state_key, action_key);
            action_values.push_back({q_value, next_hop});
        }

        int selected_hop;
        double confidence;

        if (explore || action_values.empty()) {
            // Random exploration
            uniform_int_distribution<> hop_dist(0, n_nodes - 2);
            selected_hop = hop_dist(rng);
            if (selected_hop >= router_id) selected_hop++;
            confidence = 0.0;
        } else {
            // Exploit best action
            sort(action_values.rbegin(), action_values.rend());
            selected_hop = action_values[0].second;
            confidence = 1.0 / (1.0 + visit_count[state_key + "_" + get_action_key(selected_hop)]);
        }

        return {selected_hop, 0.0, confidence};  // Cost estimated separately
    }

    void learn_from_experience(const NetworkState& old_state,
                             const RoutingAction& action,
                             double reward,
                             const NetworkState& new_state) {
        string old_state_key = get_state_key(old_state);
        string action_key = get_action_key(action.next_hop);
        string new_state_key = get_state_key(new_state);

        update_q_value(old_state_key, action_key, reward, new_state_key);
    }
};

class TrafficPredictor {
private:
    // Simple exponential smoothing for traffic prediction
    unordered_map<string, double> smoothed_values;
    unordered_map<string, double> trends;
    double alpha = 0.3;  // Smoothing factor

public:
    void update_traffic(const string& link_id, double current_load) {
        double& smoothed = smoothed_values[link_id];
        double& trend = trends[link_id];

        if (smoothed == 0.0) {
            smoothed = current_load;
            trend = 0.0;
        } else {
            double old_smoothed = smoothed;
            smoothed = alpha * current_load + (1 - alpha) * (smoothed + trend);
            trend = alpha * (smoothed - old_smoothed) + (1 - alpha) * trend;
        }
    }

    double predict_load(const string& link_id, int steps_ahead = 1) {
        if (smoothed_values.count(link_id) == 0) return 0.0;

        double prediction = smoothed_values[link_id];
        for (int i = 0; i < steps_ahead; ++i) {
            prediction += trends[link_id];
        }
        return max(0.0, min(1.0, prediction));  // Clamp to [0,1]
    }

    vector<string> get_congested_links(double threshold = 0.8) {
        vector<string> congested;
        for (const auto& pair : smoothed_values) {
            if (pair.second > threshold) {
                congested.push_back(pair.first);
            }
        }
        return congested;
    }
};

class MLRoutingController {
private:
    vector<QLearningRouter*> routers;
    TrafficPredictor predictor;
    int n_nodes;
    unordered_map<string, double> link_loads;

public:
    MLRoutingController(int nodes) : n_nodes(nodes) {
        for (int i = 0; i < nodes; ++i) {
            routers.push_back(new QLearningRouter(i, nodes));
        }
    }

    ~MLRoutingController() {
        for (auto router : routers) {
            delete router;
        }
    }

    void update_link_load(int from, int to, double load) {
        string link_id = to_string(min(from, to)) + "_" + to_string(max(from, to));
        link_loads[link_id] = load;
        predictor.update_traffic(link_id, load);
    }

    RoutingAction get_ml_route(int source, int destination, int traffic_class) {
        NetworkState state;
        state.current_node = source;
        state.destination = destination;
        state.traffic_class = traffic_class;
        state.time_of_day = 0.5;  // Simplified

        // Build state features from current network conditions
        for (const auto& link_pair : link_loads) {
            state.link_utilizations.push_back(link_pair.second);
        }

        return routers[source]->select_action(state);
    }

    void learn_from_outcome(int source, const NetworkState& old_state,
                          const RoutingAction& action, double actual_delay,
                          const NetworkState& new_state) {
        // Calculate reward based on performance
        double reward = 0.0;

        // Negative reward for high delay
        reward -= actual_delay * 0.1;

        // Positive reward for low confidence actions that work well
        if (action.confidence < 0.5 && actual_delay < 50) {
            reward += 1.0;
        }

        // Penalty for using congested links
        string action_link = to_string(min(old_state.current_node, action.next_hop)) + "_" +
                           to_string(max(old_state.current_node, action.next_hop));
        if (link_loads.count(action_link) && link_loads[action_link] > 0.8) {
            reward -= 2.0;
        }

        routers[source]->learn_from_experience(old_state, action, reward, new_state);
    }

    vector<string> predict_congestion() {
        return predictor.get_congested_links(0.7);
    }
};

// Demonstration of ML-enhanced routing
void demonstrate_ml_routing() {
    const int NODES = 6;
    MLRoutingController controller(NODES);

    cout << "Machine Learning-Enhanced Routing Demonstration" << endl;
    cout << "===============================================" << endl;

    // Initialize some link loads
    controller.update_link_load(0, 1, 0.3);
    controller.update_link_load(1, 2, 0.8);  // Congested
    controller.update_link_load(2, 3, 0.2);
    controller.update_link_load(3, 4, 0.9);  // Very congested
    controller.update_link_load(4, 5, 0.1);

    cout << "Network setup with some congested links" << endl;
    auto congested = controller.predict_congestion();
    cout << "Predicted congested links: ";
    for (const auto& link : congested) {
        cout << link << " ";
    }
    cout << endl << endl;

    // Test routing decisions
    cout << "Testing ML routing decisions:" << endl;
    for (int src = 0; src < 3; ++src) {
        auto action = controller.get_ml_route(src, 5, 1);  // Destination 5, traffic class 1
        cout << "Router " << src << " -> " << action.next_hop
             << " (confidence: " << action.confidence << ")" << endl;
    }

    cout << endl << "ML routing adapts to network conditions using reinforcement learning" << endl;
    cout << "Q-learning enables routers to learn optimal paths through experience" << endl;
    cout << "Traffic prediction helps avoid congested links proactively" << endl;
}

int main() {
    demonstrate_ml_routing();
    return 0;
}
