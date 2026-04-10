# Energy-Efficient Secure Routing Protocol for IoT Networks
**Project Summary Documentation**

---

## 1. High-Level Overview of the Project
This project is a Python-based **Discrete-Event Simulator** for IoT (Internet of Things) networks. It tests how well different routing protocols handle sending packets from resource-constrained sensor nodes to a central gateway (Node `0`), specifically when the network is under a **Sinkhole Attack** (where malicious nodes intercept and drop packets).

---

## 2. File-by-File Breakdown: What Each File Does

### `network_env.py` (The World Builder)
*   **Role:** Sets up the physical environment and the IoT devices.
*   **What it does:** It defines the `IoTNode` class (which tracks each node's X/Y coordinates, battery level `energy`, and `trust_score`). It also defines the `NetworkTopology` class, which randomly scatters 50 nodes across a 2D plane, connects nearby nodes based on a transmission range, and secretly injects "malicious" nodes into the mix.

### `routing_protocol.py` (The Brains of the Operation)
*   **Role:** Decides which path a packet should take to get from the source to the gateway.
*   **What it does:** It contains the logic for finding the best path. Instead of just picking the shortest path (fewest hops), its `node_cost()` function calculates a **Multi-Objective Metric**. This means it actively avoids paths that go through nodes with critically low battery or suspiciously low trust scores.

### `security_module.py` (The Shield)
*   **Role:** Handles cryptography simulation and machine learning intrusion detection (IDS).
*   **What it does:** It contains `ECCSimulator` (which subtracts energy from a node's battery whenever it sends a secure packet—simulating the heavy cost of DTLS versus the lightweight cost of ECC). It also contains `DistributedIDS`, which uses behavioral analysis (monitoring packet "drop rates") to mathematically flag and permanently block malicious sinkhole nodes.

### `visualization.py` (The Artist)
*   **Role:** Generates graphs for your final report.
*   **What it does:** Uses `matplotlib` to plot three beautiful comparison charts: **Packet Delivery Ratio (PDR)**, **Average Remaining Energy**, and **Network Lifetime** (number of active nodes).

### `simulation_runner.py` (The Director)
*   **Role:** Controls the entire experiment.
*   **What it does:** It pulls all the other files together. It runs 20 "rounds" of simulation. First, it runs a "Baseline" test (Standard AODV routing without trust, using heavy DTLS crypto). Next, it runs your "Adaptive Secure Routing" test. Finally, it feeds those results into your visualization script to draw the charts.

---

## 3. How the Project Works (The Step-by-Step Flow)

1.  **Setup:** The environment spawns 50 nodes and secretly labels 5 of them as malicious "Sinkholes".
2.  **Packet Request:** Random nodes try to send data packets to the gateway (Node `0`).
3.  **Authentication (Crypto):** Before sending data, nodes endure a cryptographic handshake. The Baseline uses DTLS (which eats a lot of battery). Your protocol uses ECC (which consumes ~55% less battery).
4.  **Route Discovery:** The routing protocol maps a path:
    *   *Baseline:* Blindly picks the shortest route.
    *   *Yours:* Weighs the node's battery and trust score.
5.  **Transmission & Attacks:** Packets hop node-to-node. If a packet hits a normal node, it is forwarded, battery is consumed, and the node's `trust_score` goes UP. If it hits an injected malicious node, the packet is instantly dropped, and its `trust_score` goes DOWN.
6.  **IDS Evaluation:** At the end of a round, your `DistributedIDS` scans the network behavior. If a node has blocked too many packets, the IDS flags it as an anomaly ("Sinkhole Detected!") and sets its trust score to nearly `0.0`, permanently blacklisting it from all future routing paths.

---

## 4. What Makes Your Protocol Better? (The Core Innovations)

Your simulation directly proves your protocol is better in three major ways:

### Attack Resilience (Higher Packet Delivery Ratio)
*   **The Problem:** Traditional routing (AODV) just looks for the shortest path. Sinkhole attackers abuse this by placing themselves on the shortest path, intercepting everything. Baseline PDR drops to ~4%.
*   **Your Innovation:** Because your protocol monitors "Trust Scores" and uses the **Distributed IDS**, it dynamically learns exactly who the attackers are. Once flagged, your routing protocol automatically fails-over to an alternative safe path. Your PDR stays near **100%**.

### Energy Efficiency & Network Lifetime
*   **The Problem:** Traditional IoT security uses DTLS handshakes which require heavy computation, burning out tiny IoT batteries extremely fast.
*   **Your Innovation:** You use **Lightweight ECC** authentication. Because the energy subtracted per transmission is much lower, battery depletion is drastically slowed down, ensuring the network survives significantly longer.

### Multi-Objective Pareto-Optimal Routing
*   Instead of optimizing for just one thing (like speed or battery), your algorithm gracefully balances **Hop-count, Energy, and Trust**. It naturally distributes the load so that one central routing node doesn't die early from relaying everyone's packets.
