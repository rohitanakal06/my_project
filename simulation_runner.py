import random
from network_env import NetworkTopology
from routing_protocol import RoutingProtocol
from security_module import ECCSimulator, DistributedIDS
from visualization import plot_pdr, plot_energy_consumption, plot_network_lifetime

def run_simulation(scenario_name, use_trust_metric=True, num_rounds=20, packets_per_round=100, num_nodes=50, num_malicious=5):
    print(f"\n--- Starting Scenario: {scenario_name} ---")
    
    # 1. Setup Topology
    topo = NetworkTopology(num_nodes=num_nodes, tx_range=30.0, initial_energy=100.0)
    topo.generate_topology(seed=42)
    malicious_ids = topo.inject_malicious_nodes(num_malicious)
    print(f"Injected malicious nodes: {malicious_ids}")
    
    # 2. Setup Routing and Security
    router = RoutingProtocol(topo)
    ecc_sim = ECCSimulator()
    ids = DistributedIDS(nu=0.1)
    
    # Pre-train IDS on normal topology behavior (Simulated by extracting initial feature structure)
    # Give it a perfectly normal node feature baseline
    ids.train_normal_behavior([[0.0] for _ in range(10)]) 
    
    # Metrics
    metrics = {
        'pdr': [],
        'avg_energy': [],
        'active_nodes': []
    }
    
    gateway_id = 0 # Destination for all packets
    
    for round_num in range(1, num_rounds + 1):
        successful_packets = 0
        attempted_packets = 0
        
        # In each round, randomly select source nodes to send data
        sources = random.sample(range(1, num_nodes), min(packets_per_round, num_nodes-1))
        
        for src in sources:
            src_node = topo.get_node(src)
            # Cannot send if dead
            if src_node.energy <= 0:
                continue
                
            attempted_packets += 1
            
            # Apply ECC Security Authentication
            if use_trust_metric:
                if not ecc_sim.apply_authentication(src_node, protocol_type="ECC"):
                    continue # Not enough energy for handshake
            else:
                if not ecc_sim.apply_authentication(src_node, protocol_type="DTLS"):
                    continue # Baseline uses heavy DTLS
            
            # Route Packet
            success, path = router.simulate_packet_routing(src, gateway_id, use_trust_metric=use_trust_metric)
            if success:
                successful_packets += 1
                
        # IDS Evaluation at the end of the round (only for our adaptive protocol)
        if use_trust_metric:
            detected_this_round = []
            for node_id in range(num_nodes):
                node = topo.get_node(node_id)
                features = ids.extract_features(node)
                is_anomaly = ids.detect_anomaly(features)
                if is_anomaly and node_id != gateway_id:
                    detected_this_round.append(node_id)
                    # Exclude the node dynamically by minimizing trust
                    node.trust_score = 0.01 
            if detected_this_round:
                print(f"Round {round_num}: IDS Detected Malicious Nodes: {set(detected_this_round)}")
                
        # Collect Metrics
        active_nodes_count = sum(1 for n in topo.nodes.values() if n.energy > 0 and n.node_id != gateway_id)
        # Exclude gateway from average energy
        avg_energy = sum(n.energy for n in topo.nodes.values() if n.node_id != gateway_id) / (num_nodes - 1)
        
        pdr = (successful_packets / attempted_packets * 100) if attempted_packets > 0 else 0.0
        
        metrics['pdr'].append(pdr)
        metrics['avg_energy'].append(avg_energy)
        metrics['active_nodes'].append(active_nodes_count)
        
        print(f"Round {round_num:2d} | PDR: {pdr:6.2f}% | Active Nodes: {active_nodes_count:3d} | Avg Energy: {avg_energy:5.1f}J")
        
    return metrics

if __name__ == "__main__":
    # Run Baseline Scenario (Shortest Path without trust aware routing, standard heavy crypto)
    baseline_metrics = run_simulation("Baseline (AODV/DTLS)", use_trust_metric=False)
    
    # Run Proposed Scenario (Trust-Aware Multi-Objective Metric, Lightweight ECC, IDS)
    adaptive_metrics = run_simulation("Adaptive Secure Routing (Ours)", use_trust_metric=True)
    
    print("\n--- Generating Comparison Plots ---")
    plot_pdr({
        "Baseline": baseline_metrics['pdr'],
        "Adaptive Secure Routing": adaptive_metrics['pdr']
    })
    
    plot_energy_consumption({
        "Baseline": baseline_metrics['avg_energy'],
        "Adaptive Secure Routing": adaptive_metrics['avg_energy']
    })
    
    plot_network_lifetime({
        "Baseline": baseline_metrics['active_nodes'],
        "Adaptive Secure Routing": adaptive_metrics['active_nodes']
    })
    
    print("Simulation complete! Check the generated .png files for plots.")
