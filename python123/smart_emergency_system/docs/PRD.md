# Product Requirements Document (PRD)

## Project Title
**Smart Emergency Response Optimization System**

## 1. Objective
Design and implement a system that minimizes emergency response times using real-world urban road networks and intelligent routing algorithms. The project uses Python exclusively for both the backend logic and the interactive frontend dashboard.

## 2. Mandatory Algorithms
- **Routing Engine (A* Algorithm)**: Utilizes NetworkX `nx.astar_path` with `weight="travel_time"`. The heuristic is a Haversine/Euclidean straight-line distance approximation to evaluate the fastest path.
- **Dispatch Engine (Multi-Source Dijkstra)**: Utilizes `nx.multi_source_dijkstra` to simultaneously calculate the shortest travel time from multiple ambulance stations to an emergency location, outputting the best station and the minimum response time.
- **Station Optimization (K-Means Clustering)**: Applies K-Means clustering (`scikit-learn` or `SciPy`) to a set of demand points (randomly generated or real coordinates within the city) to calculate the optimal coordinates for ambulance stations.
- **Traffic Simulation**: Modifies graph edge attributes dynamically:
  - Normal traffic: Multiplier × 1.0
  - Peak Hour: Multiplier × 1.5
  - Accident: Multiplier × 2.0

## 3. Core Features
1. **Road Network Extraction**: Uses `OSMnx` to fetch real-world graph data (`network_type="drive"`) for a specific area (default: Kathmandu, Nepal).
2. **Travel Time Calculation**: Converts spatial edge lengths into expected travel times using predefined road class speeds (e.g., Highway=60km/h, Main Road=40km/h, Street=20km/h).
3. **Frontend & Visualization**: Built using Streamlit and Folium, this dashboard allows users to click/select emergency locations, view optimized station locations, toggle traffic simulations, and inspect the real-time calculated A* route.

## 4. Architecture
- **Core (`app/core`)**: Handles network loading and basic time calculations.
- **Routing (`app/routing`)**: Implements A* and Dijkstra.
- **Optimization (`app/optimization`)**: Implements K-Means.
- **Simulation (`app/simulation`)**: Manages dynamic traffic states.
- **Frontend (`app/frontend`)**: Houses Streamlit UI components and map rendering logic.
