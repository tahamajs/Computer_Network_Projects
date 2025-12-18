#include <iostream>
#include <vector>
#include <string>
#include <chrono>
#include <unordered_map>
#include <unordered_set>
#include <algorithm>
#include <random>
#include <sstream>
#include <iomanip>

using namespace std;

// Blockchain-Based Routing Implementation
// Implements distributed consensus for routing decisions

struct RouteUpdate {
    int source_router;
    int destination;
    int new_cost;
    chrono::system_clock::time_point timestamp;
    string transaction_id;

    string to_string() const {
        stringstream ss;
        ss << source_router << ":" << destination << ":" << new_cost << ":"
           << chrono::duration_cast<chrono::milliseconds>(
               timestamp.time_since_epoch()).count();
        return ss.str();
    }
};

struct RouteBlock {
    int block_number;
    chrono::system_clock::time_point timestamp;
    vector<RouteUpdate> transactions;
    string previous_hash;
    string hash;
    int nonce;
    vector<int> validator_votes;  // Router IDs that validated this block
    bool confirmed;

    RouteBlock(int num, const string& prev_hash)
        : block_number(num), previous_hash(prev_hash), nonce(0), confirmed(false) {
        timestamp = chrono::system_clock::now();
    }

    string calculate_hash() const {
        stringstream ss;
        ss << block_number << previous_hash << nonce;
        for (const auto& tx : transactions) {
            ss << tx.to_string();
        }
        ss << chrono::duration_cast<chrono::milliseconds>(
             timestamp.time_since_epoch()).count();

        // Simple hash simulation (in real blockchain, use SHA-256)
        std::hash<std::string> hasher;
        return to_string(hasher(ss.str()));
    }

    void mine_block(int difficulty = 2) {
        string target(difficulty, '0');

        while (hash.substr(0, difficulty) != target) {
            nonce++;
            hash = calculate_hash();
        }
    }
};

class BlockchainRouter {
private:
    int router_id;
    vector<RouteBlock> blockchain;
    unordered_map<string, RouteUpdate> pending_transactions;
    unordered_map<int, int> routing_table;  // dest -> cost
    unordered_set<string> processed_tx_ids;

    // Consensus parameters
    int total_validators;
    int required_votes;  // Typically 2f+1 for Byzantine fault tolerance

    mt19937 rng;

public:
    BlockchainRouter(int id, int total_validators)
        : router_id(id), total_validators(total_validators),
          required_votes((total_validators * 2) / 3 + 1) {

        rng.seed(chrono::system_clock::now().time_since_epoch().count() + id);

        // Genesis block
        RouteBlock genesis(0, "0");
        genesis.confirmed = true;
        blockchain.push_back(genesis);
    }

    void propose_route_update(int destination, int new_cost) {
        RouteUpdate update;
        update.source_router = router_id;
        update.destination = destination;
        update.new_cost = new_cost;
        update.timestamp = chrono::system_clock::now();

        // Generate transaction ID
        stringstream ss;
        ss << router_id << "_" << destination << "_" <<
              chrono::duration_cast<chrono::milliseconds>(
                  update.timestamp.time_since_epoch()).count();
        update.transaction_id = ss.str();

        pending_transactions[update.transaction_id] = update;

        cout << "Router " << router_id << " proposed route update: "
             << destination << " -> " << new_cost << endl;

        // Start consensus process
        broadcast_transaction(update);
    }

    void broadcast_transaction(const RouteUpdate& update) {
        // In real implementation, broadcast to all validators
        cout << "Broadcasting transaction " << update.transaction_id << endl;
    }

    void receive_transaction(const RouteUpdate& update, int sender) {
        if (processed_tx_ids.count(update.transaction_id)) {
            return;  // Already processed
        }

        processed_tx_ids.insert(update.transaction_id);
        pending_transactions[update.transaction_id] = update;

        cout << "Router " << router_id << " received transaction from "
             << sender << ": " << update.destination << " -> " << update.new_cost << endl;

        // Validate and vote
        validate_transaction(update);
    }

    void validate_transaction(const RouteUpdate& update) {
        // Simple validation: check if cost is reasonable
        if (update.new_cost < 0 || update.new_cost > 1000) {
            cout << "Transaction validation failed: unreasonable cost" << endl;
            return;
        }

        // In real implementation, more sophisticated validation
        // - Check against current routing table
        // - Verify source router authority
        // - Check for route loops

        cout << "Transaction validated, broadcasting vote" << endl;
        broadcast_vote(update.transaction_id, true);
    }

    void broadcast_vote(const string& tx_id, bool approve) {
        // Broadcast vote to other validators
        cout << "Router " << router_id << " votes " << (approve ? "YES" : "NO")
             << " on transaction " << tx_id << endl;
    }

    void receive_vote(const string& tx_id, int voter, bool approve) {
        if (!pending_transactions.count(tx_id)) {
            return;  // Transaction not known
        }

        if (!approve) {
            cout << "Vote rejected for transaction " << tx_id << endl;
            return;
        }

        // Count votes (simplified - in real system, track per transaction)
        static unordered_map<string, vector<int>> vote_counts;

        if (vote_counts[tx_id].size() < required_votes) {
            vote_counts[tx_id].push_back(voter);

            if (vote_counts[tx_id].size() >= required_votes) {
                // Consensus reached - create block
                create_block(tx_id);
            }
        }
    }

    void create_block(const string& tx_id) {
        const RouteUpdate& update = pending_transactions[tx_id];

        // Create new block
        int block_num = blockchain.size();
        string prev_hash = blockchain.back().hash;

        RouteBlock new_block(block_num, prev_hash);
        new_block.transactions.push_back(update);

        // Mine the block (simplified)
        new_block.mine_block(1);  // Easy difficulty for demo
        new_block.confirmed = true;

        blockchain.push_back(new_block);

        // Update routing table
        routing_table[update.destination] = update.new_cost;

        // Clean up
        pending_transactions.erase(tx_id);

        cout << "Block " << block_num << " created and confirmed!" << endl;
        cout << "Routing table updated: " << update.destination
             << " -> " << update.new_cost << endl;
    }

    void print_routing_table() const {
        cout << "Router " << router_id << " Routing Table:" << endl;
        for (const auto& entry : routing_table) {
            cout << "  " << entry.first << " -> " << entry.second << endl;
        }
    }

    void print_blockchain() const {
        cout << "Blockchain for Router " << router_id << ":" << endl;
        for (size_t i = 0; i < blockchain.size(); ++i) {
            const auto& block = blockchain[i];
            cout << "Block " << i << ": " << block.hash.substr(0, 16) << "..."
                 << " (" << block.transactions.size() << " tx)" << endl;
        }
    }

    // Public method for demonstration (access pending transactions)
    const unordered_map<string, RouteUpdate>& get_pending_transactions() const {
        return pending_transactions;
    }
};

// Demonstration of blockchain-based routing
void demonstrate_blockchain_routing() {
    const int TOTAL_ROUTERS = 4;
    const int REQUIRED_VOTES = 3;  // Simple majority for demo

    cout << "Blockchain-Based Routing Consensus Demonstration" << endl;
    cout << "=================================================" << endl;

    // Create routers
    vector<BlockchainRouter*> routers;
    for (int i = 0; i < TOTAL_ROUTERS; ++i) {
        routers.push_back(new BlockchainRouter(i, TOTAL_ROUTERS));
    }

    cout << "Network setup: " << TOTAL_ROUTERS << " routers" << endl;
    cout << "Required votes for consensus: " << REQUIRED_VOTES << endl;
    cout << endl;

    // Router 0 proposes a route update
    cout << "=== Route Update Proposal ===" << endl;
    routers[0]->propose_route_update(3, 25);

    // Simulate consensus process
    cout << "\n=== Consensus Process ===" << endl;

    // All routers receive and validate the transaction
    auto& pending = routers[0]->get_pending_transactions();
    RouteUpdate tx = pending.begin()->second;

    for (int i = 1; i < TOTAL_ROUTERS; ++i) {
        routers[i]->receive_transaction(tx, 0);
    }

    // Simulate voting (all approve for demo)
    auto& pending_txs = routers[0]->get_pending_transactions();
    for (const auto& tx_pair : pending_txs) {
        string tx_id = tx_pair.first;
        for (int voter = 1; voter < TOTAL_ROUTERS; ++voter) {
            routers[0]->receive_vote(tx_id, voter, true);
        }
    }

    cout << "\n=== Final State ===" << endl;
    routers[0]->print_routing_table();
    cout << endl;
    routers[0]->print_blockchain();

    // Clean up
    for (auto router : routers) {
        delete router;
    }

    cout << "\nBlockchain routing provides immutable, consensus-based route updates" << endl;
    cout << "Each route change is recorded in the distributed ledger" << endl;
    cout << "Byzantine fault tolerance through validator consensus" << endl;
}

int main() {
    demonstrate_blockchain_routing();
    return 0;
}
