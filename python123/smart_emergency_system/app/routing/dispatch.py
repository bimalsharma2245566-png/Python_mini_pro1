import networkx as nx
from app.routing.routing import get_fastest_route

def find_best_ambulance(G, station_nodes, emergency_node):
    """
    Finds the closest ambulance station to the emergency location by computing
    shortest paths from all stations to the emergency node.
    """
    best_station = None
    min_time = float('inf')
    best_path = None
    
    for station in station_nodes:
        try:
            # We calculate path length from station to emergency
            length = nx.shortest_path_length(G, source=station, target=emergency_node, weight='travel_time')
            if length < min_time:
                min_time = length
                best_station = station
        except nx.NetworkXNoPath:
            continue
            
    if best_station is None:
        return None
        
    # Get the actual route for the best station
    route_info = get_fastest_route(G, best_station, emergency_node)
    
    if route_info:
        return {
            'best_station': best_station,
            'response_time_minutes': route_info['total_time_minutes'],
            'path': route_info['path']
        }
        
    return None
