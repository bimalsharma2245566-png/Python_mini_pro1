import folium

def create_base_map(G):
    """
    Creates a Folium base map centered on the graph's nodes using 'CartoDB positron' tiles
    for the bright Google Maps look.
    """
    lats = [data['y'] for node, data in G.nodes(data=True)]
    lons = [data['x'] for node, data in G.nodes(data=True)]
    
    center_lat = sum(lats) / len(lats)
    center_lon = sum(lons) / len(lons)
    
    m = folium.Map(
        location=[center_lat, center_lon], 
        zoom_start=13, 
        tiles='CartoDB positron'
    )
    return m

def add_stations_to_map(m, G, stations):
    """
    Adds markers for ambulance stations with 'hospital' icon.
    """
    for idx, station in enumerate(stations):
        node = G.nodes[station]
        folium.Marker(
            location=[node['y'], node['x']],
            popup=f"Station {idx+1}",
            icon=folium.Icon(color='green', icon='hospital', prefix='fa')
        ).add_to(m)
    return m

def add_emergency_to_map(m, G, emergency_node):
    """
    Adds a pulsing marker for the emergency location using a custom DivIcon.
    """
    if emergency_node:
        node = G.nodes[emergency_node]
        
        pulse_html = """
        <div style="
            width: 20px;
            height: 20px;
            background-color: #ff0000;
            border-radius: 50%;
            border: 2px solid white;
            animation: pulse 1.5s infinite;
        "></div>
        <style>
        @keyframes pulse {
            0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(255, 0, 0, 0.7); }
            70% { transform: scale(1); box-shadow: 0 0 0 15px rgba(255, 0, 0, 0); }
            100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(255, 0, 0, 0); }
        }
        </style>
        """
        
        folium.Marker(
            location=[node['y'], node['x']],
            popup="Emergency Location!",
            icon=folium.DivIcon(html=pulse_html)
        ).add_to(m)
    return m

def add_route_to_map(m, G, route):
    """
    Draws the computed route on the map using a high-visibility blue color.
    """
    if route:
        route_coords = [[G.nodes[node]['y'], G.nodes[node]['x']] for node in route]
        folium.PolyLine(
            route_coords,
            color='#0000FF', # Bright Blue
            weight=5,
            opacity=0.8,
            tooltip="Fastest Route"
        ).add_to(m)
    return m
