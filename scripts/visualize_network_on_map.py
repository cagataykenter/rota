#!/usr/bin/env python3
"""Network graph (dots + lines) overlaid on real map tiles."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import folium
import folium.plugins as plugins
import geopandas as gpd
import osmnx as ox

BBOX = (29.0363, 41.0780, 29.0573, 41.0918)


def main() -> None:
    G = ox.load_graphml("data/campus/campus_graph.graphml")
    buildings = gpd.read_file("data/campus/buildings.geojson")
    amenities = ox.features_from_bbox(BBOX, tags={"amenity": True})
    transit = ox.features_from_bbox(BBOX, tags={"public_transport": True})

    print(f"Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

    # --- Map with dark tile for contrast ---
    m = folium.Map(
        location=[41.0845, 29.0475],
        zoom_start=16,
        tiles=None,
    )

    # Tile options
    folium.TileLayer(
        tiles="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png",
        attr="CartoDB",
        name="Dark",
    ).add_to(m)
    folium.TileLayer("OpenStreetMap", name="OpenStreetMap").add_to(m)
    folium.TileLayer("CartoDB positron", name="Light").add_to(m)
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri",
        name="Satellite",
    ).add_to(m)

    # --- Feature groups ---
    fg_edges_road = folium.FeatureGroup(name="Edges — Roads", show=True)
    fg_edges_foot = folium.FeatureGroup(name="Edges — Footways", show=True)
    fg_edges_steps = folium.FeatureGroup(name="Edges — Steps/Stairs", show=True)
    fg_nodes = folium.FeatureGroup(name="Nodes — Intersections", show=True)
    fg_buildings = folium.FeatureGroup(name="Nodes — Buildings", show=True)
    fg_amenities = folium.FeatureGroup(name="Nodes — Amenities", show=False)
    fg_transit = folium.FeatureGroup(name="Nodes — Transit", show=True)
    fg_labels = folium.FeatureGroup(name="Labels", show=True)

    # --- Draw edges as thin lines ---
    hw_style = {
        "steps": ("#ff4444", 4, 0.9),
        "footway": ("#44ff88", 2.5, 0.7),
        "path": ("#44ff88", 2.5, 0.7),
        "pedestrian": ("#44ff88", 2.5, 0.7),
        "residential": ("#6688aa", 1.2, 0.4),
        "service": ("#556677", 1.0, 0.3),
        "tertiary": ("#8899aa", 1.5, 0.4),
        "secondary": ("#8899aa", 1.8, 0.4),
        "primary": ("#8899aa", 2.0, 0.4),
        "primary_link": ("#8899aa", 1.5, 0.4),
        "secondary_link": ("#8899aa", 1.5, 0.4),
        "living_street": ("#5599cc", 1.5, 0.5),
        "unclassified": ("#556677", 1.0, 0.3),
    }

    for u, v, data in G.edges(data=True):
        hw = data.get("highway", "unknown")
        if isinstance(hw, list):
            hw = hw[0] if hw else "unknown"

        color, weight, opacity = hw_style.get(hw, ("#444466", 0.8, 0.2))
        u_d, v_d = G.nodes[u], G.nodes[v]
        coords = [[u_d["y"], u_d["x"]], [v_d["y"], v_d["x"]]]

        name = data.get("name", "")
        if isinstance(name, list):
            name = name[0] if name else ""
        length = data.get("length", 0)
        length_str = f"{length:.0f}m" if isinstance(length, (int, float)) else "?"

        line = folium.PolyLine(
            coords,
            color=color,
            weight=weight,
            opacity=opacity,
            tooltip=f"{name or hw} ({length_str})",
        )

        if hw == "steps":
            line.add_to(fg_edges_steps)
        elif hw in ("footway", "path", "pedestrian"):
            line.add_to(fg_edges_foot)
        else:
            line.add_to(fg_edges_road)

    # --- Draw all graph nodes as small dots ---
    for node, data in G.nodes(data=True):
        degree = G.degree(node)
        if degree > 3:
            radius = 3.5
            color = "#aabbcc"
            opacity = 0.7
        elif degree > 2:
            radius = 2.5
            color = "#7788aa"
            opacity = 0.5
        else:
            radius = 1.5
            color = "#556677"
            opacity = 0.35

        folium.CircleMarker(
            [data["y"], data["x"]],
            radius=radius,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=opacity,
            opacity=opacity,
            weight=0.5,
        ).add_to(fg_nodes)

    # --- Snap helper ---
    def snap_to_node(lat, lon, threshold=0.0008):
        best, best_d = None, float("inf")
        for n, d in G.nodes(data=True):
            dx = float(d["x"]) - lon
            dy = float(d["y"]) - lat
            dist = dx * dx + dy * dy
            if dist < best_d:
                best_d = dist
                best = n
        return best if best_d < threshold**2 else None

    # --- Building nodes (large colored dots) ---
    bldg_colors = {
        "university": "#3498db",
        "college": "#3498db",
        "dormitory": "#9b59b6",
    }

    named_bldg = buildings[
        (buildings["building"].isin(["university", "college", "dormitory"]))
        & (buildings["name"].notna())
    ]
    for _, row in named_bldg.iterrows():
        c = row.geometry.centroid
        btype = row["building"]
        color = bldg_colors.get(btype, "#3498db")
        name_en = row.get("name:en")
        name = name_en if isinstance(name_en, str) else row["name"]
        if not isinstance(name, str):
            name = str(name)
        # Prefer short English name
        if "(" in name:
            short = name.split("(")[1].rstrip(")")
        elif len(name) > 28:
            short = name[:26] + "…"
        else:
            short = name

        folium.CircleMarker(
            [c.y, c.x],
            radius=10,
            color="white",
            weight=2,
            fill=True,
            fill_color=color,
            fill_opacity=0.9,
            tooltip=name,
            popup=f"<b>{name}</b><br>Type: {btype}",
        ).add_to(fg_buildings)

        # Label
        folium.Marker(
            [c.y, c.x],
            icon=folium.DivIcon(
                html=f'<div style="font-size:10px;font-weight:bold;color:white;'
                f"white-space:nowrap;background:{color};padding:2px 6px;"
                f"border-radius:3px;border:1px solid white;opacity:0.9;"
                f'transform:translate(-50%,-130%);pointer-events:none;">'
                f"{short}</div>",
                icon_size=(0, 0),
                icon_anchor=(0, 0),
            ),
        ).add_to(fg_labels)

    # --- Other named buildings (smaller dots) ---
    other_named = buildings[
        (
            ~buildings["building"].isin(
                ["university", "college", "dormitory", "shed", "residential", "apartments"]
            )
        )
        & (buildings["name"].notna())
    ]
    for _, row in other_named.iterrows():
        c = row.geometry.centroid
        name = row["name"]
        if not isinstance(name, str):
            continue
        folium.CircleMarker(
            [c.y, c.x],
            radius=6,
            color="white",
            weight=1.5,
            fill=True,
            fill_color="#f39c12",
            fill_opacity=0.8,
            tooltip=name,
        ).add_to(fg_buildings)

    # --- Amenity nodes ---
    amenity_colors = {
        "cafe": "#27ae60",
        "restaurant": "#e67e22",
        "bar": "#8e44ad",
        "pharmacy": "#e74c3c",
        "bank": "#2c3e50",
        "library": "#3498db",
        "hospital": "#c0392b",
        "food_court": "#e67e22",
        "post_office": "#7f8c8d",
        "social_facility": "#1abc9c",
    }
    for _, row in amenities[amenities["name"].notna()].iterrows():
        c = row.geometry.centroid
        atype = row.get("amenity", "?")
        name = row["name"]
        color = amenity_colors.get(atype, "#95a5a6")

        folium.CircleMarker(
            [c.y, c.x],
            radius=7,
            color="white",
            weight=1.5,
            fill=True,
            fill_color=color,
            fill_opacity=0.85,
            tooltip=f"{name} ({atype})",
            popup=f"<b>{name}</b><br>{atype}",
        ).add_to(fg_amenities)

    # --- Transit nodes (diamond-like larger markers) ---
    transit_seen = set()
    for _, row in transit[transit["name"].notna()].iterrows():
        tname = row["name"]
        if tname in transit_seen:
            continue
        transit_seen.add(tname)
        c = row.geometry.centroid

        folium.CircleMarker(
            [c.y, c.x],
            radius=9,
            color="white",
            weight=2,
            fill=True,
            fill_color="#e74c3c",
            fill_opacity=0.9,
            tooltip=f"🚌 {tname}",
        ).add_to(fg_transit)

        folium.Marker(
            [c.y, c.x],
            icon=folium.DivIcon(
                html=f'<div style="font-size:9px;font-weight:bold;color:white;'
                f"white-space:nowrap;background:#e74c3c;padding:2px 5px;"
                f"border-radius:3px;border:1px solid white;opacity:0.85;"
                f'transform:translate(-50%,-130%);pointer-events:none;">'
                f"🚌 {tname}</div>",
                icon_size=(0, 0),
                icon_anchor=(0, 0),
            ),
        ).add_to(fg_labels)

    # --- Campus zone labels ---
    for name, lat, lon in [
        ("SOUTH CAMPUS", 41.0830, 29.0510),
        ("NORTH CAMPUS", 41.0870, 29.0443),
        ("HISAR", 41.0893, 29.0510),
        ("UÇAKSAVAR", 41.0854, 29.0398),
    ]:
        folium.Marker(
            [lat, lon],
            icon=folium.DivIcon(
                html=f'<div style="font-size:14px;font-weight:bold;color:#f1c40f;'
                f"white-space:nowrap;text-shadow:0 0 8px rgba(0,0,0,0.8);"
                f'pointer-events:none;transform:translate(-50%,-50%);">'
                f"{name}</div>",
                icon_size=(0, 0),
                icon_anchor=(0, 0),
            ),
        ).add_to(fg_labels)

    # --- Assemble ---
    fg_edges_road.add_to(m)
    fg_edges_foot.add_to(m)
    fg_edges_steps.add_to(m)
    fg_nodes.add_to(m)
    fg_buildings.add_to(m)
    fg_amenities.add_to(m)
    fg_transit.add_to(m)
    fg_labels.add_to(m)

    folium.LayerControl(collapsed=False).add_to(m)
    plugins.MiniMap(toggle_display=True).add_to(m)
    plugins.Fullscreen().add_to(m)

    # Legend
    legend = """
    <div style="position:fixed;bottom:30px;left:30px;z-index:1000;
         background:rgba(10,10,26,0.92);padding:14px 18px;border-radius:8px;
         border:1px solid #444;font-size:12px;line-height:1.8;color:white;
         box-shadow:2px 2px 10px rgba(0,0,0,0.5);">
    <b style="font-size:14px;">Campus Network Graph</b><br>
    <hr style="border-color:#444;margin:4px 0;">
    <span style="color:#ff4444;">━━</span> Steps/stairs &nbsp;
    <span style="color:#44ff88;">━━</span> Footways &nbsp;
    <span style="color:#6688aa;">━━</span> Roads<br>
    <span style="display:inline-block;width:12px;height:12px;background:#3498db;
          border-radius:50%;border:2px solid white;vertical-align:middle;"></span> University bldg &nbsp;
    <span style="display:inline-block;width:12px;height:12px;background:#9b59b6;
          border-radius:50%;border:2px solid white;vertical-align:middle;"></span> Dormitory &nbsp;
    <span style="display:inline-block;width:12px;height:12px;background:#e74c3c;
          border-radius:50%;border:2px solid white;vertical-align:middle;"></span> Transit<br>
    <span style="display:inline-block;width:8px;height:8px;background:#aabbcc;
          border-radius:50%;vertical-align:middle;"></span> Intersection node &nbsp;
    <span style="display:inline-block;width:5px;height:5px;background:#556677;
          border-radius:50%;vertical-align:middle;"></span> Graph node<br>
    <hr style="border-color:#444;margin:4px 0;">
    <b>671</b> nodes · <b>1,696</b> edges · <b>87</b> labeled
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend))

    out = Path("analysis/figures/campus_network_map.html")
    out.parent.mkdir(parents=True, exist_ok=True)
    m.save(str(out))
    print(f"Saved: {out}")


if __name__ == "__main__":
    main()
