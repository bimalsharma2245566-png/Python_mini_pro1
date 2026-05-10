# Smart Emergency Response Optimization System

A comprehensive, production-ready system to minimize emergency response times using real-world road networks and intelligent routing algorithms. Built purely with Python.

## Features
- **A* Algorithm**: Computes fastest paths using Euclidean distance heuristics.
- **Multi-Source Dijkstra**: Dynamically identifies the best ambulance station to dispatch from.
- **K-Means Clustering**: Optimizes ambulance station placement based on demand points.
- **Traffic Simulation**: Allows dynamic adjustment of road network edge weights (normal, peak, accident).
- **Interactive UI**: Streamlit and Folium powered dashboard.

## Setup Instructions

1. **Create a Virtual Environment (Optional but recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

2. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Application:**
   ```bash
   streamlit run app/main.py
   ```

## Structure
- `app/core/`: Network extraction and calculation functions.
- `app/routing/`: Routing algorithms (A*, Multi-source Dijkstra).
- `app/optimization/`: K-Means station optimization.
- `app/simulation/`: Dynamic traffic edge weight manipulation.
- `app/frontend/`: Streamlit dashboard and UI.
