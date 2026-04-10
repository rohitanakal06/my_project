import math
import heapq

class RoutingProtocol:
    def __init__(self, topology, w_energy=0.4, w_hop=0.2, w_trust=0.4):
        self.topology = topology
        self.w_energy = w_energy
        self.w_hop = w_hop
        self.w_trust = w_trust
        self.alpha_trust = 0.8  # Decay factor for trust updates

    def update_trust(self, node_id, success):
        """Updates the trust score using an Exponential Moving Average."""
        node = self.topology.get_node(node_id)
        if not node:
            return
            
        update_val = 1.0 if success else 0.0
        node.trust_score = self.alpha_trust * node.trust_score + (1 - self.alpha_trust) * update_val
        
        # Keep trust between 0 and 1
        node.trust_score = max(0.01, min(1.0, node.trust_score))

    def node_cost(self, node_id):
        """Calculates the routing cost to use a specific node."""
        node = self.topology.get_node(node_id)
        if not node or node.energy <= 0:
            return float('inf')
        
        # Cost formula: lower is better
        # 1. Energy penalty: less energy = higher cost
        energy_penalty = 1.0 / (node.depletion_factor() + 0.01)
        
        # 2. Trust penalty: lower trust = higher cost
        trust_penalty = 1.0 / node.trust_score
        
        # 3. Hop cost is fixed per hop (1) handled in path finding
        return self.w_energy * energy_penalty + self.w_trust * trust_penalty

    def find_best_path(self, src_id, dst_id, use_trust_metric=True):
        """Finds the optimal path using Dijkstra's algorithm based on the chosen metric."""
        if src_id == dst_id:
            return [src_id]

        # Priority queue stores tuples of (cost, current_node, path)
        pq = [(0, src_id, [src_id])]
        visited = set()

        while pq:
            cost, curr, path = heapq.heappop(pq)

            if curr == dst_id:
                return path

            if curr in visited:
                continue
                
            visited.add(curr)
            curr_node = self.topology.get_node(curr)

            for neighbor_id in curr_node.neighbors:
                neighbor_node = self.topology.get_node(neighbor_id)
                # Skip dead nodes
                if neighbor_node.energy <= 0:
                    continue
                    
                if neighbor_id not in visited:
                    if use_trust_metric:
                        # Adaptive Secure Routing Metric
                        step_cost = self.node_cost(neighbor_id) + self.w_hop * 1
                    else:
                        # Baseline routing: Shortest Path (Hop Count)
                        step_cost = 1.0 
                        
                    heapq.heappush(pq, (cost + step_cost, neighbor_id, path + [neighbor_id]))

        # No path found
        return []

    def simulate_packet_routing(self, src_id, dst_id, use_trust_metric=True):
        """Simulates routing a packet and updates energies and trust scores."""
        path = self.find_best_path(src_id, dst_id, use_trust_metric)
        
        if not path:
            return False, [] # Packet dropped due to no route
            
        # Simulate transmission hop by hop
        success = True
        reached_hop = 0
        
        for i in range(len(path) - 1):
            current_id = path[i]
            next_id = path[i+1]
            current_node = self.topology.get_node(current_id)
            next_node = self.topology.get_node(next_id)
            
            # Energy consumption for sending and receiving
            tx_cost = 0.5  # Transmit energy cost
            rx_cost = 0.5  # Receive energy cost
            
            current_node.energy -= tx_cost
            next_node.energy -= rx_cost
            
            current_node.packets_forwarded += 1
            
            # Attack logic: Malicious node drops packet
            if next_node.is_malicious and next_id != dst_id:
                next_node.packets_dropped += 1
                success = False
                reached_hop = i + 1
                
                # Update trust negatively for the dropping node
                self.update_trust(next_id, success=False)
                break
            else:
                # Update trust positively for successful forwarding
                if next_id != dst_id:
                    self.update_trust(next_id, success=True)
                    
            reached_hop = i + 1

        return success, path[:reached_hop+1]
