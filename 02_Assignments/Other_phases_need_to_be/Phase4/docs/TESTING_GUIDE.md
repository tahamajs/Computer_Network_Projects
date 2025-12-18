# Phase4 Testing and Validation Guide

## 🎯 Testing Overview

This guide provides comprehensive testing strategies for validating the Phase4 advanced networking implementations. Proper testing ensures correctness, performance, and reliability of your routing protocols.

## 🧪 Testing Framework

### Unit Testing Structure

```
tests/
├── unit/                    # Individual component tests
│   ├── test_dv_router.cpp
│   ├── test_ls_router.cpp
│   ├── test_crypto.cpp
│   └── test_ml_agent.cpp
├── integration/            # Component interaction tests
│   ├── test_network_convergence.cpp
│   ├── test_security_handshake.cpp
│   └── test_ml_adaptation.cpp
├── performance/            # Performance benchmark tests
│   ├── benchmark_convergence.cpp
│   ├── benchmark_crypto.cpp
│   └── benchmark_ml.cpp
└── system/                 # End-to-end system tests
    ├── test_full_network.cpp
    └── test_fault_tolerance.cpp
```

### Test Organization Principles

#### 1. Test Isolation

```cpp
class TestCase {
public:
    void setUp() {
        // Initialize test environment
        network = create_test_topology();
        routers = create_test_routers();
    }

    void tearDown() {
        // Clean up resources
        destroy_network();
    }

    void run_test() {
        // Execute test logic
        // Assert expected behavior
    }
};
```

#### 2. Test Data Management

```cpp
class TestDataManager {
public:
    static NetworkTopology create_ring_topology(int nodes) {
        NetworkTopology topo;
        for (int i = 0; i < nodes; ++i) {
            topo.add_link(i, (i + 1) % nodes, 1);
        }
        return topo;
    }

    static NetworkTopology create_mesh_topology(int nodes) {
        NetworkTopology topo;
        for (int i = 0; i < nodes; ++i) {
            for (int j = i + 1; j < nodes; ++j) {
                topo.add_link(i, j, rand() % 10 + 1);
            }
        }
        return topo;
    }
};
```

## 🔍 Unit Testing

### Distance Vector Router Tests

#### Basic Functionality Tests

```cpp
void test_dv_initialization() {
    DistanceVectorRouter router(0, 5);
    router.add_neighbor(1, 2);
    router.add_neighbor(2, 4);

    // Test initial routing table
    assert(router.get_route(0).cost == 0);  // Self route
    assert(router.get_route(1).cost == 2);  // Direct neighbor
    assert(router.get_route(2).cost == 4);  // Direct neighbor
    assert(router.get_route(3).cost == INF); // Unreachable
}

void test_dv_update_processing() {
    DistanceVectorRouter router(0, 3);
    router.add_neighbor(1, 1);

    // Simulate update from neighbor
    std::vector<int> neighbor_vector = {INF, 0, 2};  // From router 1
    router.receive_update(1, neighbor_vector);

    // Check updated routes
    assert(router.get_route(2).cost == 3);  // 1 + 2 via neighbor 1
    assert(router.get_route(2).next_hop == 1);
}
```

#### Convergence Tests

```cpp
void test_dv_convergence() {
    // Create ring topology: 0-1-2-0
    auto network = TestDataManager::create_ring_topology(3);

    std::vector<DistanceVectorRouter*> routers;
    for (int i = 0; i < 3; ++i) {
        routers.push_back(new DistanceVectorRouter(i, 3));
    }

    // Connect routers
    routers[0]->add_neighbor(1, 1);
    routers[0]->add_neighbor(2, 1);
    routers[1]->add_neighbor(0, 1);
    routers[1]->add_neighbor(2, 1);
    routers[2]->add_neighbor(0, 1);
    routers[2]->add_neighbor(1, 1);

    // Run convergence
    int max_iterations = 50;
    bool converged = false;

    for (int iter = 0; iter < max_iterations; ++iter) {
        bool changed = false;

        // Exchange routing updates
        for (auto router : routers) {
            router->send_updates();
        }

        // Process updates
        for (auto router : routers) {
            if (router->process_pending_updates()) {
                changed = true;
            }
        }

        if (!changed) {
            converged = true;
            std::cout << "Converged after " << iter << " iterations" << std::endl;
            break;
        }
    }

    assert(converged);

    // Verify correct routes
    assert(routers[0]->get_route(2).cost == 2);  // 0->1->2
    assert(routers[1]->get_route(0).cost == 1);  // Direct route
}
```

### Link State Router Tests

#### LSDB Consistency Tests

```cpp
void test_lsdb_consistency() {
    LinkStateRouter router(0, 3);

    // Add local links
    router.add_link(1, 1);
    router.add_link(2, 2);

    // Receive LSPs from neighbors
    LinkStatePacket lsp1;
    lsp1.router_id = 1;
    lsp1.sequence_number = 1;
    lsp1.neighbors = {{0, 1}, {2, 3}};

    LinkStatePacket lsp2;
    lsp2.router_id = 2;
    lsp2.sequence_number = 1;
    lsp2.neighbors = {{0, 2}, {1, 3}};

    router.receive_lsp(lsp1, 1);
    router.receive_lsp(lsp2, 2);

    // Verify LSDB contains all routers
    assert(router.get_lsdb_size() == 3);
    assert(router.has_lsp(0));
    assert(router.has_lsp(1));
    assert(router.has_lsp(2));
}
```

#### SPF Computation Tests

```cpp
void test_spf_computation() {
    LinkStateRouter router(0, 4);

    // Build topology: 0-1-2-3 with varying costs
    router.add_link(1, 1);
    router.receive_lsp(LinkStatePacket{1, 1, {{0, 1}, {2, 2}}}, 1);
    router.receive_lsp(LinkStatePacket{2, 1, {{1, 2}, {3, 1}}}, 2);
    router.receive_lsp(LinkStatePacket{3, 1, {{2, 1}}}, 3);

    router.run_dijkstra();

    // Verify shortest paths
    assert(router.get_route(1).cost == 1);  // Direct link
    assert(router.get_route(2).cost == 3);  // 0->1->2
    assert(router.get_route(3).cost == 4);  // 0->1->2->3
}
```

## 🔒 Security Testing

### Cryptographic Function Tests

```cpp
void test_digital_signatures() {
    SecureRouter router(0);

    std::string message = "TEST_MESSAGE";
    std::string signature = router.sign_message(message);

    // Verify signature
    assert(router.verify_signature(message, signature, 0));

    // Test with wrong message
    assert(!router.verify_signature("WRONG_MESSAGE", signature, 0));

    // Test with wrong signer
    assert(!router.verify_signature(message, signature, 1));
}

void test_neighbor_authentication() {
    SecureRouter alice(0);
    SecureRouter bob(1);

    // Alice initiates authentication with Bob
    alice.initiate_secure_discovery(1);

    // Simulate message exchange
    // In real test, this would involve network messaging
    // Here we directly call methods for testing

    std::string challenge = "CHALLENGE_123";
    std::string signed_challenge = bob.sign_message(challenge);

    bool auth_success = alice.verify_neighbor_auth(1, challenge, signed_challenge);
    assert(auth_success);

    assert(alice.is_neighbor_authenticated(1));
    assert(bob.is_neighbor_authenticated(0));
}
```

### Byzantine Fault Tolerance Tests

```cpp
void test_byzantine_consensus() {
    const int TOTAL_ROUTERS = 7;  // Can tolerate 2 faulty routers
    std::vector<ByzantineRouter*> routers;

    for (int i = 0; i < TOTAL_ROUTERS; ++i) {
        routers.push_back(new ByzantineRouter(i, TOTAL_ROUTERS));
    }

    // Test normal operation
    routers[0]->request_route_update(5, 10);

    // Simulate consensus process
    // (In real implementation, this involves network messaging)

    // Verify consensus was reached
    for (auto router : routers) {
        assert(router->has_consensus_on(0));  // Request sequence 0
    }

    // Test with Byzantine faults
    // Make 2 routers faulty
    routers[5]->set_byzantine(true);
    routers[6]->set_byzantine(true);

    routers[0]->request_route_update(3, 15);

    // Consensus should still be reached despite 2 faulty routers
    int honest_routers = 0;
    for (int i = 0; i < TOTAL_ROUTERS - 2; ++i) {
        if (routers[i]->has_consensus_on(1)) {
            honest_routers++;
        }
    }

    assert(honest_routers >= TOTAL_ROUTERS - 2);  // All honest routers agree
}
```

## 🤖 Machine Learning Testing

### RL Agent Tests

```cpp
void test_q_learning_convergence() {
    QLearningRouter agent(0, 5);

    // Create simple state space
    NetworkState state1 = {0, 3, {0.2, 0.1, 0.8, 0.3}, {2, 5, 1, 3}, 0.5, 1};
    NetworkState state2 = {3, 4, {0.1, 0.9, 0.2, 0.6}, {1, 8, 2, 4}, 0.7, 1};

    // Train agent
    for (int episode = 0; episode < 1000; ++episode) {
        NetworkState current = state1;

        for (int step = 0; step < 10; ++step) {
            // Select action
            RoutingDecision action = agent.select_action(current);

            // Simulate outcome
            double reward = (action.next_hop == 1) ? 1.0 : -0.1;  // Prefer hop 1
            NetworkState next = state2;

            // Learn
            agent.learn_from_experience(current, action, reward, next);

            current = next;
        }
    }

    // Test learned behavior
    RoutingDecision learned_action = agent.select_action(state1);
    assert(learned_action.next_hop == 1);  // Should have learned to prefer hop 1
    assert(learned_action.confidence > 0.5);  // Should be confident
}
```

### Neural Network Tests

```cpp
void test_traffic_prediction() {
    TrafficPredictor predictor;

    // Generate synthetic traffic data
    std::vector<double> traffic_history;
    for (int i = 0; i < 100; ++i) {
        double base_traffic = 50 + 20 * sin(i * 0.1);  // Sinusoidal pattern
        double noise = ((rand() % 100) - 50) / 10.0;   // Random noise
        traffic_history.push_back(base_traffic + noise);
    }

    // Train predictor
    predictor.train(traffic_history);

    // Test prediction
    std::vector<double> recent_data(traffic_history.end() - 24, traffic_history.end());
    double prediction = predictor.predict(recent_data);

    // Prediction should be reasonable (within 2 standard deviations)
    double actual_next = traffic_history.back();
    double error = abs(prediction - actual_next);
    double tolerance = 10.0;  // Acceptable prediction error

    assert(error < tolerance);
}
```

## ⚡ Performance Testing

### Benchmark Framework

```cpp
class PerformanceBenchmark {
private:
    std::vector<std::chrono::milliseconds> measurements;
    std::string benchmark_name;

public:
    PerformanceBenchmark(const std::string& name) : benchmark_name(name) {}

    template<typename Func>
    void measure_performance(Func operation, int iterations = 100) {
        for (int i = 0; i < iterations; ++i) {
            auto start = std::chrono::high_resolution_clock::now();

            operation();

            auto end = std::chrono::high_resolution_clock::now();
            auto duration = std::chrono::duration_cast<std::chrono::milliseconds>(end - start);

            measurements.push_back(duration);
        }
    }

    void report_results() {
        if (measurements.empty()) return;

        // Calculate statistics
        double sum = 0;
        for (auto& m : measurements) sum += m.count();

        double mean = sum / measurements.size();

        double variance = 0;
        for (auto& m : measurements) {
            double diff = m.count() - mean;
            variance += diff * diff;
        }
        variance /= measurements.size();
        double std_dev = sqrt(variance);

        // Find min/max
        auto min_it = std::min_element(measurements.begin(), measurements.end());
        auto max_it = std::max_element(measurements.begin(), measurements.end());

        std::cout << "=== " << benchmark_name << " Performance Results ===" << std::endl;
        std::cout << "Iterations: " << measurements.size() << std::endl;
        std::cout << "Mean: " << mean << " ms" << std::endl;
        std::cout << "Std Dev: " << std_dev << " ms" << std::endl;
        std::cout << "Min: " << min_it->count() << " ms" << std::endl;
        std::cout << "Max: " << max_it->count() << " ms" << std::endl;
        std::cout << "95th Percentile: " << percentile(95) << " ms" << std::endl;
    }

private:
    double percentile(double p) {
        std::vector<std::chrono::milliseconds> sorted = measurements;
        std::sort(sorted.begin(), sorted.end());

        size_t index = (p / 100.0) * (sorted.size() - 1);
        return sorted[index].count();
    }
};
```

### Convergence Benchmark

```cpp
void benchmark_routing_convergence() {
    PerformanceBenchmark bench("Routing Convergence");

    bench.measure_performance([]() {
        // Create test network
        auto network = TestDataManager::create_ring_topology(20);
        std::vector<DistanceVectorRouter*> routers;

        for (int i = 0; i < 20; ++i) {
            routers.push_back(new DistanceVectorRouter(i, 20));
        }

        // Connect routers
        for (int i = 0; i < 20; ++i) {
            routers[i]->add_neighbor((i-1+20)%20, 1);
            routers[i]->add_neighbor((i+1)%20, 1);
        }

        // Run until convergence
        int max_iterations = 100;
        for (int iter = 0; iter < max_iterations; ++iter) {
            bool changed = false;

            for (auto router : routers) {
                router->send_updates();
            }

            for (auto router : routers) {
                if (router->process_pending_updates()) {
                    changed = true;
                }
            }

            if (!changed) break;
        }

        // Cleanup
        for (auto router : routers) delete router;
    }, 10);  // Run 10 times for statistics

    bench.report_results();
}
```

### Security Benchmark

```cpp
void benchmark_cryptographic_operations() {
    PerformanceBenchmark sign_bench("Digital Signature Creation");
    PerformanceBenchmark verify_bench("Signature Verification");

    SecureRouter router(0);

    std::string test_message = "This is a test message for cryptographic benchmarking";

    sign_bench.measure_performance([&]() {
        router.sign_message(test_message);
    }, 1000);

    std::string signature = router.sign_message(test_message);

    verify_bench.measure_performance([&]() {
        router.verify_signature(test_message, signature, 0);
    }, 1000);

    sign_bench.report_results();
    verify_bench.report_results();
}
```

## 🧪 Integration Testing

### End-to-End Network Tests

```cpp
void test_complete_network_operation() {
    // Create heterogeneous network with multiple protocol types
    NetworkSimulator simulator;

    // Add different router types
    simulator.add_router(new DistanceVectorRouter(0, 5));
    simulator.add_router(new LinkStateRouter(1, 5));
    simulator.add_router(new SecureRouter(2, 5));
    simulator.add_router(new MLRouter(3, 5));
    simulator.add_router(new ByzantineRouter(4, 5, 5));  // 5 total routers

    // Create topology
    simulator.connect_routers(0, 1, 2);
    simulator.connect_routers(1, 2, 1);
    simulator.connect_routers(2, 3, 3);
    simulator.connect_routers(3, 4, 1);
    simulator.connect_routers(4, 0, 2);

    // Test packet routing across different protocol domains
    Packet test_packet(0, 4, "TEST_DATA");  // Source 0 to destination 4

    auto path = simulator.route_packet(test_packet);

    // Verify path exists and is valid
    assert(!path.empty());
    assert(path.front() == 0);  // Starts at source
    assert(path.back() == 4);   // Ends at destination

    // Verify no cycles in path
    std::set<int> visited;
    for (int node : path) {
        assert(visited.find(node) == visited.end());  // No duplicates
        visited.insert(node);
    }

    std::cout << "End-to-end routing test passed" << std::endl;
    std::cout << "Path: ";
    for (size_t i = 0; i < path.size(); ++i) {
        std::cout << path[i];
        if (i < path.size() - 1) std::cout << " -> ";
    }
    std::cout << std::endl;
}
```

### Fault Tolerance Testing

```cpp
void test_fault_tolerance_scenarios() {
    NetworkSimulator simulator;

    // Create network with redundant paths
    for (int i = 0; i < 6; ++i) {
        simulator.add_router(new DistanceVectorRouter(i, 6));
    }

    // Create mesh topology for redundancy
    simulator.connect_routers(0, 1, 1);
    simulator.connect_routers(0, 2, 2);
    simulator.connect_routers(1, 2, 1);
    simulator.connect_routers(1, 3, 2);
    simulator.connect_routers(2, 3, 1);
    simulator.connect_routers(2, 4, 3);
    simulator.connect_routers(3, 4, 1);
    simulator.connect_routers(3, 5, 2);
    simulator.connect_routers(4, 5, 1);

    // Test scenarios
    std::vector<std::function<void()>> fault_scenarios = {
        [&]() { simulator.fail_link(1, 2); },           // Single link failure
        [&]() { simulator.fail_router(2); },            // Router failure
        [&]() { simulator.fail_link(0, 1);
                simulator.fail_link(0, 2); },           // Multiple link failures
        [&]() { simulator.partition_network({0, 1}, {2, 3, 4, 5}); }  // Network partition
    };

    for (size_t scenario = 0; scenario < fault_scenarios.size(); ++scenario) {
        std::cout << "Testing fault scenario " << scenario + 1 << std::endl;

        // Apply fault
        fault_scenarios[scenario]();

        // Test connectivity
        bool network_connected = simulator.test_connectivity();

        // Test routing around failures
        Packet test_packet(0, 5, "FAULT_TEST");
        auto path = simulator.route_packet(test_packet);

        if (scenario < 3) {  // Scenarios 0-2 should still be routable
            assert(!path.empty());
            std::cout << "  Routing successful around fault" << std::endl;
        } else {  // Scenario 3 creates partition
            assert(path.empty() || !simulator.is_path_valid(path));
            std::cout << "  Network correctly partitioned" << std::endl;
        }

        // Restore network for next test
        simulator.reset_network();
    }

    std::cout << "All fault tolerance tests passed" << std::endl;
}
```

## 📊 Test Automation

### Test Runner Framework

```cpp
class TestRunner {
private:
    std::vector<std::pair<std::string, std::function<bool()>>> tests;
    int passed;
    int failed;

public:
    void add_test(const std::string& name, std::function<bool()> test_func) {
        tests.emplace_back(name, test_func);
    }

    void run_all_tests() {
        passed = 0;
        failed = 0;

        std::cout << "Running " << tests.size() << " tests..." << std::endl;
        std::cout << std::string(50, '=') << std::endl;

        for (const auto& test : tests) {
            std::cout << "Running: " << test.first << "... ";

            try {
                bool result = test.second();
                if (result) {
                    std::cout << "PASSED" << std::endl;
                    passed++;
                } else {
                    std::cout << "FAILED" << std::endl;
                    failed++;
                }
            } catch (const std::exception& e) {
                std::cout << "ERROR: " << e.what() << std::endl;
                failed++;
            }
        }

        std::cout << std::string(50, '=') << std::endl;
        std::cout << "Results: " << passed << " passed, " << failed << " failed" << std::endl;

        if (failed == 0) {
            std::cout << "🎉 All tests passed!" << std::endl;
        } else {
            std::cout << "❌ Some tests failed. Please review and fix." << std::endl;
        }
    }
};
```

### Main Test Suite

```cpp
int main() {
    TestRunner runner;

    // Unit tests
    runner.add_test("DV Router Initialization", test_dv_initialization);
    runner.add_test("DV Update Processing", test_dv_update_processing);
    runner.add_test("DV Convergence", test_dv_convergence);
    runner.add_test("LS LSDB Consistency", test_lsdb_consistency);
    runner.add_test("LS SPF Computation", test_spf_computation);

    // Security tests
    runner.add_test("Digital Signatures", test_digital_signatures);
    runner.add_test("Neighbor Authentication", test_neighbor_authentication);
    runner.add_test("Byzantine Consensus", test_byzantine_consensus);

    // ML tests
    runner.add_test("Q-Learning Convergence", test_q_learning_convergence);
    runner.add_test("Traffic Prediction", test_traffic_prediction);

    // Integration tests
    runner.add_test("Complete Network Operation", test_complete_network_operation);
    runner.add_test("Fault Tolerance Scenarios", test_fault_tolerance_scenarios);

    // Performance tests
    runner.add_test("Routing Convergence Benchmark", []() {
        benchmark_routing_convergence();
        return true;
    });

    runner.add_test("Cryptographic Benchmark", []() {
        benchmark_cryptographic_operations();
        return true;
    });

    // Run all tests
    runner.run_all_tests();

    return 0;
}
```

This comprehensive testing framework ensures the reliability and correctness of all Phase4 implementations through systematic validation at multiple levels.

