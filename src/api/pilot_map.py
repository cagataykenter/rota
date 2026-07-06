"""Map visualization for the pilot app using pydeck.

Shows the full campus graph (all edges/nodes) as a base layer,
with route paths highlighted on top. Uses open-source CartoDB
dark tiles (no Mapbox token needed).
"""

from __future__ import annotations

import networkx as nx
import pydeck as pdk

# Boğaziçi campus center and bounds
CAMPUS_CENTER = {"lat": 41.0845, "lon": 29.0470}
CAMPUS_ZOOM = 15.2

# Open-source dark map style (no token needed)
MAP_STYLE = "https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json"

# Route colors (vivid on dark background)
ROUTE_COLORS = [
    [0, 200, 255, 240],  # cyan — best match
    [0, 255, 150, 220],  # green — scenic
    [255, 180, 0, 220],  # amber — alternative
    [200, 100, 255, 200],  # purple
    [255, 80, 80, 200],  # red
]

# Edge colors by type (dark mode)
EDGE_COLOR_WALK = [80, 180, 120, 60]  # teal, subtle on dark
EDGE_COLOR_STEPS = [255, 80, 80, 140]  # red for stairs
EDGE_COLOR_HIGHLIGHT = [0, 220, 255, 255]  # cyan for selected route

# Node colors (dark mode)
NODE_COLOR_BUILDING = [255, 200, 50, 220]  # bright amber for buildings
NODE_COLOR_DEFAULT = [140, 180, 160, 50]  # faint teal for junctions
NODE_COLOR_USER = [255, 60, 60, 245]  # bright red for user location


def _build_campus_edge_data(
    graph: nx.MultiDiGraph,
) -> list[dict]:
    """Extract all campus edges as path segments for pydeck."""
    edges = []
    seen = set()

    for u, v, data in graph.edges(data=True):
        key = (u, v) if u < v else (v, u)
        if key in seen:
            continue
        seen.add(key)

        u_data = graph.nodes[u]
        v_data = graph.nodes[v]
        is_steps = data.get("is_steps", False)

        edges.append(
            {
                "path": [
                    [float(u_data["x"]), float(u_data["y"])],
                    [float(v_data["x"]), float(v_data["y"])],
                ],
                "color": EDGE_COLOR_STEPS if is_steps else EDGE_COLOR_WALK,
            }
        )

    return edges


def _build_campus_node_data(
    graph: nx.MultiDiGraph,
    buildings: list[dict],
) -> tuple[list[dict], list[dict]]:
    """Extract building nodes and junction nodes separately."""
    building_set = {b["node_id"] for b in buildings}

    building_points = []
    for b in buildings:
        building_points.append(
            {
                "position": [b["lon"], b["lat"]],
                "name": b["name"],
            }
        )

    junction_points = []
    for n, data in graph.nodes(data=True):
        if n not in building_set:
            junction_points.append(
                {
                    "position": [float(data["x"]), float(data["y"])],
                }
            )

    return building_points, junction_points


def render_route_map(
    routes: list[dict],
    buildings: list[dict],
    graph: nx.MultiDiGraph | None = None,
    user_location: tuple[float, float] | None = None,
    selected_route_idx: int | None = None,
) -> pdk.Deck:
    """Render campus map with graph network, routes, and buildings.

    Args:
        routes: Route dicts with 'coordinates' key ([[lon,lat],...]).
        buildings: Building dicts with lat, lon, name.
        graph: Full campus graph (shows all edges if provided).
        user_location: Optional (lat, lon) for user marker.
        selected_route_idx: Index of selected route (thicker line).
    """
    layers = []

    # Layer 1: Campus graph edges (subtle background network)
    if graph is not None:
        edge_data = _build_campus_edge_data(graph)
        layers.append(
            pdk.Layer(
                "PathLayer",
                data=edge_data,
                get_path="path",
                get_color="color",
                get_width=1.5,
                width_min_pixels=1,
            )
        )

        # Layer 2: Junction nodes (tiny dots)
        _, junction_data = _build_campus_node_data(graph, buildings)
        layers.append(
            pdk.Layer(
                "ScatterplotLayer",
                data=junction_data,
                get_position="position",
                get_radius=4,
                get_fill_color=NODE_COLOR_DEFAULT,
            )
        )

    # Layer 3: Building markers (larger, amber)
    building_data = [{"position": [b["lon"], b["lat"]], "name": b["name"]} for b in buildings]
    layers.append(
        pdk.Layer(
            "ScatterplotLayer",
            data=building_data,
            get_position="position",
            get_radius=18,
            get_fill_color=NODE_COLOR_BUILDING,
            pickable=True,
        )
    )

    # Layer 4: Building labels
    layers.append(
        pdk.Layer(
            "TextLayer",
            data=building_data,
            get_position="position",
            get_text="name",
            get_size=12,
            get_color=[240, 240, 240, 230],
            get_alignment_baseline="'bottom'",
            get_pixel_offset=[0, -22],
            font_family="'Arial', sans-serif",
        )
    )

    # Layer 5: Route paths (highlighted)
    for i, route in enumerate(routes):
        is_selected = i == selected_route_idx
        width = 6 if is_selected else 3.5
        color = ROUTE_COLORS[i % len(ROUTE_COLORS)]

        layers.append(
            pdk.Layer(
                "PathLayer",
                data=[{"path": route["coordinates"], "name": route["name"]}],
                get_path="path",
                get_width=width,
                get_color=color,
                width_min_pixels=2,
                pickable=True,
                joint_rounded=True,
                cap_rounded=True,
            )
        )

    # Layer 6: User location
    if user_location:
        layers.append(
            pdk.Layer(
                "ScatterplotLayer",
                data=[{"position": [user_location[1], user_location[0]]}],
                get_position="position",
                get_radius=10,
                get_fill_color=NODE_COLOR_USER,
            )
        )

    view_state = pdk.ViewState(
        latitude=CAMPUS_CENTER["lat"],
        longitude=CAMPUS_CENTER["lon"],
        zoom=CAMPUS_ZOOM,
        pitch=0,
        bearing=0,
    )

    return pdk.Deck(
        layers=layers,
        initial_view_state=view_state,
        map_style=MAP_STYLE,
        tooltip={"text": "{name}"},
    )
