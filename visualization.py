import matplotlib.pyplot as plt
import os

def plot_pdr(results, save_path="pdr_comparison.png"):
    """
    results: Dictionary with scenario name as key and a list of PDR values over time as value
    """
    plt.figure(figsize=(10, 6))
    for scenario, pdr_list in results.items():
        plt.plot(range(1, len(pdr_list) + 1), pdr_list, marker='o', label=scenario)
        
    plt.title("Packet Delivery Ratio (PDR) over Time")
    plt.xlabel("Simulation Rounds")
    plt.ylabel("PDR (%)")
    plt.ylim(0, 105)
    plt.grid(True)
    plt.legend()
    plt.savefig(save_path)
    plt.close()
    
def plot_energy_consumption(results, save_path="energy_comparison.png"):
    """
    results: Dictionary with scenario name as key and a list of average remaining energy values over time
    """
    plt.figure(figsize=(10, 6))
    for scenario, energy_list in results.items():
        plt.plot(range(1, len(energy_list) + 1), energy_list, marker='s', label=scenario)
        
    plt.title("Average Remaining Energy over Time")
    plt.xlabel("Simulation Rounds")
    plt.ylabel("Energy (Joules)")
    plt.grid(True)
    plt.legend()
    plt.savefig(save_path)
    plt.close()

def plot_network_lifetime(results, save_path="lifetime_comparison.png"):
    """
    results: Dictionary with scenario name as key and a list of active nodes count over time
    """
    plt.figure(figsize=(10, 6))
    for scenario, lifetime_list in results.items():
        plt.plot(range(1, len(lifetime_list) + 1), lifetime_list, marker='^', label=scenario)
        
    plt.title("Network Lifetime (Active Nodes) over Time")
    plt.xlabel("Simulation Rounds")
    plt.ylabel("Number of Active Nodes")
    plt.grid(True)
    plt.legend()
    plt.savefig(save_path)
    plt.close()
