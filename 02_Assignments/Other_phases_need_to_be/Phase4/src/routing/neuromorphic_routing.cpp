#include <iostream>
#include <vector>
#include <map>
#include <unordered_map>
#include <unordered_set>
#include <random>
#include <algorithm>
#include <cmath>
#include <chrono>
#include <memory>

using namespace std;

// Neuromorphic Networking Implementation
// Brain-inspired routing using spiking neural networks

struct Synapse {
    double weight;
    double last_update_time;
    bool is_inhibitory;

    Synapse(double w = 0.5, bool inh = false)
        : weight(w), last_update_time(0.0), is_inhibitory(inh) {}
};

struct SpikingNeuron {
    int neuron_id;
    double membrane_potential;
    double threshold;
    double refractory_period;
    double leak_rate;
    vector<Synapse> synapses;
    chrono::system_clock::time_point last_spike_time;
    vector<double> spike_history;

    SpikingNeuron(int id, double thresh = 1.0, double refract = 2.0, double leak = 0.9)
        : neuron_id(id), membrane_potential(0.0), threshold(thresh),
          refractory_period(refract), leak_rate(leak) {}

    bool is_in_refractory() const {
        if (last_spike_time.time_since_epoch().count() == 0) return false;

        auto now = chrono::system_clock::now();
        auto duration = chrono::duration_cast<chrono::milliseconds>(
            now - last_spike_time).count();

        return duration < refractory_period;
    }

    bool should_spike(double input_current, double current_time) {
        if (is_in_refractory()) {
            membrane_potential *= leak_rate;  // Leak during refractory
            return false;
        }

        membrane_potential += input_current;
        membrane_potential *= leak_rate;  // Natural leak

        if (membrane_potential >= threshold) {
            // Spike!
            membrane_potential = 0.0;
            last_spike_time = chrono::system_clock::now();
            spike_history.push_back(current_time);
            return true;
        }

        return false;
    }

    void update_synapse_weights(double reward, double learning_rate) {
        // Hebbian learning: neurons that fire together wire together
        for (auto& synapse : synapses) {
            // Simplified STDP-like learning
            double delta_w = learning_rate * reward *
                           (synapse.is_inhibitory ? -1.0 : 1.0);
            synapse.weight += delta_w;

            // Bound weights
            synapse.weight = max(0.0, min(1.0, synapse.weight));
        }
    }
};

class NeuromorphicRouter {
private:
    int router_id;
    vector<SpikingNeuron> neurons;
    unordered_map<int, vector<int>> neuron_connectivity;  // destination -> neuron indices
    unordered_map<int, int> destination_to_neuron;  // destination -> primary neuron

    // Learning parameters
    double learning_rate;
    double reward_decay;

    mt19937 rng;

public:
    NeuromorphicRouter(int id, int num_neurons_per_destination = 5)
        : router_id(id), learning_rate(0.01), reward_decay(0.95) {

        rng.seed(chrono::system_clock::now().time_since_epoch().count() + id);

        // Create neurons for different destinations (simplified)
        for (int dest = 0; dest < 10; ++dest) {  // Assume 10 possible destinations
            vector<int> dest_neurons;
            for (int i = 0; i < num_neurons_per_destination; ++i) {
                int neuron_id = neurons.size();
                neurons.emplace_back(neuron_id);
                dest_neurons.push_back(neuron_id);
            }
            neuron_connectivity[dest] = dest_neurons;
            destination_to_neuron[dest] = dest_neurons[0];  // Primary neuron
        }

        // Create synaptic connections between neurons
        initialize_neural_network();
    }

    void initialize_neural_network() {
        // Create a small-world neural network
        uniform_real_distribution<> weight_dist(0.1, 0.9);

        for (size_t i = 0; i < neurons.size(); ++i) {
            // Connect to nearby neurons (local connections)
            int connections_per_neuron = 3;
            for (int c = 0; c < connections_per_neuron; ++c) {
                int target = (i + c + 1) % neurons.size();
                bool inhibitory = (rng() % 10 == 0);  // 10% inhibitory
                double weight = weight_dist(rng);
                neurons[i].synapses.emplace_back(weight, inhibitory);
            }
        }
    }

    int route_packet(int source, int destination, double packet_priority,
                    double current_time) {

        // Encode packet information as neural input
        vector<double> neural_input = encode_packet_input(source, destination,
                                                        packet_priority);

        // Propagate through neural network
        vector<bool> spike_outputs = propagate_neural_signals(neural_input, current_time);

        // Decode routing decision from neural activity
        int next_hop = decode_routing_decision(spike_outputs, destination);

        // Learn from this routing decision
        learn_from_routing(source, destination, next_hop, current_time);

        return next_hop;
    }

    vector<double> encode_packet_input(int source, int destination, double priority) {
        vector<double> input(neurons.size(), 0.0);

        // Encode destination as neural activation pattern
        auto dest_neurons = neuron_connectivity[destination];
        for (int neuron_idx : dest_neurons) {
            input[neuron_idx] = priority;  // Higher priority = stronger input
        }

        // Add some noise to prevent deterministic behavior
        normal_distribution<> noise(0.0, 0.1);
        for (double& val : input) {
            val += noise(rng);
            val = max(0.0, val);  // No negative inputs
        }

        return input;
    }

    vector<bool> propagate_neural_signals(const vector<double>& inputs, double current_time) {
        vector<bool> outputs(neurons.size(), false);

        // Simple synchronous update (in reality, this would be asynchronous)
        for (size_t i = 0; i < neurons.size(); ++i) {
            double total_input = inputs[i];

            // Add inputs from connected neurons that spiked recently
            for (size_t j = 0; j < neurons.size(); ++j) {
                if (!neurons[j].spike_history.empty()) {
                    double last_spike = neurons[j].spike_history.back();
                    if (current_time - last_spike < 10.0) {  // Recent spike
                        // Find synaptic connection
                        if (i < neurons[j].synapses.size()) {
                            double synaptic_input = neurons[j].synapses[i].weight;
                            if (!neurons[j].synapses[i].is_inhibitory) {
                                total_input += synaptic_input;
                            } else {
                                total_input -= synaptic_input;
                            }
                        }
                    }
                }
            }

            outputs[i] = neurons[i].should_spike(total_input, current_time);
        }

        return outputs;
    }

    int decode_routing_decision(const vector<bool>& spike_outputs, int destination) {
        // Find which "path" neurons are most active
        auto dest_neurons = neuron_connectivity[destination];
        double max_activation = 0.0;
        int best_next_hop = destination;  // Default: direct routing

        // Simplified: map neural activity to next hop decisions
        for (int neuron_idx : dest_neurons) {
            if (neuron_idx < (int)spike_outputs.size() && spike_outputs[neuron_idx]) {
                // This neuron spiked - interpret as routing preference
                // In a real system, this would be more sophisticated
                best_next_hop = (neuron_idx + router_id + 1) % 10;  // Pseudo-random mapping
                break;
            }
        }

        return best_next_hop;
    }

    void learn_from_routing(int source, int destination, int next_hop, double current_time) {
        // Calculate reward based on routing success (simplified)
        double reward = 0.0;

        // Reward for choosing different paths (exploration)
        if (next_hop != destination) {
            reward += 0.1;
        }

        // Reward for recent spiking activity (neural engagement)
        for (const auto& neuron : neurons) {
            if (!neuron.spike_history.empty()) {
                double last_spike = neuron.spike_history.back();
                if (current_time - last_spike < 5.0) {
                    reward += 0.05;
                }
            }
        }

        // Apply learning to all neurons
        for (auto& neuron : neurons) {
            neuron.update_synapse_weights(reward * learning_rate, learning_rate);
        }
    }

    void print_neural_state() const {
        cout << "Neuromorphic Router " << router_id << " Neural State:" << endl;
        cout << "Total neurons: " << neurons.size() << endl;

        int spiking_neurons = 0;
        for (const auto& neuron : neurons) {
            if (!neuron.spike_history.empty()) {
                double last_spike = neuron.spike_history.back();
                auto now = chrono::system_clock::now();
                double time_since_spike = chrono::duration_cast<chrono::milliseconds>(
                    now - chrono::system_clock::time_point(
                        chrono::milliseconds((long long)(last_spike * 1000)))).count() / 1000.0;

                if (time_since_spike < 10.0) {
                    spiking_neurons++;
                }
            }
        }

        cout << "Recently active neurons: " << spiking_neurons << endl;
        cout << "Average membrane potential: ";

        double avg_potential = 0.0;
        for (const auto& neuron : neurons) {
            avg_potential += neuron.membrane_potential;
        }
        avg_potential /= neurons.size();

        cout << avg_potential << endl;
    }
};

// Demonstration of neuromorphic routing
void demonstrate_neuromorphic_routing() {
    cout << "Neuromorphic Networking Demonstration" << endl;
    cout << "=====================================" << endl;

    // Create a neuromorphic router
    NeuromorphicRouter router(0);

    cout << "Training phase - routing various packets..." << endl;

    // Train the neural network with different routing scenarios
    for (int epoch = 0; epoch < 10; ++epoch) {
        cout << "Epoch " << epoch + 1 << ": ";

        for (int packet = 0; packet < 20; ++packet) {
            int source = 0;
            int destination = rand() % 10;
            double priority = (rand() % 100) / 100.0;
            double current_time = epoch * 100.0 + packet * 5.0;

            int next_hop = router.route_packet(source, destination, priority, current_time);

            if (packet < 5) {  // Print first few decisions
                cout << destination << "->" << next_hop << " ";
            }
        }
        cout << endl;
    }

    cout << endl << "Final neural state:" << endl;
    router.print_neural_state();

    cout << endl << "Neuromorphic routing enables brain-inspired adaptive decision making" << endl;
    cout << "Neural plasticity allows learning from network conditions" << endl;
    cout << "Spiking behavior provides temporal processing capabilities" << endl;
}

int main() {
    srand(time(nullptr));
    demonstrate_neuromorphic_routing();
    return 0;
}
