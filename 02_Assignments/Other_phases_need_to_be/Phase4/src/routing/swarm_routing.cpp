#include <iostream>
#include <vector>
#include <map>
#include <unordered_map>
#include <unordered_set>
#include <random>
#include <algorithm>
#include <cmath>
#include <limits>
#include <chrono>
#include <memory>
#include <iomanip>

using namespace std;

// Swarm Intelligence Routing Implementation
// Ant Colony Optimization (ACO) and Particle Swarm Optimization (PSO) for routing

// Ant Colony Optimization Router
class AntColonyRouter {
private:
    int router_id;
    int network_size;
    vector<vector<double>> pheromone_matrix;     // Pheromone trails between nodes
    vector<vector<double>> heuristic_matrix;     // Heuristic desirability
    vector<vector<double>> distance_matrix;      // Actual distances/costs

    // ACO parameters
    double alpha;           // Pheromone importance
    double beta;            // Heuristic importance
    double evaporation_rate;// Pheromone evaporation
    double Q;              // Pheromone deposit factor
    int num_ants;          // Number of ants per iteration

    mt19937 rng;

public:
    AntColonyRouter(int id, int size, double a = 1.0, double b = 2.0,
                   double evaporation = 0.1, double q = 100.0, int ants = 10)
        : router_id(id), network_size(size), alpha(a), beta(b),
          evaporation_rate(evaporation), Q(q), num_ants(ants) {

        rng.seed(chrono::system_clock::now().time_since_epoch().count() + id);

        // Initialize matrices
        pheromone_matrix.assign(network_size, vector<double>(network_size, 1.0));
        heuristic_matrix.assign(network_size, vector<double>(network_size, 0.0));
        distance_matrix.assign(network_size, vector<double>(network_size, 1.0));

        // Set diagonal to 0 (no self-loops)
        for (int i = 0; i < network_size; ++i) {
            pheromone_matrix[i][i] = 0.0;
            heuristic_matrix[i][i] = 0.0;
            distance_matrix[i][i] = 0.0;
        }

        initialize_heuristics();
    }

    void initialize_heuristics() {
        for (int i = 0; i < network_size; ++i) {
            for (int j = 0; j < network_size; ++j) {
                if (i != j) {
                    // Heuristic based on distance (closer = more desirable)
                    heuristic_matrix[i][j] = 1.0 / distance_matrix[i][j];
                }
            }
        }
    }

    void update_distance(int from, int to, double distance) {
        distance_matrix[from][to] = distance;
        distance_matrix[to][from] = distance;  // Assume undirected

        // Update heuristic
        if (distance > 0) {
            heuristic_matrix[from][to] = 1.0 / distance;
            heuristic_matrix[to][from] = 1.0 / distance;
        }
    }

    vector<int> find_path_aco(int source, int destination, int max_iterations = 50) {
        vector<int> best_path;
        double best_cost = numeric_limits<double>::max();

        for (int iteration = 0; iteration < max_iterations; ++iteration) {
            // Send ants to explore paths
            vector<pair<vector<int>, double>> ant_paths;

            for (int ant = 0; ant < num_ants; ++ant) {
                auto path_result = send_ant(source, destination);
                ant_paths.push_back(path_result);

                // Update best path
                if (path_result.second < best_cost) {
                    best_cost = path_result.second;
                    best_path = path_result.first;
                }
            }

            // Update pheromone trails based on ant paths
            update_pheromone_trails(ant_paths, best_cost);

            // Evaporate pheromone
            evaporate_pheromone();
        }

        return best_path;
    }

    pair<vector<int>, double> send_ant(int source, int destination) {
        vector<int> path = {source};
        unordered_set<int> visited = {source};
        double total_cost = 0.0;

        int current = source;

        while (current != destination) {
            vector<pair<int, double>> candidates;

            // Calculate probabilities for unvisited neighbors
            for (int next = 0; next < network_size; ++next) {
                if (visited.find(next) == visited.end() && distance_matrix[current][next] > 0) {
                    double pheromone = pheromone_matrix[current][next];
                    double heuristic = heuristic_matrix[current][next];
                    double probability = pow(pheromone, alpha) * pow(heuristic, beta);
                    candidates.push_back({next, probability});
                }
            }

            if (candidates.empty()) {
                // Dead end - return invalid path
                return {{}, numeric_limits<double>::max()};
            }

            // Select next node probabilistically
            int next_node = select_next_node_probabilistically(candidates);
            path.push_back(next_node);
            visited.insert(next_node);
            total_cost += distance_matrix[current][next_node];
            current = next_node;
        }

        return {path, total_cost};
    }

    int select_next_node_probabilistically(const vector<pair<int, double>>& candidates) {
        // Roulette wheel selection
        double total_probability = 0.0;
        for (const auto& candidate : candidates) {
            total_probability += candidate.second;
        }

        uniform_real_distribution<> dist(0.0, total_probability);
        double random_value = dist(rng);

        double cumulative = 0.0;
        for (const auto& candidate : candidates) {
            cumulative += candidate.second;
            if (random_value <= cumulative) {
                return candidate.first;
            }
        }

        return candidates.back().first;  // Fallback
    }

    void update_pheromone_trails(const vector<pair<vector<int>, double>>& ant_paths,
                               double best_cost) {
        for (const auto& ant_path : ant_paths) {
            const vector<int>& path = ant_path.first;
            double path_cost = ant_path.second;

            if (path.empty()) continue;

            // Calculate pheromone deposit
            double pheromone_deposit = Q / path_cost;

            // Deposit pheromone on all edges of the path
            for (size_t i = 0; i < path.size() - 1; ++i) {
                int from = path[i];
                int to = path[i + 1];
                pheromone_matrix[from][to] += pheromone_deposit;
                pheromone_matrix[to][from] += pheromone_deposit;  // Undirected
            }
        }
    }

    void evaporate_pheromone() {
        for (int i = 0; i < network_size; ++i) {
            for (int j = 0; j < network_size; ++j) {
                if (i != j) {
                    pheromone_matrix[i][j] *= (1.0 - evaporation_rate);
                    // Ensure minimum pheromone level
                    pheromone_matrix[i][j] = max(pheromone_matrix[i][j], 0.1);
                }
            }
        }
    }

    void print_pheromone_matrix() const {
        cout << "Pheromone Matrix for Router " << router_id << ":" << endl;
        cout << "   ";
        for (int i = 0; i < network_size; ++i) {
            cout << setw(6) << i;
        }
        cout << endl;

        for (int i = 0; i < network_size; ++i) {
            cout << setw(2) << i << " ";
            for (int j = 0; j < network_size; ++j) {
                cout << fixed << setprecision(2) << setw(6) << pheromone_matrix[i][j];
            }
            cout << endl;
        }
    }
};

// Particle Swarm Optimization Router
struct Particle {
    vector<double> position;      // Network configuration parameters
    vector<double> velocity;      // Change velocity
    vector<double> best_position; // Personal best
    double fitness;               // Current fitness
    double best_fitness;          // Personal best fitness

    Particle(int dimensions) {
        position.resize(dimensions);
        velocity.resize(dimensions);
        best_position.resize(dimensions);
        fitness = numeric_limits<double>::max();
        best_fitness = numeric_limits<double>::max();
    }
};

class ParticleSwarmRouter {
private:
    vector<Particle> swarm;
    int num_particles;
    int dimensions;
    int max_iterations;

    // PSO parameters
    double w;    // Inertia weight
    double c1;   // Cognitive coefficient
    double c2;   // Social coefficient

    vector<double> global_best_position;
    double global_best_fitness;

    mt19937 rng;

public:
    ParticleSwarmRouter(int particles = 20, int dims = 10, int max_iter = 100)
        : num_particles(particles), dimensions(dims), max_iterations(max_iter),
          w(0.7), c1(1.4), c2(1.4), global_best_fitness(numeric_limits<double>::max()) {

        rng.seed(chrono::system_clock::now().time_since_epoch().count());

        global_best_position.resize(dimensions);

        // Initialize swarm
        swarm.reserve(num_particles);
        for (int i = 0; i < num_particles; ++i) {
            swarm.emplace_back(dimensions);
            initialize_particle(swarm.back());
        }
    }

    void initialize_particle(Particle& particle) {
        uniform_real_distribution<> pos_dist(0.0, 1.0);
        uniform_real_distribution<> vel_dist(-0.1, 0.1);

        for (int d = 0; d < dimensions; ++d) {
            particle.position[d] = pos_dist(rng);
            particle.velocity[d] = vel_dist(rng);
            particle.best_position[d] = particle.position[d];
        }
    }

    double evaluate_fitness(const vector<double>& position) {
        // Example fitness function: minimize sum of squares
        // In real routing, this would evaluate network performance
        double fitness = 0.0;
        for (double val : position) {
            fitness += val * val;
        }
        return fitness;
    }

    void optimize(int max_iter = 100) {
        for (int iteration = 0; iteration < max_iter; ++iteration) {
            for (auto& particle : swarm) {
                // Evaluate fitness
                particle.fitness = evaluate_fitness(particle.position);

                // Update personal best
                if (particle.fitness < particle.best_fitness) {
                    particle.best_fitness = particle.fitness;
                    particle.best_position = particle.position;

                    // Update global best
                    if (particle.fitness < global_best_fitness) {
                        global_best_fitness = particle.fitness;
                        global_best_position = particle.position;
                    }
                }

                // Update velocity and position
                update_particle(particle);
            }

            if (iteration % 10 == 0) {
                cout << "Iteration " << iteration
                     << ", Global Best Fitness: " << global_best_fitness << endl;
            }
        }
    }

    void update_particle(Particle& particle) {
        uniform_real_distribution<> rand_dist(0.0, 1.0);

        for (int d = 0; d < dimensions; ++d) {
            double r1 = rand_dist(rng);
            double r2 = rand_dist(rng);

            // PSO velocity update
            double cognitive = c1 * r1 * (particle.best_position[d] - particle.position[d]);
            double social = c2 * r2 * (global_best_position[d] - particle.position[d]);

            particle.velocity[d] = w * particle.velocity[d] + cognitive + social;

            // Update position
            particle.position[d] += particle.velocity[d];

            // Clamp to bounds [0, 1]
            particle.position[d] = max(0.0, min(1.0, particle.position[d]));
        }
    }

    vector<double> get_optimal_configuration() const {
        return global_best_position;
    }

    void print_swarm_status() const {
        cout << "Particle Swarm Status:" << endl;
        cout << "Particles: " << num_particles << endl;
        cout << "Dimensions: " << dimensions << endl;
        cout << "Global Best Fitness: " << global_best_fitness << endl;
        cout << "Global Best Position: [";
        for (size_t i = 0; i < global_best_position.size(); ++i) {
            cout << fixed << setprecision(3) << global_best_position[i];
            if (i < global_best_position.size() - 1) cout << ", ";
        }
        cout << "]" << endl;
    }
};

// Demonstration of swarm intelligence routing
void demonstrate_swarm_routing() {
    cout << "Swarm Intelligence Routing Demonstration" << endl;
    cout << "========================================" << endl;

    // Demonstrate Ant Colony Optimization
    cout << "1. Ant Colony Optimization (ACO):" << endl;
    AntColonyRouter aco_router(0, 6);  // 6-node network

    // Set up some distances
    aco_router.update_distance(0, 1, 2.0);
    aco_router.update_distance(0, 2, 4.0);
    aco_router.update_distance(1, 2, 1.0);
    aco_router.update_distance(1, 3, 3.0);
    aco_router.update_distance(2, 3, 2.0);
    aco_router.update_distance(2, 4, 5.0);
    aco_router.update_distance(3, 4, 1.0);
    aco_router.update_distance(3, 5, 4.0);
    aco_router.update_distance(4, 5, 2.0);

    cout << "Finding path from 0 to 5 using ACO..." << endl;
    auto aco_path = aco_router.find_path_aco(0, 5, 20);

    cout << "ACO Path: ";
    for (int node : aco_path) {
        cout << node << " ";
    }
    cout << endl;

    cout << "ACO Pheromone Matrix:" << endl;
    aco_router.print_pheromone_matrix();

    cout << endl;

    // Demonstrate Particle Swarm Optimization
    cout << "2. Particle Swarm Optimization (PSO):" << endl;
    ParticleSwarmRouter pso_router(20, 5, 50);  // 20 particles, 5 dimensions, 50 iterations

    cout << "Optimizing network configuration using PSO..." << endl;
    pso_router.optimize(50);

    pso_router.print_swarm_status();

    cout << endl;
    cout << "Swarm intelligence enables collective optimization through:" << endl;
    cout << "• Ant Colony: Pheromone-based path finding" << endl;
    cout << "• Particle Swarm: Population-based parameter optimization" << endl;
    cout << "• Emergent behavior from simple agent interactions" << endl;
}

int main() {
    demonstrate_swarm_routing();
    return 0;
}
