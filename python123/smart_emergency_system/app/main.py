import streamlit as st
import os
import random
import sys
import pandas as pd
from streamlit_folium import st_folium
import networkx as nx

# Add the parent directory to sys.path so we can import our modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.core.network import load_or_download_network, calculate_base_travel_times
from app.routing.dispatch import find_best_ambulance
from app.simulation.traffic import apply_traffic_simulation
from app.optimization.kmeans import optimize_stations
from app.frontend.dashboard import create_base_map, add_stations_to_map, add_emergency_to_map, add_route_to_map

st.set_page_config(page_title="Smart Emergency Response", layout="wide")

# ==========================================
# State Initialization & Caching
# ==========================================
@st.cache_resource
def get_network(place_name):
    G = load_or_download_network(place_name)
    G = calculate_base_travel_times(G)
    return G

if 'G' not in st.session_state:
    st.session_state.G = None
if 'G_base' not in st.session_state:
    st.session_state.G_base = None
if 'stations' not in st.session_state:
    st.session_state.stations = []
if 'emergency_node' not in st.session_state:
    st.session_state.emergency_node = None
if 'route' not in st.session_state:
    st.session_state.route = None
if 'stats' not in st.session_state:
    st.session_state.stats = {}
if 'traffic_state' not in st.session_state:
    st.session_state.traffic_state = "Normal"

# Caching osmnx gdf conversions if necessary. Since st_folium is fast with just folium maps, 
# we don't strictly need ox.graph_to_gdfs unless we plot edges. We are manually plotting paths so this is fast.

# ==========================================
# Sidebar UI
# ==========================================
st.sidebar.title("Emergency Dashboard")
st.sidebar.markdown("Optimize emergency response times.")

place_name = st.sidebar.text_input("City Name", "Pokhara, Nepal")
if st.sidebar.button("Load Network"):
    with st.spinner(f"Loading network for {place_name}..."):
        st.session_state.G_base = get_network(place_name)
        st.session_state.G = st.session_state.G_base.copy()
        st.session_state.stations = []
        st.session_state.emergency_node = None
        st.session_state.route = None
        st.session_state.traffic_state = "Normal"
        st.success("Network loaded!")

if st.session_state.G is not None:
    st.sidebar.markdown("---")
    st.sidebar.subheader("Station Optimization")
    num_stations = st.sidebar.slider("Number of Stations", 1, 10, 5)
    
    if st.sidebar.button("Optimize Stations"):
        with st.spinner("Running Scipy K-Means..."):
            G = st.session_state.G
            nodes = list(G.nodes)
            demand_nodes = random.sample(nodes, min(200, len(nodes)))
            
            stations = optimize_stations(G, demand_nodes, num_stations)
            st.session_state.stations = stations
            st.session_state.emergency_node = None
            st.session_state.route = None
            st.success(f"Optimized {len(stations)} stations!")

    st.sidebar.markdown("---")
    st.sidebar.subheader("Traffic Simulation")
    new_traffic_state = st.sidebar.selectbox("Current Traffic State", ["Normal", "Peak", "Accident"], index=["Normal", "Peak", "Accident"].index(st.session_state.traffic_state))
    
    if new_traffic_state != st.session_state.traffic_state:
        st.session_state.traffic_state = new_traffic_state
        with st.spinner(f"Applying {new_traffic_state} traffic..."):
            st.session_state.G = apply_traffic_simulation(st.session_state.G.copy(), new_traffic_state)
            
            # Recalculate route if active emergency
            if st.session_state.emergency_node and st.session_state.stations:
                res = find_best_ambulance(st.session_state.G, st.session_state.stations, st.session_state.emergency_node)
                if res:
                    st.session_state.route = res['path']
                    st.session_state.stats = res
            st.rerun()

# ==========================================
# Main Content
# ==========================================
st.title("Smart Emergency Response Optimization System")

if st.session_state.G is None:
    st.info("👈 Please load a road network from the sidebar to begin.")
else:
    G = st.session_state.G
    
    # Update layout to 2:1
    col1, col2 = st.columns([2, 1])
    
    # Use @st.fragment to isolate map rendering and prevent full app reload
    @st.fragment
    def map_fragment():
        st.subheader("Interactive Map")
        st.markdown("Click anywhere on the map to trigger an emergency.")
        
        m = create_base_map(G)
        if st.session_state.stations:
            m = add_stations_to_map(m, G, st.session_state.stations)
        if st.session_state.emergency_node:
            m = add_emergency_to_map(m, G, st.session_state.emergency_node)
        if st.session_state.route:
            m = add_route_to_map(m, G, st.session_state.route)
            
        map_data = st_folium(m, height=700, use_container_width=True, returned_objects=["last_clicked"])
        
        if map_data and map_data.get("last_clicked"):
            lat = map_data["last_clicked"]["lat"]
            lon = map_data["last_clicked"]["lng"]
            
            import osmnx as ox
            clicked_node = ox.distance.nearest_nodes(G, lon, lat)
            
            if st.session_state.emergency_node != clicked_node:
                st.session_state.emergency_node = clicked_node
                
                if st.session_state.stations:
                    res = find_best_ambulance(G, st.session_state.stations, clicked_node)
                    if res:
                        st.session_state.route = res['path']
                        st.session_state.stats = res
                        st.rerun()
                    else:
                        st.warning("No path found to the emergency location.")

    with col1:
        map_fragment()

    with col2:
        st.subheader("Results Table")
        
        if not st.session_state.stations:
            st.info("Optimize stations first using the sidebar.")
        elif not st.session_state.emergency_node:
            st.info("Click on the map to place an emergency.")
        elif st.session_state.route and st.session_state.stats:
            stats = st.session_state.stats
            station_idx = st.session_state.stations.index(stats['best_station']) + 1
            
            try:
                distance_m = nx.shortest_path_length(G, source=stats['best_station'], target=st.session_state.emergency_node, weight='length')
                distance_km = distance_m / 1000.0
            except:
                distance_km = 0.0

            results = [{
                'Nearest Node ID (Area)': st.session_state.emergency_node,
                'Dispatched Station': f"Station {station_idx}",
                'Distance (km)': f"{distance_km:.2f}",
                'Estimated Travel Time (mins)': f"{stats['response_time_minutes']:.2f}"
            }]
            
            df = pd.DataFrame(results)
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            # --- Graph Information Section ---
            st.markdown("---")
            st.subheader("Graph Information")
            st.metric("Total Nodes", f"{len(G.nodes):,}")
            st.metric("Total Edges", f"{len(G.edges):,}")
            st.metric("Traffic Factor", st.session_state.traffic_state)
            
            # Calculate Time Saved vs Shortest Distance
            try:
                dist_path = nx.shortest_path(G, source=stats['best_station'], target=st.session_state.emergency_node, weight='length')
                dist_path_time = sum(G[u][v][0]['travel_time'] for u, v in zip(dist_path[:-1], dist_path[1:]))
                time_saved = dist_path_time - stats['response_time_minutes']
                
                # Only show time saved if it's significant (sometimes shortest path == fastest path)
                if time_saved > 0.01:
                    st.metric("Time Saved (vs Shortest Distance)", f"{time_saved:.2f} mins", delta=f"{time_saved:.2f} mins", delta_color="normal")
                else:
                    st.metric("Time Saved (vs Shortest Distance)", "0.00 mins", delta="Fastest route is shortest route")
            except Exception as e:
                pass
