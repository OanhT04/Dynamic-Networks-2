import networkx as nx
from matplotlib.lines import Line2D
import math
import random
import argparse
from collections import deque
from matplotlib import pyplot as plt

# CECS 427: Assignment 2
# Oanh Tran 029661786
# William Trinh 030650397

# =============================================================================
# Argument Parsing
# =============================================================================

import argparse
def parse_args():
    p=argparse.ArgumentParser(description="Graph Analysis of Network Structures and Dynamic Network Behaviors")
    #input file
    p.add_argument("--input",type=str,required=True,help="Input .gml graph file")
    #partition
    p.add_argument("--components",type=int,help="Partition graph into n components using Girvan-Newman")
    #export each component
    p.add_argument("--split_output_dir",type=str,help="Directory to export each component as .gml")
    #plotting visualization
    p.add_argument("--plot",choices=["C","N","P"],help="Visualization: C=clustering,N=overlap,P=attributes")
    #verify homophilly and whether the graph is balance
    p.add_argument("--verify_homophily",action="store_true",help="Run t-test for homophilly on node attributes")
    p.add_argument("--verify_balanced_graph",action="store_true",help="Check if signed graph is structurally balanced")
    #randomly remove k edges and evaluate changes
    p.add_argument("--simulate_failures",type=int,help="Remove k random edges and analyze network impact")
    #perform random edge failures and report
    p.add_argument("--robustness_check",type=int,help="Run multiple k-edge failure simulations before partitioning")
    #load time series of edge changes in CSV format
    p.add_argument("--temporal_simulation",type=str,help="CSV of edge events to animate graph evolution")
    p.add_argument("--output",type=str,help="Save final graph with updated attributes to .gml")
    return p.parse_args()



# =============================================================================
# File I/O
# =============================================================================

def read_graph_file(file: str):
    '''Read a graph from a .gml file.'''
    return nx.read_gml(file)

#==============================================================================
#Partition graph into n components using Girvan Newman method until n number of components
#find edge with highest betweeness and remove edge from graph
#continue until n connected components
#==============================================================================

def edgeBetweeness(graph):
    return nx.edge_betweenness_centrality(graph)



def partition(graph, n):
    num_components = nx.number_connected_components(graph)
    if num_components > n:
        print(f"Graph already has {num_components} components (> {n}).")
        return [set(c) for c in nx.connected_components(graph)]
    if num_components == n:
        print("Graph already has desired number of components.")
        return [set(c) for c in nx.connected_components(graph)]
    
    # Robustness step
    robustness_check(graph, n)

    print(f"\nUsing Girvan Newman Method Until {n} Connected Components In Graph")
    print("-" * 40)
    # Girvan–Newman: remove highest-betweenness edges until we reach n components
    while num_components < n and graph.number_of_edges() > 0:
        between = nx.edge_betweenness_centrality(graph)  # recompute each time
        edge = max(between, key=between.get)
        graph.remove_edge(*edge)
        print(f"Edge Removed: {edge}")

        num_components = nx.number_connected_components(graph)

    return [set(c) for c in nx.connected_components(graph)]

        

#==============================================================================
# Plot
#===============================================================================

#==============================================================================
# Verify Homophilly's
#===============================================================================

#==============================================================================
# Verify Signed Balanced Graph
#===============================================================================

#==============================================================================
# Simulate Failures k 
#===============================================================================
#===============================================================================
def simulate_failures(G, k, verbose=True):
    if verbose:
        print(f"\nSimulating Failures: Removing {k} Random Edge(s)")
        print("-" * 40)

    simulation = G.copy()
    edges = list(simulation.edges())

    if k > len(edges):
        k = len(edges)

    removed_edges = []

    for i in range(k):
        u, v = random.choice(edges)
        edges.remove((u, v))
        removed_edges.append((u, v))

        if verbose:
            print(f"  Removed Edge: ({u}, {v})")

        simulation.remove_edge(u, v)

    components = list(nx.connected_components(G))
    componentsNew = list(nx.connected_components(simulation))

    if verbose:
        print("\nChange in Average Shortest Path")
        print("-" * 40)
    avgOld = None
    avgNew = None
    #---------- Original Average Shortest Path-----------
    if nx.is_connected(G):
        avgOld = nx.average_shortest_path_length(G)
        if verbose:
            print(f"Original Graph : {avgOld:.4f}")
    else:
        largest_comp = max(nx.connected_components(G), key=len)
        subgraph = G.subgraph(largest_comp)
        avgOld = nx.average_shortest_path_length(subgraph)

        if verbose:
            print("Original Graph : Disconnected")
            print(f"Largest Component Avg Path: {avgOld:.4f}")
    #----------- New Average shortest Path---------------
    if nx.is_connected(simulation):
        avgNew = nx.average_shortest_path_length(simulation)
        if verbose:
            print(f"Simulation Graph: {avgNew:.4f}")
    else:
        largest_comp_new = max(nx.connected_components(simulation), key=len)
        subgraph_new = simulation.subgraph(largest_comp_new)
        avgNew = nx.average_shortest_path_length(subgraph_new)

        if verbose:
            print("Simulation Graph: Disconnected")
            print(f"Largest Component Avg Path: {avgNew:.4f}")

    # -------- Connected Components --------
    if verbose:
        print("\nConnected Components (Original)")
        print("-" * 40)
        print(f"Total: {len(components)}")

        for i, comp in enumerate(components):
            print(f"  Component {i+1:>2} | Size: {len(comp):>2} | Nodes: {sorted(comp)}")

        print("\nConnected Components (Simulation)")
        print("-" * 40)
        print(f"Total: {len(componentsNew)}")

        for i, comp in enumerate(componentsNew):
            print(f"  Component {i+1:>2} | Size: {len(comp):>2} | Nodes: {sorted(comp)}")

    # -------- Edge Betweenness --------
    betweenOld = edgeBetweeness(G)
    betweenNew = edgeBetweeness(simulation)

    if verbose:
        print("\nImpact on Edge Betweenness Centrality")
        print("-" * 50)
        print(f"{'Edge':<18}{'Old':>10}{'New':>10}{'Change':>10}")
        print("-" * 50)

        for edge in betweenOld:
            old_val = betweenOld[edge]
            new_val = betweenNew.get(edge, 0.0)

            if edge not in betweenNew:
                new_display = "N/A"
                change_display = "N/A"
            else:
                change = new_val - old_val
                new_display = f"{new_val:.4f}"
                change_display = f"{change:.4f}"

            print(f"{str(edge):<18}{old_val:>10.4f}{new_display:>10}{change_display:>10}")

        print()

    return {
        "simulation": simulation,
        "removed_edges": removed_edges,
        "avgOld": avgOld,
        "avgNew": avgNew,
        "num_components": len(componentsNew),
        "component_sizes": sorted([len(c) for c in componentsNew]),
        "componentsNew": componentsNew
    }

        
        
#==============================================================================
# Robustness Check k - default 10 trials note: cluster = component?
#===============================================================================
def robustness_check(G, k, trials=10, seed=None):
    if seed is not None:
        random.seed(seed)
    print(f"\nRobustness Check: {trials} Trial(s) of Removing {k} Random Edge(s)")
    print("-" * 60)
    
    comp_counts = []
    min_sizes = []
    max_sizes = []

    for t in range(trials):
        result = simulate_failures(G, k, verbose=False)

        sizes = result["component_sizes"]

        comp_counts.append(result["num_components"])
        min_sizes.append(sizes[0])
        max_sizes.append(sizes[-1])

    avg_components = sum(comp_counts) / trials
    avg_min_size = sum(min_sizes) / trials
    avg_max_size = sum(max_sizes) / trials

    print(f"Average Number of Connected Components: {avg_components:.4f}")
    print(f"Average Min Component Size:            {avg_min_size:.4f}")
    print(f"Average Max Component Size:            {avg_max_size:.4f}")

    print("\nMax/Min Across All Trials")
    print("-" * 60)
    print(f"Max Components Observed: {max(comp_counts)}")
    print(f"Min Components Observed: {min(comp_counts)}")
    print(f"Smallest Component Size Observed: {min(min_sizes)}")
    print(f"Largest  Component Size Observed: {max(max_sizes)}")

#==============================================================================
# Load a time series of edge changes in CSV format
#==============================================================================


def main():
    parser = parse_args()
    args = parser.parse_args()
    if args.input:
        try:
            print(f"Loading graph from {args.input}...")
            G = read_graph_file(args.input)
            print(f"Graph loaded successfully:")
            print(f"  Nodes: {G.number_of_nodes()}")
            print(f"  Edges: {G.number_of_edges()}")
        except FileNotFoundError:
            print(f"Error: Input file not found: {args.input}")
            return
        except nx.NetworkXError as e:
            print(f"Error: Malformed input file: {args.input}")
            print(f"  Details: {e}")
            return
        except Exception as e:
            print(f"Error reading file: {e}")
            return
    else:
        parser.error("Either --input or --create_random_graph must be provided")
    

#just testing partition
    
if __name__ == "__main__":
    G = nx.Graph()
    # Two clusters connected by one bridge edge
    edges = [
        ("1","2"),("2","3"),("3","4"),("4","1"),   # Cluster 1
        ("5","6"),("6","7"),("7","8"),("8","5"),   # Cluster 2
        ("4","5"), ("6", "4")                                # Bridge edge
    ]

    G.add_edges_from(edges)

    print("Original components:", nx.number_connected_components(G))
    components = partition(G, n=2)
    print("\nFinal Components:")
    for i, comp in enumerate(components):
        print(f"Component {i+1}: {sorted(comp)}")

