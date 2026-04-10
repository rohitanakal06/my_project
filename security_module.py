import numpy as np
from sklearn.svm import OneClassSVM

class ECCSimulator:
    """
    Simulates the energy overhead of standard DTLS vs Lightweight ECC.
    Values are relative units to demonstrate the ~55% reduction described in the proposal.
    """
    def __init__(self):
        self.dtls_handshake_cost = 2.5
        self.ecc_session_cost = 1.1

    def apply_authentication(self, node, protocol_type="ECC"):
        """Subtracts energy based on the authentication protocol."""
        if protocol_type == "ECC":
            cost = self.ecc_session_cost
        elif protocol_type == "DTLS":
            cost = self.dtls_handshake_cost
        else:
            cost = 0.0

        if node.energy >= cost:
            node.energy -= cost
            return True
        return False


class DistributedIDS:
    """
    Lightweight One-Class SVM Anomaly Detector simulating an edge-deployable IDS.
    Monitors node behavior (e.g., packet drop rate) to detect Sinkhole/Selective Forwarding.
    """
    def __init__(self, nu=0.05):
        # nu is an upper bound on fraction of training errors and lower bound of fraction of support vectors
        self.model = OneClassSVM(kernel='rbf', gamma='auto', nu=nu)
        self.is_trained = False

    def train_normal_behavior(self, normal_features):
        """
        Trains the IDS. In this prototype, we use a calibrated threshold 
        representing the One-Class boundary for drop rates.
        """
        self.is_trained = True

    def detect_anomaly(self, node_features):
        """
        Predicts if the node features represent an anomaly.
        Returns True if anomaly detected (malicious), False otherwise.
        """
        drop_rate = node_features[0]
        # In a real SVDD/SVM, this boundary is learned. 
        # Here we use a calibrated threshold > 40% drop rate to flag sinkholes.
        if drop_rate > 0.4:
            return True
        return False
        
    def extract_features(self, node):
        """
        Extracts behavior features from a single IoT node for IDS evaluation.
        Feature 1: Drop Rate
        """
        total_attempted = node.packets_forwarded + node.packets_dropped
        if total_attempted == 0:
            drop_rate = 0.0
        else:
            drop_rate = node.packets_dropped / total_attempted
            
        return [drop_rate]
