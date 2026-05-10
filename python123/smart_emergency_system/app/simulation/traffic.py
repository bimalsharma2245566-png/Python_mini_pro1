import random

def apply_traffic_simulation(G, state="Normal"):
    """
    Applies dynamic traffic multipliers to the base travel time of edges.
    States:
    - Normal: x1.0
    - Peak: x1.5 (global increase)
    - Accident: x2.0 (applied to a random subset of edges to simulate localized congestion)
    """
    
    # First, reset to base travel times to avoid cumulative multipliers
    for u, v, key, data in G.edges(keys=True, data=True):
        if 'base_travel_time' in data:
            data['travel_time'] = data['base_travel_time']
            
    if state == "Normal":
        return G
        
    elif state == "Peak":
        for u, v, key, data in G.edges(keys=True, data=True):
            if 'travel_time' in data:
                data['travel_time'] *= 1.5
                
    elif state == "Accident":
        # Simulate accidents on 10% of the edges
        edges = list(G.edges(keys=True, data=True))
        num_accidents = int(len(edges) * 0.1)
        accident_edges = random.sample(edges, num_accidents)
        
        for u, v, key, data in accident_edges:
            if 'travel_time' in data:
                data['travel_time'] *= 2.0
                
    return G
