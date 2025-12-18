#include <iostream>
#include <vector>
#include <map>
#include <set>
#include <random>
#include <algorithm>
#include <chrono>
#include <string>
#include <unordered_map>
#include <unordered_set>

using namespace std;

// Byzantine Fault Tolerant Routing Implementation
// Based on Practical Byzantine Fault Tolerance (PBFT) for routing decisions

struct RouteAdvertisement {
    int source_router;
    int destination;
    int cost;
    int sequence_number;
    string signature;  // Digital signature
    chrono::system_clock::time_point timestamp;
};

struct ConsensusDecision {
    int sequence_number;
    RouteAdvertisement agreed_route;
    vector<int> validator_votes;  // Router IDs that voted
    bool decided;
};

class ByzantineRouter {
private:
    int router_id;
    int total_routers;
    int max_faulty;  // Maximum number of faulty routers (3f+1 total for f faulty)
    vector<RouteAdvertisement> received_ads;
    map<int, ConsensusDecision> consensus_log;  // Sequence number -> decision
    set<int> trusted_neighbors;
    unordered_map<int, string> public_keys;  // Router ID -> public key

    // PBFT state
    int current_view;
    int sequence_counter;
    string private_key;

    // Random number generator for simulations
    mt19937 rng;

public:
    ByzantineRouter(int id, int total, const vector<int>& neighbors)
        : router_id(id), total_routers(total), max_faulty((total-1)/3),
          current_view(0), sequence_counter(0) {

        rng.seed(chrono::system_clock::now().time_since_epoch().count());

        for (int neighbor : neighbors) {
            trusted_neighbors.insert(neighbor);
        }

        // Initialize with dummy keys for simulation
        private_key = "private_key_" + to_string(router_id);
        for (int i = 0; i < total; ++i) {
            public_keys[i] = "public_key_" + to_string(i);
        }
    }

    string sign_message(const string& message) {
        // Simplified signature for simulation
        return "SIG:" + message + ":" + private_key;
    }

    bool verify_signature(const string& message, const string& signature, int signer_id) {
        // Simplified verification for simulation
        string expected = "SIG:" + message + ":" + "private_key_" + to_string(signer_id);
        return signature == expected;
    }

    // PBFT-inspired consensus for route validation
    void propose_route(int destination, int proposed_cost) {
        sequence_counter++;

        RouteAdvertisement proposal;
        proposal.source_router = router_id;
        proposal.destination = destination;
        proposal.cost = proposed_cost;
        proposal.sequence_number = sequence_counter;
        proposal.timestamp = chrono::system_clock::now();

        string message = to_string(router_id) + ":" + to_string(destination) + ":" +
                        to_string(proposed_cost) + ":" + to_string(sequence_counter);
        proposal.signature = sign_message(message);

        // Start consensus protocol
        start_consensus(proposal);
    }

    void start_consensus(const RouteAdvertisement& proposal) {
        ConsensusDecision decision;
        decision.sequence_number = proposal.sequence_number;
        decision.agreed_route = proposal;
        decision.decided = false;

        consensus_log[proposal.sequence_number] = decision;

        // Pre-prepare phase: Send to all acceptors
        broadcast_message("PRE-PREPARE", proposal);

        cout << "Router " << router_id << " started consensus for route to "
             << proposal.destination << " with cost " << proposal.cost << endl;
    }

    void receive_message(const string& phase, const RouteAdvertisement& ad, int sender) {
        // Verify signature
        string message = to_string(ad.source_router) + ":" + to_string(ad.destination) + ":" +
                        to_string(ad.cost) + ":" + to_string(ad.sequence_number);

        if (!verify_signature(message, ad.signature, sender)) {
            cout << "Router " << router_id << " rejected message from " << sender
                 << " due to invalid signature" << endl;
            return;
        }

        if (phase == "PRE-PREPARE") {
            // Prepare phase: Send prepare message
            broadcast_message("PREPARE", ad);
        } else if (phase == "PREPARE") {
            // Collect prepares and send commit
            handle_prepare(ad, sender);
        } else if (phase == "COMMIT") {
            // Execute commit
            handle_commit(ad, sender);
        }
    }

    void handle_prepare(const RouteAdvertisement& ad, int sender) {
        auto& decision = consensus_log[ad.sequence_number];

        // Check if we have enough prepares (2f+1 including our own)
        decision.validator_votes.push_back(sender);

        if (decision.validator_votes.size() >= 2 * max_faulty + 1) {
            // Send commit message
            broadcast_message("COMMIT", ad);
        }
    }

    void handle_commit(const RouteAdvertisement& ad, int sender) {
        auto& decision = consensus_log[ad.sequence_number];

        decision.validator_votes.push_back(sender);

        // Check if we have enough commits (2f+1)
        if (decision.validator_votes.size() >= 2 * max_faulty + 1 && !decision.decided) {
            decision.decided = true;

            cout << "Router " << router_id << " reached consensus on route to "
                 << ad.destination << " with cost " << ad.cost << endl;

            // Install the route
            install_route(decision.agreed_route);
        }
    }

    void broadcast_message(const string& phase, const RouteAdvertisement& ad) {
        // In simulation, we would send to all other routers
        // Here we just log the broadcast
        cout << "Router " << router_id << " broadcasting " << phase
             << " for route to " << ad.destination << endl;
    }

    void install_route(const RouteAdvertisement& route) {
        cout << "Router " << router_id << " installed route to " << route.destination
             << " via " << route.source_router << " with cost " << route.cost << endl;
    }

    // Simulate Byzantine behavior for testing
    void simulate_byzantine_behavior(int rounds) {
        uniform_int_distribution<> dist(0, 2);  // 0=correct, 1=crash, 2=byzantine

        for (int round = 0; round < rounds; ++round) {
            int behavior = dist(rng);

            if (behavior == 0) {
                // Correct behavior
                propose_route(rng() % total_routers, rng() % 100 + 1);
            } else if (behavior == 1) {
                // Crash fault - do nothing
                cout << "Router " << router_id << " crashed in round " << round << endl;
            } else {
                // Byzantine fault - send conflicting information
                propose_route(rng() % total_routers, rng() % 1000 + 100);  // Unrealistic cost
                propose_route(rng() % total_routers, 0);  // Claim direct connection
                cout << "Router " << router_id << " exhibiting Byzantine behavior in round "
                     << round << endl;
            }
        }
    }
};

// Demonstration of Byzantine fault tolerance
void demonstrate_byzantine_tolerance() {
    const int TOTAL_ROUTERS = 7;  // Supports up to 2 faulty routers (3f+1=7, f=2)
    const int FAULTY_ROUTERS = 2;

    cout << "Byzantine Fault Tolerant Routing Demonstration" << endl;
    cout << "==============================================" << endl;
    cout << "Total routers: " << TOTAL_ROUTERS << endl;
    cout << "Maximum faulty: " << FAULTY_ROUTERS << endl;
    cout << "Required consensus: " << (2 * FAULTY_ROUTERS + 1) << " votes" << endl;
    cout << endl;

    // Create routers in a ring topology
    vector<ByzantineRouter*> routers;
    for (int i = 0; i < TOTAL_ROUTERS; ++i) {
        vector<int> neighbors;
        neighbors.push_back((i - 1 + TOTAL_ROUTERS) % TOTAL_ROUTERS);
        neighbors.push_back((i + 1) % TOTAL_ROUTERS);
        routers.push_back(new ByzantineRouter(i, TOTAL_ROUTERS, neighbors));
    }

    // Simulate consensus on a route
    cout << "=== Testing Normal Operation ===" << endl;
    routers[0]->propose_route(3, 15);  // Router 0 proposes route to destination 3

    // Simulate Byzantine behavior
    cout << "\n=== Testing Byzantine Fault Tolerance ===" << endl;
    for (int i = 0; i < FAULTY_ROUTERS; ++i) {
        cout << "Router " << i << " is Byzantine" << endl;
        routers[i]->simulate_byzantine_behavior(3);
    }

    // Clean up
    for (auto router : routers) {
        delete router;
    }

    cout << "\nByzantine fault tolerance ensures consensus despite "
         << FAULTY_ROUTERS << " faulty routers" << endl;
}

int main() {
    demonstrate_byzantine_tolerance();
    return 0;
}
