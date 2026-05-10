import osmnx as ox
import networkx as nx
import os

def load_or_download_network(place_name="Pokhara, Nepal", network_type="drive"):
    """
    Downloads the road network using OSMnx or loads it from a saved GraphML file.
    Applies built-in OSMnx speed and travel time calculations.
    """
    cache_path = f"data/{place_name.replace(', ', '_').replace(' ', '_')}_{network_type}.graphml"
    
    if os.path.exists(cache_path):
        print(f"Loading cached network from {cache_path}...")
        G = ox.load_graphml(cache_path)
    else:
        print(f"Downloading network for {place_name}...")
        G = ox.graph_from_place(place_name, network_type=network_type)
        os.makedirs("data", exist_ok=True)
        ox.save_graphml(G, cache_path)
        
    return G

def calculate_base_travel_times(G):
    """
    Uses OSMnx native functions to add edge speeds and travel times.
    Saves the original travel time as a baseline for traffic simulations.
    """
    # OSMnx native functions
    G = ox.add_edge_speeds(G)
    G = ox.add_edge_travel_times(G)
    
    # Save the base travel time so we can apply multipliers later
    for u, v, key, data in G.edges(keys=True, data=True):
        # travel_time is calculated in seconds by OSMnx by default
        # Let's keep it in minutes for better readability in the UI
        time_minutes = data.get('travel_time', 0) / 60.0
        data['base_travel_time'] = time_minutes
        data['travel_time'] = time_minutes
        
    return G
