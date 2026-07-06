#!/usr/bin/env python3
"""Visualize Bogazici campus graph on an interactive map with full detail."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import folium
import folium.plugins as plugins
import geopandas as gpd
import osmnx as ox
from shapely.geometry import mapping

BBOX = (29.0363, 41.0780, 29.0573, 41.0918)


def main() -> None:
    graphml_path = Path("data/campus/campus_graph.graphml")
    if not graphml_path.exists():
        print("Run download_campus_graph.py first!")
        return

    G = ox.load_graphml(str(graphml_path))
    print(f"Loaded graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

    # --- Download extra OSM layers ---
    print("Downloading amenities...")
    amenities = ox.features_from_bbox(BBOX, tags={"amenity": True})
    print(f"  {len(amenities)} amenities")

    print("Downloading transit stops...")
    transit = ox.features_from_bbox(BBOX, tags={"public_transport": True})
    print(f"  {len(transit)} transit features")

    print("Loading buildings...")
    buildings_path = Path("data/campus/buildings.geojson")
    buildings = gpd.read_file(str(buildings_path)) if buildings_path.exists() else None
    if buildings is not None:
        print(f"  {len(buildings)} buildings")

    # --- Create map ---
    m = folium.Map(
        location=[41.0845, 29.0475],
        zoom_start=16,
        tiles=None,
    )

    # Tile layers
    folium.TileLayer("OpenStreetMap", name="OpenStreetMap").add_to(m)
    folium.TileLayer("CartoDB positron", name="Light (CartoDB)").add_to(m)
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri",
        name="Satellite",
    ).add_to(m)

    # --- Highway type styling ---
    hw_style = {
        "footway": ("#2ecc71", 3, 0.8),
        "steps": ("#e74c3c", 5, 0.95),
        "path": ("#27ae60", 3, 0.8),
        "pedestrian": ("#16a085", 3, 0.8),
        "residential": ("#7f8c8d", 2, 0.5),
        "service": ("#95a5a6", 1.5, 0.4),
        "tertiary": ("#f39c12", 2, 0.6),
        "secondary": ("#e67e22", 2.5, 0.6),
        "primary": ("#d35400", 3, 0.6),
        "primary_link": ("#d35400", 2, 0.5),
        "secondary_link": ("#e67e22", 2, 0.5),
        "living_street": ("#3498db", 2, 0.7),
        "unclassified": ("#bdc3c7", 1.5, 0.4),
    }

    # --- Feature groups ---
    fg_steps = folium.FeatureGroup(name="🔴 Steps/Stairs (54)", show=True)
    fg_footway = folium.FeatureGroup(name="🟢 Footways & Paths (388)", show=True)
    fg_roads = folium.FeatureGroup(name="🔘 Roads", show=True)
    fg_road_names = folium.FeatureGroup(name="🏷️ Road Names", show=True)
    fg_buildings = folium.FeatureGroup(name="🏛️ Buildings", show=True)
    fg_named_buildings = folium.FeatureGroup(name="📍 Named Buildings (70)", show=True)
    fg_amenities = folium.FeatureGroup(name="☕ Amenities (cafes, etc.)", show=False)
    fg_transit = folium.FeatureGroup(name="🚌 Transit Stops", show=False)
    fg_campuses = folium.FeatureGroup(name="🎓 Campus Markers", show=True)

    # --- Edges (road network) ---
    road_names_placed = set()
    for u, v, data in G.edges(data=True):
        hw = data.get("highway", "unknown")
        if isinstance(hw, list):
            hw = hw[0] if hw else "unknown"

        color, weight, opacity = hw_style.get(hw, ("#cccccc", 1, 0.3))
        u_d, v_d = G.nodes[u], G.nodes[v]
        coords = [[u_d["y"], u_d["x"]], [v_d["y"], v_d["x"]]]

        name = data.get("name", "")
        if isinstance(name, list):
            name = name[0] if name else ""
        scenic = data.get("scenic_score", "?")
        walk_t = data.get("walk_time_s", "?")
        length = data.get("length", "?")
        length_str = f"{length:.0f}m" if isinstance(length, (int, float)) else str(length)
        walk_str = f"{walk_t:.0f}s" if isinstance(walk_t, (int, float)) else str(walk_t)

        popup_html = f"""
        <div style='font-size:12px; min-width:160px;'>
        <b>{name or hw}</b><br>
        Type: {hw}<br>
        Length: {length_str}<br>
        Walk time: {walk_str}<br>
        Scenic: {scenic}
        </div>"""

        tooltip = name if name else hw

        line = folium.PolyLine(
            coords,
            color=color,
            weight=weight,
            opacity=opacity,
            popup=folium.Popup(popup_html, max_width=220),
            tooltip=tooltip,
        )

        if hw == "steps":
            line.add_to(fg_steps)
        elif hw in ("footway", "path", "pedestrian"):
            line.add_to(fg_footway)
        else:
            line.add_to(fg_roads)

        # Place road name labels (once per unique name)
        if name and name not in road_names_placed:
            mid_lat = (u_d["y"] + v_d["y"]) / 2
            mid_lon = (u_d["x"] + v_d["x"]) / 2
            folium.Marker(
                [mid_lat, mid_lon],
                icon=folium.DivIcon(
                    html=f'<div style="font-size:9px; color:#333; white-space:nowrap; '
                    f"background:rgba(255,255,255,0.7); padding:1px 3px; "
                    f'border-radius:2px; pointer-events:none;">{name}</div>',
                    icon_size=(0, 0),
                    icon_anchor=(0, 0),
                ),
            ).add_to(fg_road_names)
            road_names_placed.add(name)

    # --- Buildings ---
    if buildings is not None:
        # Building colors by type
        bldg_colors = {
            "university": "#3498db",
            "dormitory": "#9b59b6",
            "college": "#3498db",
            "mosque": "#e67e22",
            "castle": "#c0392b",
            "kindergarten": "#f1c40f",
            "house": "#95a5a6",
            "residential": "#bdc3c7",
            "apartments": "#bdc3c7",
            "shed": "#ecf0f1",
        }

        for _, row in buildings.iterrows():
            geom = row.geometry
            if geom is None or geom.is_empty:
                continue

            btype = row.get("building", "yes")
            bname = row.get("name", None)
            bname_en = row.get("name:en", None)
            color = bldg_colors.get(btype, "#dfe6e9")

            # Get centroid for label
            centroid = geom.centroid

            try:
                geo_json = mapping(geom)
                if geo_json["type"] == "Point":
                    continue

                # Swap coordinates for folium (GeoJSON is lon,lat, folium wants lat,lon)
                popup_parts = [f"<b>{bname}</b>" if bname else "<b>Building</b>"]
                if bname_en and bname_en != bname:
                    popup_parts.append(f"({bname_en})")
                popup_parts.append(f"<br>Type: {btype}")
                if row.get("building:levels"):
                    popup_parts.append(f"<br>Floors: {row['building:levels']}")
                popup_html = " ".join(popup_parts)

                folium.GeoJson(
                    {"type": "Feature", "geometry": geo_json, "properties": {}},
                    style_function=lambda _, c=color: {
                        "fillColor": c,
                        "color": "#555",
                        "weight": 0.8,
                        "fillOpacity": 0.5,
                    },
                    popup=folium.Popup(popup_html, max_width=250),
                    tooltip=bname if bname else btype,
                ).add_to(fg_buildings)

                # Named building marker
                if bname:
                    display = bname_en if bname_en else bname
                    if len(display) > 30:
                        display = display[:28] + "…"

                    folium.Marker(
                        [centroid.y, centroid.x],
                        icon=folium.DivIcon(
                            html=f'<div style="font-size:10px; font-weight:bold; color:#2c3e50; '
                            f"white-space:nowrap; background:rgba(255,255,255,0.85); "
                            f"padding:2px 5px; border-radius:3px; border:1px solid {color}; "
                            f'pointer-events:none; transform:translate(-50%,-50%);">'
                            f"{display}</div>",
                            icon_size=(0, 0),
                            icon_anchor=(0, 0),
                        ),
                    ).add_to(fg_named_buildings)
            except Exception:
                continue

    # --- Amenities ---
    amenity_icons = {
        "cafe": ("coffee", "green"),
        "restaurant": ("cutlery", "orange"),
        "bar": ("glass", "purple"),
        "pharmacy": ("plus-square", "red"),
        "bank": ("credit-card", "darkblue"),
        "atm": ("credit-card", "darkblue"),
        "library": ("book", "blue"),
        "hospital": ("hospital-o", "red"),
        "police": ("shield", "darkblue"),
        "post_office": ("envelope", "cadetblue"),
        "food_court": ("cutlery", "orange"),
        "university": ("graduation-cap", "blue"),
        "social_facility": ("users", "cadetblue"),
        "veterinary": ("paw", "green"),
    }

    for _, row in amenities.iterrows():
        aname = row.get("name", None)
        atype = row.get("amenity", "?")
        if not aname:
            continue

        geom = row.geometry
        if geom is None:
            continue
        pt = geom.centroid

        icon_name, icon_color = amenity_icons.get(atype, ("info-sign", "gray"))

        folium.Marker(
            [pt.y, pt.x],
            popup=f"<b>{aname}</b><br>{atype}",
            tooltip=f"{aname} ({atype})",
            icon=folium.Icon(color=icon_color, icon=icon_name, prefix="fa"),
        ).add_to(fg_amenities)

    # --- Transit ---
    transit_icons = {
        "station": ("train", "darkblue"),
        "stop_position": ("bus", "blue"),
        "platform": ("bus", "cadetblue"),
    }

    transit_placed = set()
    for _, row in transit.iterrows():
        tname = row.get("name", None)
        ttype = row.get("public_transport", "?")
        if not tname:
            continue

        key = (tname, ttype)
        if key in transit_placed:
            continue
        transit_placed.add(key)

        geom = row.geometry
        if geom is None:
            continue
        pt = geom.centroid

        icon_name, icon_color = transit_icons.get(ttype, ("map-marker", "blue"))

        folium.Marker(
            [pt.y, pt.x],
            popup=f"<b>{tname}</b><br>{ttype}",
            tooltip=f"🚌 {tname}",
            icon=folium.Icon(color=icon_color, icon=icon_name, prefix="fa"),
        ).add_to(fg_transit)

    # --- Campus markers ---
    campuses = [
        ("🏛️ South Campus (Güney Yerleşkesi)", 41.0834, 29.0510, "blue"),
        ("🏛️ North Campus (Kuzey Yerleşkesi)", 41.0869, 29.0443, "green"),
        ("🏛️ Hisar Campus", 41.0890, 29.0510, "orange"),
        ("🏛️ Uçaksavar Campus", 41.0854, 29.0401, "red"),
    ]
    for name, lat, lon, color in campuses:
        folium.Marker(
            [lat, lon],
            popup=name,
            tooltip=name,
            icon=folium.Icon(color=color, icon="university", prefix="fa"),
        ).add_to(fg_campuses)

    # --- Add all groups ---
    fg_buildings.add_to(m)
    fg_roads.add_to(m)
    fg_footway.add_to(m)
    fg_steps.add_to(m)
    fg_road_names.add_to(m)
    fg_named_buildings.add_to(m)
    fg_amenities.add_to(m)
    fg_transit.add_to(m)
    fg_campuses.add_to(m)

    # Layer control
    folium.LayerControl(collapsed=False).add_to(m)

    # Minimap
    plugins.MiniMap(toggle_display=True).add_to(m)

    # Fullscreen button
    plugins.Fullscreen().add_to(m)

    # Legend
    legend_html = """
    <div style="position:fixed; bottom:30px; left:30px; z-index:1000;
         background:white; padding:14px 16px; border-radius:8px; border:2px solid #ccc;
         font-size:12px; line-height:1.7; box-shadow:2px 2px 8px rgba(0,0,0,0.3);
         max-height:300px; overflow-y:auto;">
    <b style="font-size:14px;">Boğaziçi University</b><br>
    <b>Campus Digital Twin</b><br>
    <hr style="margin:4px 0;">
    <span style="color:#e74c3c;">━━━</span> Steps/stairs (54)<br>
    <span style="color:#2ecc71;">━━━</span> Footways (372)<br>
    <span style="color:#27ae60;">━━━</span> Paths (14)<br>
    <span style="color:#7f8c8d;">━━━</span> Residential (597)<br>
    <span style="color:#f39c12;">━━━</span> Tertiary/Secondary<br>
    <span style="color:#d35400;">━━━</span> Primary roads<br>
    <hr style="margin:4px 0;">
    <span style="background:#3498db; color:white; padding:1px 4px; border-radius:2px;">■</span> University bldg<br>
    <span style="background:#9b59b6; color:white; padding:1px 4px; border-radius:2px;">■</span> Dormitory<br>
    <span style="background:#dfe6e9; padding:1px 4px; border-radius:2px;">■</span> Other building<br>
    <hr style="margin:4px 0;">
    <b>671</b> nodes · <b>1,696</b> edges<br>
    <b>1,164</b> buildings · <b>70</b> named<br>
    <b>111</b> named roads · <b>132</b> amenities
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))

    output_path = Path("analysis/figures/campus_map.html")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    m.save(str(output_path))
    print(f"\nSaved to {output_path}")
    print(f"Open: file://{output_path.resolve()}")


if __name__ == "__main__":
    main()
