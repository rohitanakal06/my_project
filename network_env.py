import math
import random

class IoTNode:
    def __init__(self, node_id, x, y, initial_energy=100.0, is_malicious=False):
        self.node_id = node_id
        self.x = x
        self.y = y
        self.energy = initial_energy
        self.trust_score = 1.0  # Trust scores start at maximum
        self.is_malicious = is_malicious
        self.neighbors = []
        
        # Stats for dynamic trust and routing
        self.packets_forwarded = 0
        self.packets_dropped = 0
        self.routing_changes = 0

    def distance_to(self, other_node):
        return math.sqrt((self.x - other_node.x)**2 + (self.y - other_node.y)**2)
        
    def depletion_factor(self):
        # Prevent division by zero if energy somehow goes negative
        return max(0, self.energy) / 100.0

    def __repr__(self):
        return f"Node({self.node_id}, E:{self.energy:.1f}, T:{self.trust_score:.2f}, Mal:{self.is_malicious})"


class NetworkTopology:
    def __init__(self, num_nodes, area_width=100, area_height=100, tx_range=25.0, initial_energy=100.0):
        self.num_nodes = num_nodes
        self.area_width = area_width
        self.area_height = area_height
        self.tx_range = tx_range
        self.initial_energy = initial_energy
        self.nodes = {}
        
    def generate_topology(self, seed=42):
        """Randomly scatters nodes in the area and computes neighbors based on transmission range."""
        random.seed(seed)
        for i in range(self.num_nodes):
            x = random.uniform(0, self.area_width)
            y = random.uniform(0, self.area_height)
            self.nodes[i] = IoTNode(i, x, y, self.initial_energy)
            
        # Gateway has infinite energy
        self.nodes[0].energy = float('inf')
            
        self._compute_neighbors()
        
    def inject_malicious_nodes(self, num_malicious):
        """Randomly selects nodes to be malicious attackers (e.g. sinkholes)."""
        # Node 0 is usually gateway/sink, don't make it malicious
        candidates = list(range(1, self.num_nodes))
        malicious_ids = random.sample(candidates, min(num_malicious, len(candidates)))
        for node_id in malicious_ids:
            self.nodes[node_id].is_malicious = True
        return malicious_ids
        
    def _compute_neighbors(self):
        """Finds all nodes within tx_range for each node."""
        for i in self.nodes:
            self.nodes[i].neighbors = []
            for j in self.nodes:
                if i != j:
                    if self.nodes[i].distance_to(self.nodes[j]) <= self.tx_range:
                        self.nodes[i].neighbors.append(j)

    def get_node(self, node_id):
        return self.nodes.get(node_id)
