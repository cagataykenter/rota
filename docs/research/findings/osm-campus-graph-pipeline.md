# OSM Data Extraction & Weighted Graph Pipeline for Campus Routing

> Research compiled: 2026-03-03
> Target: Rota thesis — psychometric campus routing simulation
> OSMnx version: 2.1.0 (released 2026-02-16)

---

## 1. OSMnx Library — Current Best Practices (v2.0+)

### 1.1 API Changes in v2.0+ (Breaking)

OSMnx 2.0 introduced significant breaking changes from v1.x. Key migrations:

- **bbox format**: No longer `north, south, east, west` as separate params. Now a single `bbox` tuple: `(left, bottom, right, top)` i.e., `(west, south, east, north)` in EPSG:4326.
- **`geometries_from_*`** renamed to **`features_from_*`** in the `features` module.
- Full type annotations throughout the package.
- `useful_tags_way` and `useful_tags_node` remain configurable via `ox.settings`.

### 1.2 Defining a Campus Bounding Box or Polygon

**Option A: Bounding box (simplest)**

```python
import osmnx as ox

# bbox = (west, south, east, north) in EPSG:4326
# Bogazici University — all 4 campuses (South, North, Hisar, Ucaksavar)
# in the Bebek/Hisarüstü area of Istanbul
bogazici_bbox = (29.035, 41.074, 29.060, 41.093)

G_walk = ox.graph_from_bbox(bogazici_bbox, network_type="walk")
```

**Option B: Custom polygon from coordinates**

```python
from shapely.geometry import Polygon

# Define campus boundary as a polygon (lon, lat pairs)
campus_coords = [
    (29.035, 41.074),
    (29.060, 41.074),
    (29.060, 41.093),
    (29.035, 41.093),
    (29.035, 41.074),
]
campus_polygon = Polygon(campus_coords)

G_walk = ox.graph_from_polygon(campus_polygon, network_type="walk")
```

**Option C: From OSM place name (if campus has an `amenity=university` relation)**

```python
# Works if the campus has a named OSM relation/area
G_walk = ox.graph_from_place(
    "Bogazici University",
    network_type="walk",
)
```

**Option D: From center point + radius**

```python
# (lat, lon) center point + distance in meters
G_walk = ox.graph_from_point(
    center_point=(41.083, 29.048),  # Bogazici University approximate center
    dist=1200,  # 1.2km radius to cover all 4 campuses
    network_type="walk",
)
```

### 1.3 Downloading Networks by Mode

OSMnx `network_type` parameter options:

| network_type | Description | Use case |
|---|---|---|
| `"walk"` | All streets/paths pedestrians can use. Ignores one-way directionality. | Primary campus pedestrian graph |
| `"bike"` | All streets/paths cyclists can use. | Cycling/scooter layer |
| `"drive"` | All drivable public streets (no service roads). | Vehicle routing |
| `"drive_service"` | Drivable streets including service roads. | Shuttle routes |
| `"all"` | All non-private OSM streets and paths. | Full campus network |

```python
# Download each network type separately
G_walk = ox.graph_from_bbox(campus_bbox, network_type="walk")
G_bike = ox.graph_from_bbox(campus_bbox, network_type="bike")
G_drive = ox.graph_from_bbox(campus_bbox, network_type="drive_service")
```

### 1.4 Custom Overpass QL Filters

For fine-grained control over which OSM highway types to include:

```python
# Pedestrian-only: footways, paths, steps, pedestrian areas, living streets
pedestrian_filter = (
    '["highway"~"footway|path|pedestrian|steps|living_street|track|'
    'residential|service|unclassified"]'
)

G_ped = ox.graph_from_bbox(
    campus_bbox,
    custom_filter=pedestrian_filter,
    retain_all=True,  # Keep disconnected components
)
```

### 1.5 Getting Building Footprints

Buildings are not part of the network graph. Retrieve them separately as GeoDataFrames:

```python
# All buildings in the campus bbox
buildings = ox.features_from_bbox(campus_bbox, tags={"building": True})

# Specific building types
academic_buildings = ox.features_from_bbox(
    campus_bbox,
    tags={"building": ["university", "school", "college", "public"]},
)

# Amenities (cafeterias, libraries, etc.)
amenities = ox.features_from_bbox(
    campus_bbox,
    tags={"amenity": ["library", "cafe", "restaurant", "parking"]},
)
```

To use building centroids as graph nodes (for the Digital Twin model):

```python
import geopandas as gpd
from shapely.geometry import Point

# Get centroids of building polygons
building_centroids = buildings.copy()
building_centroids["geometry"] = buildings.geometry.centroid

# Snap each building centroid to nearest graph node
for idx, row in building_centroids.iterrows():
    nearest_node = ox.nearest_nodes(
        G_walk,
        X=row.geometry.x,
        Y=row.geometry.y,
    )
    building_centroids.at[idx, "nearest_graph_node"] = nearest_node
```

### 1.6 Configuring Extra OSM Tags

By default, OSMnx retains limited edge attributes. To capture surface, covered, lit, etc.:

```python
import osmnx as ox

# MUST be set BEFORE downloading the graph
ox.settings.useful_tags_way += [
    "surface",
    "covered",
    "lit",
    "incline",
    "width",
    "smoothness",
    "wheelchair",
    "foot",
    "bicycle",
    "tactile_paving",
]

# Now download — edges will include these attributes where tagged in OSM
G_walk = ox.graph_from_bbox(campus_bbox, network_type="walk")
```

Default `useful_tags_way`:
```
["access", "area", "bridge", "est_width", "highway", "junction",
 "landuse", "lanes", "maxspeed", "name", "oneway", "ref",
 "service", "tunnel", "width"]
```

---

## 2. Istanbul University Campus OSM Coverage Assessment

### 2.1 Overpass API Query Results (2026-03-03)

Pedestrian ways count (`highway=footway|path|steps`) in campus bounding boxes:

| Campus | Bbox (W,S,E,N) | Pedestrian Ways | Steps | Buildings | Assessment |
|---|---|---|---|---|---|
| **Bogazici (all 4)** | 29.036, 41.078, 29.057, 41.092 | **~201** | **49** | ~1,225 | **Selected** — steep terrain ideal for thesis |
| ITU Maslak | 29.010, 41.098, 29.045, 41.115 | ~332 | ~10 | ~1,317 | Good coverage, flat terrain |
| Sabanci (Tuzla) | 29.365, 40.889, 29.385, 40.905 | ~192 | — | — | Suburban |
| Koc (Sariyer) | 29.065, 41.174, 29.085, 41.188 | ~7 | — | — | Very poor |

**Bogazici detailed breakdown** (from Overpass API, 2026-03-03):
- 138 footways, 49 stairways, 13 paths, 1 pedestrian zone
- 177 residential streets, 78 service roads — total ~610 highway ways
- 1,164 buildings (23 university, 5 dormitory, 69 named)
- 24 barriers, 12 crossings
- F4 Funicular: 116m elevation gain over 791m (14.25% grade)

### 2.2 Analysis & Campus Selection

**Bogazici University** is the selected campus (user requirement). Key characteristics:
- ~184 pedestrian ways mapped in OSM (moderate coverage, supplementable with field survey)
- Steep Bosphorus hillside: 0–120m elevation range with many stairs/steps
- The dramatic terrain makes it ideal for psychometric routing — elevation avoidance is a genuine personality-dependent preference
- 4 sub-campuses: South (historic, Bebek), North (Hisarüstü), Hisar, Ucaksavar
- Well-connected to Istanbul public transit (bus stops along Bebek road, nearby metro)

**Compared to other campuses**: ITU Maslak has better OSM coverage (332 ways) but flatter terrain. Sabanci is suburban. Koc has almost no mapping. Bogazici's elevation diversity is a stronger asset for this thesis than ITU's path count.

### 2.3 Target Campus: Bogazici University

Coordinates for code:
```python
# Bogazici University — all 4 campuses
BOGAZICI_CENTER = (41.083, 29.048)  # (lat, lon)
BOGAZICI_BBOX = (29.035, 41.074, 29.060, 41.093)  # (west, south, east, north)
BOGAZICI_RADIUS_M = 1200  # meters from center to cover all campuses

# Sub-campus approximate centers (for O-D pair selection)
SOUTH_CAMPUS_CENTER = (41.078, 29.050)   # Historic campus, Bebek
NORTH_CAMPUS_CENTER = (41.088, 29.047)   # Hisarüstü
HISAR_CAMPUS_CENTER = (41.083, 29.049)   # Between South and North
UCAKSAVAR_CAMPUS_CENTER = (41.085, 29.044)  # Adjacent area
```

### 2.4 Improving Coverage: Manual Mapping Strategy

Bogazici coverage will benefit from supplemental mapping:

1. **Map on OSM directly**: Use iD editor or JOSM with Bing/Mapbox aerial imagery
2. **Focus on**: `highway=footway`, `highway=steps`, `highway=path` with tags:
   - `surface=*` (asphalt, paving_stones, gravel, etc.)
   - `covered=yes/no`
   - `lit=yes/no`
   - `width=*`
   - `incline=*` (up, down, percentage)
3. **Timeline**: Allow 2-3 days for thorough campus mapping
4. **Benefit**: Contributes to OSM and creates high-quality thesis dataset
5. **Note**: OSM changes propagate to Overpass API within minutes

---

## 3. Edge Attributes for Psychometric Routing

### 3.1 Walking Time (from distance + speed)

**Basic flat-terrain calculation:**

```python
WALK_SPEED_KMH = 4.5  # average adult walking speed
WALK_SPEED_MS = WALK_SPEED_KMH / 3.6  # 1.25 m/s

for u, v, k, data in G_walk.edges(keys=True, data=True):
    data["walk_time_s"] = data["length"] / WALK_SPEED_MS
```

**Slope-adjusted using Tobler's Hiking Function:**

```python
import numpy as np

def tobler_speed_kmh(grade: float) -> float:
    """Tobler's hiking function: speed in km/h given grade (rise/run).

    W = 6 * exp(-3.5 * |S + 0.05|)
    - Max speed ~6 km/h at -2.86 degrees (slight downhill)
    - Flat terrain: ~5 km/h
    - Asymmetric: downhill is generally faster
    """
    return 6.0 * np.exp(-3.5 * abs(grade + 0.05))

def tobler_speed_ms(grade: float) -> float:
    return tobler_speed_kmh(grade) / 3.6

# After elevation + grade have been added to graph:
for u, v, k, data in G_walk.edges(keys=True, data=True):
    grade = data.get("grade", 0.0)
    speed = tobler_speed_ms(grade)
    speed = max(speed, 0.3)  # floor at 0.3 m/s to avoid division issues
    data["walk_time_s"] = data["length"] / speed
```

### 3.2 Elevation Gain

```python
# After add_node_elevations_raster and add_edge_grades:
for u, v, k, data in G_walk.edges(keys=True, data=True):
    u_elev = G_walk.nodes[u].get("elevation", 0)
    v_elev = G_walk.nodes[v].get("elevation", 0)
    elev_diff = v_elev - u_elev
    data["elevation_gain"] = max(0, elev_diff)  # only uphill
    data["elevation_loss"] = max(0, -elev_diff)  # only downhill
    data["elevation_change_abs"] = abs(elev_diff)
```

### 3.3 Surface Type

OSM `surface=*` tag values relevant to campus paths:

| Tag Value | Walking Comfort | Speed Multiplier |
|---|---|---|
| `asphalt` | Excellent | 1.0 |
| `paved` | Excellent | 1.0 |
| `concrete` | Good | 0.95 |
| `paving_stones` | Good | 0.90 |
| `cobblestone` | Moderate | 0.80 |
| `gravel` | Moderate | 0.75 |
| `dirt` | Poor | 0.65 |
| `grass` | Poor | 0.60 |
| `mud` | Very poor | 0.40 |
| (missing/None) | Assume paved | 0.95 |

```python
SURFACE_SPEED_MULTIPLIER = {
    "asphalt": 1.0,
    "paved": 1.0,
    "concrete": 0.95,
    "paving_stones": 0.90,
    "sett": 0.85,
    "cobblestone": 0.80,
    "gravel": 0.75,
    "compacted": 0.80,
    "fine_gravel": 0.80,
    "dirt": 0.65,
    "earth": 0.65,
    "grass": 0.60,
    "mud": 0.40,
    "sand": 0.50,
}

for u, v, k, data in G_walk.edges(keys=True, data=True):
    surface = data.get("surface", None)
    if isinstance(surface, list):
        surface = surface[0]  # OSMnx may return list for multi-tagged
    multiplier = SURFACE_SPEED_MULTIPLIER.get(surface, 0.95)
    data["surface_multiplier"] = multiplier
    data["surface_type"] = surface or "unknown"
```

### 3.4 is_covered (Covered Walkways)

OSM tag: `covered=yes` on `highway=footway` or `highway=pedestrian` ways.

```python
for u, v, k, data in G_walk.edges(keys=True, data=True):
    covered_val = data.get("covered", None)
    # Handle various possible values
    data["is_covered"] = covered_val in ("yes", "partial", True, "true")
```

**Note**: Coverage of the `covered` tag on Turkish campuses is likely very sparse. For the thesis, consider:
1. Manual OSM mapping of covered walkways on the target campus
2. Satellite imagery analysis to identify covered corridors
3. Cross-referencing with campus facility maps

### 3.5 scenic_score — Methodology

There is no single OSM tag for "scenicness." This must be computed from multiple signals:

**Approach: Multi-factor scoring (0-1 scale)**

```python
import geopandas as gpd
from shapely.geometry import LineString
from shapely.ops import unary_union

def compute_scenic_score(
    G,
    green_spaces: gpd.GeoDataFrame,
    water_features: gpd.GeoDataFrame,
    buildings: gpd.GeoDataFrame,
    buffer_m: float = 50.0,
) -> None:
    """Annotate edges with scenic_score based on proximity to green/water/views.

    Components:
    - green_proximity: Fraction of edge within buffer_m of green space (0-1)
    - water_proximity: Fraction of edge within buffer_m of water features (0-1)
    - openness: Inverse of building density near edge (0-1)
    - tree_canopy: Presence of tree-lined paths from OSM (binary 0/1)

    Final score: weighted average of components.
    """
    # Project everything to a local UTM for meter-based buffers
    # UTM zone 35N for Istanbul
    crs_utm = "EPSG:32635"

    green_utm = green_spaces.to_crs(crs_utm)
    water_utm = water_features.to_crs(crs_utm)
    buildings_utm = buildings.to_crs(crs_utm)

    green_union = unary_union(green_utm.geometry)
    water_union = unary_union(water_utm.geometry) if len(water_utm) > 0 else None

    nodes, edges = ox.graph_to_gdfs(G)
    edges_utm = edges.to_crs(crs_utm)

    for idx, row in edges_utm.iterrows():
        u, v, k = idx
        edge_geom = row.geometry
        edge_buffer = edge_geom.buffer(buffer_m)
        edge_len = edge_geom.length

        # Green proximity
        if green_union and not green_union.is_empty:
            green_intersection = edge_geom.buffer(buffer_m).intersection(green_union)
            green_score = min(green_intersection.area / edge_buffer.area, 1.0)
        else:
            green_score = 0.0

        # Water proximity
        if water_union and not water_union.is_empty:
            water_nearby = edge_geom.distance(water_union) < buffer_m
            water_score = 1.0 if water_nearby else 0.0
        else:
            water_score = 0.0

        # Openness (inverse building density)
        buildings_in_buffer = buildings_utm[
            buildings_utm.geometry.intersects(edge_buffer)
        ]
        building_area = sum(
            b.intersection(edge_buffer).area
            for b in buildings_in_buffer.geometry
        )
        building_density = min(building_area / edge_buffer.area, 1.0)
        openness_score = 1.0 - building_density

        # Tree-lined indicator from OSM tags
        tree_tags = G[u][v][k].get("tree_lined", None)
        tree_score = 1.0 if tree_tags in ("yes", "both", "right", "left") else 0.0

        # Weighted combination
        scenic = (
            0.40 * green_score
            + 0.25 * water_score
            + 0.20 * openness_score
            + 0.15 * tree_score
        )

        G[u][v][k]["scenic_score"] = round(scenic, 3)
        G[u][v][k]["green_score"] = round(green_score, 3)
        G[u][v][k]["water_score"] = round(water_score, 3)
        G[u][v][k]["openness_score"] = round(openness_score, 3)
```

**Alternative: NDVI from satellite imagery**

For higher fidelity, use Sentinel-2 NDVI rasters:
1. Download Sentinel-2 tile covering campus (10m resolution)
2. Compute NDVI = (B8 - B4) / (B8 + B4)
3. For each edge, sample NDVI values along the edge geometry
4. Mean NDVI > 0.3 indicates significant vegetation

This is more work but produces a more defensible "scenic" metric for the thesis.

**Downloading green space and water features for the scoring:**

```python
# Green spaces
green_spaces = ox.features_from_bbox(
    campus_bbox,
    tags={
        "leisure": ["park", "garden", "nature_reserve"],
        "landuse": ["grass", "forest", "meadow", "recreation_ground"],
        "natural": ["wood", "grassland", "scrub"],
    },
)

# Water features
water = ox.features_from_bbox(
    campus_bbox,
    tags={
        "natural": ["water", "coastline"],
        "waterway": True,
        "water": True,
    },
)
```

---

## 4. Elevation Data Integration

### 4.1 Data Sources for Istanbul

| Source | Resolution | Coverage | Format | Access |
|---|---|---|---|---|
| **SRTM GL1** | 30m (~1 arc-second) | 56S-60N (covers Istanbul) | GeoTIFF (.hgt) | Free, NASA Earthdata login |
| **Copernicus GLO-30** | 30m | Global | GeoTIFF | Free, Copernicus license |
| **ASTER GDEM v3** | 30m | 83S-83N | GeoTIFF | Free, NASA Earthdata |
| **OpenTopography** | Various | Global | GeoTIFF | Free with API key |

**Recommended for Rota thesis: SRTM GL1** via OpenTopography (simplest download).

### 4.2 Downloading SRTM for Istanbul

Istanbul spans SRTM tiles: `N41E029.hgt` (covers Bogazici University and surrounding area).

```bash
# Option 1: OpenTopography (requires free API key)
# Visit: https://portal.opentopography.org/raster?opentopoID=OTSRTM.082015.4326.1
# Draw bounding box around Istanbul, download GeoTIFF

# Option 2: Direct tile download
# Visit: https://dwtkns.com/srtm30m/
# Click tile covering Istanbul (N41E029)
# Requires NASA Earthdata login (free)

# Option 3: AWS S3 (no auth needed for Copernicus)
# aws s3 cp s3://copernicus-dem-30m/Copernicus_DSM_COG_10_N41_00_E029_00_DEM/ . --no-sign-request --recursive
```

Place downloaded file at: `data/elevation/N41E029.tif`

### 4.3 Adding Elevation to Nodes with OSMnx

```python
import osmnx as ox

# Download the graph
G = ox.graph_from_bbox(BOGAZICI_BBOX, network_type="walk")

# Add elevation from local raster (SRTM GeoTIFF)
G = ox.elevation.add_node_elevations_raster(
    G,
    filepath="data/elevation/N41E029.tif",
    cpus=1,  # use 1 for small campus-scale graphs
)

# Compute edge grades (slope = rise / run)
G = ox.elevation.add_edge_grades(G, add_absolute=True)
```

After this, each node has: `G.nodes[node_id]["elevation"]` (meters)
Each edge has: `G[u][v][k]["grade"]` (signed, rise/run) and `G[u][v][k]["grade_abs"]` (unsigned).

### 4.4 Alternative: Open Topo Data API (no local file needed)

```python
# Override the elevation URL template to use Open Topo Data
# (free, no API key, 1 req/sec rate limit)
original_url = ox.settings.elevation_url_template
ox.settings.elevation_url_template = (
    "https://api.opentopodata.org/v1/srtm30m?locations={locations}"
)

G = ox.elevation.add_node_elevations_google(
    G,
    batch_size=100,
    pause=1.0,  # respect rate limit
)
G = ox.elevation.add_edge_grades(G, add_absolute=True)

# Restore original
ox.settings.elevation_url_template = original_url
```

### 4.5 Istanbul-Specific Elevation Considerations

- **Bogazici University (target)**: Dramatic terrain. ~0m (Bosphorus shore) to ~120m (hilltop). `grade_abs` values will regularly exceed 0.10 (10% grade). Steps/stairs are common between South and North campuses. This terrain variation is a major asset for psychometric routing — elevation avoidance is a genuine personality-dependent preference.
- **SRTM at 30m resolution**: Adequate for campus-scale routing. Individual buildings are not resolved, but terrain trends are captured well.
- **DEM vs DSM**: SRTM is a DSM (includes building/tree heights). Copernicus GLO-30 provides a more refined DSM. For pedestrian routing, the difference is minimal at campus scale since paths are at ground level.

### 4.6 Grade-Based Impedance for the Cost Function

```python
import numpy as np

def compute_grade_impedance(
    G,
    grade_penalty_factor: float = 3.0,
) -> None:
    """Add grade-based impedance to all edges.

    Uses quadratic penalty: impedance = length * (1 + factor * grade^2)
    This penalizes steep segments more than flat ones.
    """
    for u, v, k, data in G.edges(keys=True, data=True):
        grade = data.get("grade", 0.0)
        grade_abs = abs(grade)
        length = data["length"]

        # Quadratic impedance
        data["grade_impedance"] = length * (1 + grade_penalty_factor * grade_abs**2)

        # Tobler-based travel time (more physically grounded)
        speed = max(tobler_speed_ms(grade), 0.3)
        data["walk_time_tobler_s"] = length / speed

        # Elevation cost component for the psychometric cost function
        # Normalized: grade_abs is typically 0-0.15 for campus paths
        data["elevation_cost"] = min(grade_abs / 0.15, 1.0)
```

---

## 5. Multi-Modal Layer Architecture

### 5.1 Design Pattern: Mode-Tagged Edges on a Single Graph

Rather than separate graphs per mode, use a single `MultiDiGraph` with `mode` attribute on edges:

```python
import networkx as nx

# Start with walk graph as base
G_multi = G_walk.copy()

# Tag all existing edges as walk-capable
for u, v, k, data in G_multi.edges(keys=True, data=True):
    data["modes"] = {"walk"}
    data["walk_time_s"] = data.get("walk_time_s", data["length"] / 1.25)

# Add bike capability to eligible edges
G_bike = ox.graph_from_bbox(campus_bbox, network_type="bike")
for u, v, k, data in G_bike.edges(keys=True, data=True):
    if G_multi.has_edge(u, v):
        # Edge exists — add bike mode
        for key in G_multi[u][v]:
            G_multi[u][v][key]["modes"].add("bike")
            G_multi[u][v][key]["bike_time_s"] = data["length"] / 4.2  # ~15 km/h
    else:
        # Bike-only edge (e.g., bike lane)
        data["modes"] = {"bike"}
        data["bike_time_s"] = data["length"] / 4.2
        data["walk_time_s"] = float("inf")  # not walkable
        G_multi.add_edge(u, v, **data)
```

### 5.2 Scooter Zones

```python
# E-scooter: similar to bike but with geofenced zones
SCOOTER_SPEED_MS = 5.56  # 20 km/h (typical campus speed limit)

# Define scooter-allowed zone as polygon
scooter_zone = Polygon([...])  # from campus regulations

nodes, edges = ox.graph_to_gdfs(G_multi)
edges_in_zone = edges[edges.geometry.within(scooter_zone)]

for idx in edges_in_zone.index:
    u, v, k = idx
    G_multi[u][v][k]["modes"].add("scooter")
    G_multi[u][v][k]["scooter_time_s"] = (
        G_multi[u][v][k]["length"] / SCOOTER_SPEED_MS
    )
```

### 5.3 Shuttle Routes (Time-Dependent Edges)

Shuttle routes are **synthetic edges** not from OSM:

```python
from dataclasses import dataclass

@dataclass
class ShuttleRoute:
    route_id: str
    stops: list[int]  # ordered list of graph node IDs
    departure_times: list[int]  # seconds from midnight
    travel_times: list[int]  # seconds between consecutive stops
    frequency_min: int  # minutes between departures (if regular)

# Example: Bogazici campus shuttle (South ↔ North)
campus_shuttle = ShuttleRoute(
    route_id="bogazici_south_north_1",
    stops=[101, 205, 310, 412, 101],  # node IDs (snapped to graph)
    departure_times=[8*3600 + m*60*15 for m in range(48)],  # every 15 min, 8am-8pm
    travel_times=[120, 180, 150, 200],  # seconds between consecutive stops
    frequency_min=15,
)

def add_shuttle_edges(G: nx.MultiDiGraph, route: ShuttleRoute) -> None:
    """Add shuttle route as directed edges between consecutive stops."""
    for i in range(len(route.stops) - 1):
        u = route.stops[i]
        v = route.stops[i + 1]
        G.add_edge(
            u, v,
            modes={"shuttle"},
            shuttle_route=route.route_id,
            shuttle_travel_time_s=route.travel_times[i],
            shuttle_frequency_min=route.frequency_min,
            shuttle_departures=route.departure_times,
            walk_time_s=float("inf"),  # can't walk on shuttle-only edge
            length=0,  # virtual edge, no physical distance for cost calc
        )

add_shuttle_edges(G_multi, campus_shuttle)
```

### 5.4 Mode Transfer Nodes

At shuttle stops, agents can switch modes. Model this with transfer edges:

```python
SHUTTLE_WAIT_TIME_S = 450  # average wait = half the headway (15 min / 2)
MODE_SWITCH_PENALTY_S = 30  # time to board/alight

def add_transfer_edges(G: nx.MultiDiGraph, shuttle_stops: list[int]) -> None:
    """Add zero-length transfer edges at shuttle stops.

    These represent the cost of switching between walk and shuttle modes.
    """
    for stop_node in shuttle_stops:
        # Create a virtual "shuttle platform" node
        platform_node = f"shuttle_{stop_node}"
        G.add_node(
            platform_node,
            x=G.nodes[stop_node]["x"],
            y=G.nodes[stop_node]["y"],
            is_transfer=True,
        )

        # Walk -> shuttle (includes average wait time)
        G.add_edge(
            stop_node,
            platform_node,
            modes={"transfer"},
            transfer_time_s=SHUTTLE_WAIT_TIME_S + MODE_SWITCH_PENALTY_S,
            length=0,
        )

        # Shuttle -> walk (just alighting time)
        G.add_edge(
            platform_node,
            stop_node,
            modes={"transfer"},
            transfer_time_s=MODE_SWITCH_PENALTY_S,
            length=0,
        )
```

### 5.5 Time-Dependent Edge Weights

For shuttle edges, the weight depends on departure time:

```python
from bisect import bisect_left

def shuttle_wait_time(
    departures: list[int],
    current_time_s: int,
) -> int:
    """Compute wait time until next shuttle departure.

    Args:
        departures: Sorted list of departure times (seconds from midnight).
        current_time_s: Current time (seconds from midnight).

    Returns:
        Wait time in seconds. Returns large value if no more departures today.
    """
    idx = bisect_left(departures, current_time_s)
    if idx >= len(departures):
        return 86400  # no more departures today
    return departures[idx] - current_time_s
```

---

## 6. Complete Code Example

### 6.1 Full Pipeline: Download Campus, Add Elevation, Create Weighted Graph

```python
"""Campus graph pipeline for Rota thesis.

Downloads OSM data for a campus, adds elevation, computes edge weights,
and prepares a weighted NetworkX MultiDiGraph for A* pathfinding.

Requirements:
    pip install osmnx>=2.0 networkx geopandas rasterio shapely numpy
    Download SRTM tile to: data/elevation/N41E029.tif
"""

from __future__ import annotations

import json
from math import radians, sin, cos, sqrt, atan2
from pathlib import Path

import geopandas as gpd
import networkx as nx
import numpy as np
import osmnx as ox

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# Bogazici University — all 4 campuses
CAMPUS_NAME = "Bogazici University"
CAMPUS_BBOX = (29.035, 41.074, 29.060, 41.093)  # (west, south, east, north)
CAMPUS_CENTER = (41.083, 29.048)  # (lat, lon)

# File paths
DEM_PATH = Path("data/elevation/N41E029.tif")
GRAPH_OUTPUT = Path("data/campus/campus_graph.graphml")
GRAPH_JSON_OUTPUT = Path("data/campus/campus_graph.json")

# Walking parameters
WALK_SPEED_FLAT_MS = 1.25  # 4.5 km/h
GRADE_PENALTY_FACTOR = 3.0

# ---------------------------------------------------------------------------
# Step 0: Configure OSMnx to capture extra tags
# ---------------------------------------------------------------------------

ox.settings.useful_tags_way += [
    "surface",
    "covered",
    "lit",
    "incline",
    "smoothness",
    "wheelchair",
    "foot",
    "bicycle",
    "tactile_paving",
]

# ---------------------------------------------------------------------------
# Step 1: Download pedestrian network
# ---------------------------------------------------------------------------

print(f"[1/7] Downloading pedestrian network for {CAMPUS_NAME}...")
G = ox.graph_from_bbox(
    CAMPUS_BBOX,
    network_type="walk",
    simplify=True,
    retain_all=True,
    truncate_by_edge=True,
)
print(f"       Nodes: {G.number_of_nodes()}, Edges: {G.number_of_edges()}")

# ---------------------------------------------------------------------------
# Step 2: Download building footprints
# ---------------------------------------------------------------------------

print("[2/7] Downloading building footprints...")
buildings = ox.features_from_bbox(CAMPUS_BBOX, tags={"building": True})
print(f"       Buildings: {len(buildings)}")

# Also get green spaces and water for scenic scoring
green_spaces = ox.features_from_bbox(
    CAMPUS_BBOX,
    tags={
        "leisure": ["park", "garden"],
        "landuse": ["grass", "forest", "meadow"],
        "natural": ["wood", "grassland"],
    },
)
water = ox.features_from_bbox(
    CAMPUS_BBOX,
    tags={"natural": ["water"], "waterway": True},
)
print(f"       Green spaces: {len(green_spaces)}, Water features: {len(water)}")

# ---------------------------------------------------------------------------
# Step 3: Add elevation data
# ---------------------------------------------------------------------------

print("[3/7] Adding elevation data...")
if DEM_PATH.exists():
    G = ox.elevation.add_node_elevations_raster(G, str(DEM_PATH), cpus=1)
    G = ox.elevation.add_edge_grades(G, add_absolute=True)
    print("       Elevation added from local SRTM raster.")
else:
    print("       WARNING: DEM file not found. Using Open Topo Data API...")
    original_url = ox.settings.elevation_url_template
    ox.settings.elevation_url_template = (
        "https://api.opentopodata.org/v1/srtm30m?locations={locations}"
    )
    G = ox.elevation.add_node_elevations_google(G, batch_size=100, pause=1.0)
    G = ox.elevation.add_edge_grades(G, add_absolute=True)
    ox.settings.elevation_url_template = original_url
    print("       Elevation added from Open Topo Data API.")

# Print elevation stats
elevations = [d.get("elevation", 0) for _, d in G.nodes(data=True)]
print(f"       Elevation range: {min(elevations):.0f}m - {max(elevations):.0f}m")

# ---------------------------------------------------------------------------
# Step 4: Compute walking time (Tobler's hiking function)
# ---------------------------------------------------------------------------

print("[4/7] Computing slope-adjusted walking times (Tobler)...")

def tobler_speed_ms(grade: float) -> float:
    """Tobler hiking function: walking speed in m/s given grade (rise/run)."""
    return (6.0 * np.exp(-3.5 * abs(grade + 0.05))) / 3.6

for u, v, k, data in G.edges(keys=True, data=True):
    grade = data.get("grade", 0.0)
    speed = max(tobler_speed_ms(grade), 0.3)  # floor to avoid div/0
    length = data["length"]

    data["walk_time_s"] = length / speed
    data["elevation_gain"] = max(0, data.get("grade", 0) * length)
    data["elevation_loss"] = max(0, -data.get("grade", 0) * length)
    data["grade_impedance"] = length * (1 + GRADE_PENALTY_FACTOR * abs(grade) ** 2)

# ---------------------------------------------------------------------------
# Step 5: Annotate surface and covered attributes
# ---------------------------------------------------------------------------

print("[5/7] Annotating surface type and covered status...")

SURFACE_MULTIPLIER = {
    "asphalt": 1.0, "paved": 1.0, "concrete": 0.95,
    "paving_stones": 0.90, "sett": 0.85, "cobblestone": 0.80,
    "gravel": 0.75, "compacted": 0.80, "fine_gravel": 0.80,
    "dirt": 0.65, "grass": 0.60, "mud": 0.40, "sand": 0.50,
}

for u, v, k, data in G.edges(keys=True, data=True):
    # Surface
    surface = data.get("surface", None)
    if isinstance(surface, list):
        surface = surface[0]
    data["surface_type"] = surface or "unknown"
    data["surface_multiplier"] = SURFACE_MULTIPLIER.get(surface, 0.95)

    # Covered
    covered = data.get("covered", None)
    data["is_covered"] = covered in ("yes", "partial", True)

    # Lit
    lit = data.get("lit", None)
    data["is_lit"] = lit in ("yes", True)

    # Adjust walk time for surface
    data["walk_time_adjusted_s"] = data["walk_time_s"] / data["surface_multiplier"]

# ---------------------------------------------------------------------------
# Step 6: Compute scenic scores
# ---------------------------------------------------------------------------

print("[6/7] Computing scenic scores...")

# Simplified scenic score (full version uses projected geometries)
nodes_gdf, edges_gdf = ox.graph_to_gdfs(G)
crs_utm = "EPSG:32635"  # UTM 35N for Istanbul

if len(green_spaces) > 0:
    green_utm = green_spaces.to_crs(crs_utm)
    edges_utm = edges_gdf.to_crs(crs_utm)

    from shapely.ops import unary_union

    green_union = unary_union(green_utm.geometry)
    SCENIC_BUFFER_M = 50.0

    for idx, row in edges_utm.iterrows():
        u, v, k = idx
        edge_geom = row.geometry
        if green_union and not green_union.is_empty:
            dist_to_green = edge_geom.distance(green_union)
            green_score = max(0, 1 - dist_to_green / SCENIC_BUFFER_M)
        else:
            green_score = 0.0
        G[u][v][k]["scenic_score"] = round(green_score, 3)
else:
    for u, v, k, data in G.edges(keys=True, data=True):
        data["scenic_score"] = 0.0

print("       Scenic scores computed.")

# ---------------------------------------------------------------------------
# Step 7: Normalize cost components for the psychometric cost function
# ---------------------------------------------------------------------------

print("[7/7] Normalizing cost components...")

# Collect ranges for normalization
all_times = [d["walk_time_adjusted_s"] for *_, d in G.edges(keys=True, data=True)]
all_distances = [d["length"] for *_, d in G.edges(keys=True, data=True)]
all_grades = [d.get("grade_abs", 0) for *_, d in G.edges(keys=True, data=True)]

max_time = max(all_times) if all_times else 1
max_dist = max(all_distances) if all_distances else 1
max_grade = max(all_grades) if all_grades else 1

for u, v, k, data in G.edges(keys=True, data=True):
    # Normalized [0,1] cost components for the psychometric cost function
    data["T_norm"] = data["walk_time_adjusted_s"] / max_time  # travel time
    data["D_norm"] = data["length"] / max_dist  # distance
    data["S_norm"] = data.get("scenic_score", 0.0)  # scenic (already 0-1)
    data["E_norm"] = data.get("grade_abs", 0) / max_grade if max_grade > 0 else 0  # elevation
    data["R_norm"] = 1.0  # reliability (default: fully reliable)
    data["K_norm"] = 0.0  # carbon (0 for walking)

print("       Done. Graph is ready for A* pathfinding.")
print(f"       Final graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

# ---------------------------------------------------------------------------
# A* Pathfinding Example
# ---------------------------------------------------------------------------

def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Haversine distance in meters between two (lat, lon) points."""
    R = 6_371_000
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return R * 2 * atan2(sqrt(a), sqrt(1 - a))

def heuristic_walk_time(n1: int, n2: int) -> float:
    """A* heuristic: straight-line distance / max walking speed."""
    lat1, lon1 = G.nodes[n1]["y"], G.nodes[n1]["x"]
    lat2, lon2 = G.nodes[n2]["y"], G.nodes[n2]["x"]
    return haversine_m(lat1, lon1, lat2, lon2) / WALK_SPEED_FLAT_MS

def psychometric_edge_cost(
    persona: tuple[float, float, float, float, float],
    edge_data: dict,
) -> float:
    """Compute persona-weighted edge cost.

    C(r, p) = w1*T + w2*D + w3*(1-S) + w4*E + w5*(1-R) + w6*K

    Args:
        persona: (N, O, E, C, A) each in [0, 1].
        edge_data: Edge attribute dict with T_norm, D_norm, etc.
    """
    n, o, e, c, a = persona
    w1 = 0.3 + 0.4 * n
    w2 = 0.1 + 0.2 * (1 - o)
    w3 = 0.05 + 0.35 * o
    w4 = 0.1 + 0.2 * n
    w5 = 0.1 + 0.4 * c
    w6 = 0.05 + 0.25 * a

    total = w1 + w2 + w3 + w4 + w5 + w6
    w1, w2, w3, w4, w5, w6 = w1/total, w2/total, w3/total, w4/total, w5/total, w6/total

    return (
        w1 * edge_data.get("T_norm", 0)
        + w2 * edge_data.get("D_norm", 0)
        + w3 * (1 - edge_data.get("S_norm", 0))
        + w4 * edge_data.get("E_norm", 0)
        + w5 * (1 - edge_data.get("R_norm", 1))
        + w6 * edge_data.get("K_norm", 0)
    )

# Example: Find shortest path by walk time
# orig = ox.nearest_nodes(G, X=29.020, Y=41.105)
# dest = ox.nearest_nodes(G, X=29.035, Y=41.108)
# route = nx.astar_path(G, orig, dest, heuristic=heuristic_walk_time, weight="walk_time_adjusted_s")
# print(f"Route: {len(route)} nodes")

# ---------------------------------------------------------------------------
# Save graph
# ---------------------------------------------------------------------------

GRAPH_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
ox.save_graphml(G, str(GRAPH_OUTPUT))
print(f"Graph saved to {GRAPH_OUTPUT}")
```

### 6.2 A* with Psychometric Weight Function

```python
def find_psychometric_route(
    G: nx.MultiDiGraph,
    orig: int,
    dest: int,
    persona: tuple[float, float, float, float, float],
) -> list[int]:
    """Find optimal route for a given OCEAN persona using A*.

    Args:
        G: Campus graph with normalized cost attributes.
        orig: Origin node ID.
        dest: Destination node ID.
        persona: (N, O, E, C, A) each in [0, 1].

    Returns:
        List of node IDs forming the optimal path.
    """
    def weight_fn(u: int, v: int, data: dict) -> float:
        return psychometric_edge_cost(persona, data)

    def heuristic(n1: int, n2: int) -> float:
        # Admissible heuristic: minimum possible cost
        # (straight-line distance with most optimistic persona weights)
        lat1, lon1 = G.nodes[n1]["y"], G.nodes[n1]["x"]
        lat2, lon2 = G.nodes[n2]["y"], G.nodes[n2]["x"]
        dist = haversine_m(lat1, lon1, lat2, lon2)
        # Minimum weight for any persona is roughly 0.05 per unit distance
        return 0.01 * dist / max(max_dist, 1)

    return nx.astar_path(G, orig, dest, heuristic=heuristic, weight=weight_fn)
```

### 6.3 Top-K Route Generation (for LLM Re-ranking)

```python
def find_top_k_routes(
    G: nx.MultiDiGraph,
    orig: int,
    dest: int,
    persona: tuple[float, float, float, float, float],
    k: int = 5,
) -> list[list[int]]:
    """Generate K diverse candidate routes for LLM re-ranking.

    Uses Yen's K-shortest paths with psychometric weights.
    """
    def weight_fn(u: int, v: int, data: dict) -> float:
        return psychometric_edge_cost(persona, data)

    # NetworkX provides shortest_simple_paths (Yen's algorithm)
    paths = []
    for i, path in enumerate(
        nx.shortest_simple_paths(G, orig, dest, weight=weight_fn)
    ):
        paths.append(path)
        if i >= k - 1:
            break

    return paths
```

---

## 7. Quick-Reference Cheat Sheet

### Installation

```bash
uv add osmnx>=2.0 networkx geopandas rasterio shapely numpy
```

### Key OSMnx v2.1 Function Signatures

```python
# Graph download
ox.graph_from_bbox(bbox, *, network_type="all", simplify=True,
                   retain_all=False, truncate_by_edge=False, custom_filter=None)

ox.graph_from_polygon(polygon, *, network_type="all", simplify=True,
                      retain_all=False, truncate_by_edge=False, custom_filter=None)

ox.graph_from_point(center_point, dist, *, dist_type="bbox", network_type="all",
                    simplify=True, retain_all=False, truncate_by_edge=False, custom_filter=None)

ox.graph_from_place(query, *, network_type="all", simplify=True,
                    retain_all=False, truncate_by_edge=False, which_result=None, custom_filter=None)

# Features (buildings, amenities, etc.)
ox.features_from_bbox(bbox, tags)
ox.features_from_polygon(polygon, tags)
ox.features_from_place(query, tags, *, which_result=None)

# Elevation
ox.elevation.add_node_elevations_raster(G, filepath, *, band=1, cpus=None)
ox.elevation.add_node_elevations_google(G, *, api_key=None, batch_size=512, pause=0)
ox.elevation.add_edge_grades(G, *, add_absolute=True)

# Routing
ox.routing.shortest_path(G, orig, dest, *, weight="length", cpus=1)
ox.routing.add_edge_speeds(G, hwy_speeds=None)
ox.routing.add_edge_travel_times(G)

# Utilities
ox.nearest_nodes(G, X, Y)  # X=lon, Y=lat
ox.graph_to_gdfs(G)  # returns (nodes_gdf, edges_gdf)
ox.save_graphml(G, filepath)
ox.load_graphml(filepath)
```

### bbox format: `(west, south, east, north)` = `(min_lon, min_lat, max_lon, max_lat)`

### Network types: `"walk"`, `"bike"`, `"drive"`, `"drive_service"`, `"all"`, `"all_private"`

---

## Sources

- [OSMnx 2.1.0 Documentation](https://osmnx.readthedocs.io/)
- [OSMnx GitHub](https://github.com/gboeing/osmnx)
- [OSMnx Examples Gallery](https://github.com/gboeing/osmnx-examples)
- [OSMnx 2.0 Migration Guide](https://github.com/gboeing/osmnx/issues/1123)
- [Node Elevations and Edge Grades Example](https://github.com/gboeing/osmnx-examples/blob/main/notebooks/12-node-elevations-edge-grades.ipynb)
- [Routing Speed and Time Example](https://github.com/gboeing/osmnx-examples/blob/main/notebooks/02-routing-speed-time.ipynb)
- [Routable Pedestrian Network with Elevation (Lyon)](https://aetperf.github.io/2024/01/31/Create-a-routable-pedestrian-network-with-elevation.html)
- [Tobler's Hiking Function — Wikipedia](https://en.wikipedia.org/wiki/Tobler%27s_hiking_function)
- [OSM covered=yes Tag](https://wiki.openstreetmap.org/wiki/Tag:covered=yes)
- [OSM surface Tag](https://wiki.openstreetmap.org/wiki/Key:surface)
- [OpenTopography SRTM GL1](https://portal.opentopography.org/raster?opentopoID=OTSRTM.082015.4326.1)
- [SRTM 30m Downloader](https://dwtkns.com/srtm30m/)
- [Peartree Multimodal Graphs](http://kuanbutts.com/2018/12/24/peartree-with-walk-network/)
- [NxTransit (GTFS + OSM)](https://github.com/chingiztob/NxTransit)
- [NetworkX astar_path](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.shortest_paths.astar.astar_path.html)
- [Boeing 2025 — Modeling Urban Networks with OSMnx](https://onlinelibrary.wiley.com/doi/full/10.1111/gean.70009)
- [Eco-friendly Walk Score Calculator](https://sciencedirect.com/science/article/pii/S0198971511000469)
- [OSMnx settings.py (useful_tags_way defaults)](https://github.com/gboeing/osmnx/blob/main/osmnx/settings.py)
