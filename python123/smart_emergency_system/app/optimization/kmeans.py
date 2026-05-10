import numpy as np
from scipy.cluster.vq import kmeans
import networkx as nx
import osmnx as ox

def optimize_stations(G, demand_nodes, num_stations=5):
    """
    Uses scipy's K-Means clustering to find optimal locations for ambulance stations based on demand points.
    
    Args:
        G: NetworkX graph
        demand_nodes: List of node IDs representing historical demand
        num_stations: Number of stations to place
        
    Returns:
        List of node IDs chosen as optimal station locations.
    """
    if not demand_nodes:
        return []
        
    # Extract coordinates for demand nodes
    coords = []
    for node in demand_nodes:
        if node in G.nodes:
            coords.append([G.nodes[node]['y'], G.nodes[node]['x']]) # lat, lon
            
    if len(coords) < num_stations:
        num_stations = len(coords)
        
    # scipy.cluster.vq.kmeans requires a numpy array of floats
    coords = np.array(coords, dtype=float)
    
    # Run Scipy K-Means
    centers, _ = kmeans(coords, num_stations)
    
    optimal_station_nodes = []
    
    # Map cluster centers back to nearest network nodes
    for center_lat, center_lon in centers:
        # ox.distance.nearest_nodes takes (G, X, Y) where X is lon, Y is lat
        nearest_node = ox.distance.nearest_nodes(G, center_lon, center_lat)
        optimal_station_nodes.append(nearest_node)
        
    return list(set(optimal_station_nodes)) # Ensure unique nodes
