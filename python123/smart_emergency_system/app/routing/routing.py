import networkx as nx

def get_fastest_route(G, source, target):
    """
    Computes the fastest route using networkx.shortest_path based on 'travel_time'.
    """
    try:
        path = nx.shortest_path(
            G, 
            source=source, 
            target=target, 
            weight='travel_time'
        )
        
        # Calculate total travel time for the path
        total_time = sum(G[u][v][0]['travel_time'] for u, v in zip(path[:-1], path[1:]))
        
        return {
            'path': path,
            'total_time_minutes': total_time
        }
    except nx.NetworkXNoPath:
        return None
    except Exception as e:
        print(f"Error computing shortest path: {e}")
        return None
