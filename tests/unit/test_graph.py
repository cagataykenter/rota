"""Unit tests for the campus graph module."""

from __future__ import annotations

import networkx as nx
import numpy as np
import pytest

from src.core.graph import (
    BOGAZICI,
    CampusConfig,
    add_grade_impedance,
    graph_summary,
    load_campus_graph,
)
from src.core.edge_annotations import (
    annotate_crowding_level,
    annotate_safety_lighting,
    annotate_surface_types,
    annotate_weather_exposure,
    compute_scenic_scores,
)


# --- CampusConfig tests ---

class TestCampusConfig:
    def test_bogazici_config_exists(self) -> None:
        assert BOGAZICI.name == "Bogazici University"

    def test_bbox_order(self) -> None:
        w, s, e, n = BOGAZICI.bbox
        assert w < e  # west < east
        assert s < n  # south < north

    def test_bbox_overpass_order(self) -> None:
        s, w, n, e = BOGAZICI.bbox_overpass
        assert s < n
        assert w < e

    def test_center_in_bbox(self) -> None:
        lat, lon = BOGAZICI.center
        w, s, e, n = BOGAZICI.bbox
        assert s <= lat <= n
        assert w <= lon <= e

    def test_custom_config(self) -> None:
        cfg = CampusConfig(
            name="Test Campus",
            bbox=(29.0, 41.0, 29.1, 41.1),
            center=(41.05, 29.05),
        )
        assert cfg.radius_m == 1200  # default


# --- Helper: create a small test graph ---

def _make_test_graph() -> nx.MultiDiGraph:
    """Create a minimal campus-like graph for testing."""
    G = nx.MultiDiGraph()

    # Add nodes with coordinates and elevation
    G.add_node(1, x=29.050, y=41.080, elevation=10.0)
    G.add_node(2, x=29.051, y=41.081, elevation=50.0)
    G.add_node(3, x=29.052, y=41.082, elevation=100.0)
    G.add_node(4, x=29.051, y=41.083, elevation=30.0)

    # Add edges with OSM-like attributes
    G.add_edge(1, 2, key=0, length=150.0, highway="footway", grade=0.27)
    G.add_edge(2, 3, key=0, length=200.0, highway="steps", grade=0.25)
    G.add_edge(3, 4, key=0, length=100.0, highway="residential", grade=-0.70)
    G.add_edge(1, 4, key=0, length=300.0, highway="path", grade=0.07, surface="gravel")
    G.add_edge(2, 1, key=0, length=150.0, highway="footway", grade=-0.27)

    # Graph metadata
    G.graph["crs"] = "EPSG:4326"
    return G


# --- Grade impedance tests ---

class TestGradeImpedance:
    def test_flat_edge_normal_time(self) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        G.add_edge(1, 2, key=0, length=100.0, grade=0.0)
        G = add_grade_impedance(G)
        # 100m / 1.25 m/s = 80s
        assert G[1][2][0]["walk_time_s"] == pytest.approx(80.0, abs=0.5)

    def test_steep_edge_slower(self) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        G.add_edge(1, 2, key=0, length=100.0, grade=0.20)
        G = add_grade_impedance(G)
        # 20% grade → impedance_factor = 1 + 3 * 0.04 = 1.12
        # walk_time = 80 * 1.12 = 89.6
        assert G[1][2][0]["walk_time_s"] > 80.0

    def test_steeper_is_slower(self) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        G.add_node(3)
        G.add_edge(1, 2, key=0, length=100.0, grade=0.10)
        G.add_edge(1, 3, key=0, length=100.0, grade=0.30)
        G = add_grade_impedance(G)
        assert G[1][3][0]["walk_time_s"] > G[1][2][0]["walk_time_s"]

    def test_none_grade_treated_as_flat(self) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        G.add_edge(1, 2, key=0, length=100.0, grade=None)
        G = add_grade_impedance(G)
        assert G[1][2][0]["walk_time_s"] == pytest.approx(80.0, abs=0.5)

    def test_impedance_factor_stored(self) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        G.add_edge(1, 2, key=0, length=100.0, grade=0.0)
        G = add_grade_impedance(G)
        assert G[1][2][0]["impedance_factor"] == pytest.approx(1.0)


# --- Surface annotation tests ---

class TestAnnotateSurface:
    def test_steps_marked(self) -> None:
        G = _make_test_graph()
        G = annotate_surface_types(G)
        # Edge 2→3 is "steps"
        assert G[2][3][0]["is_steps"] is True

    def test_footway_not_steps(self) -> None:
        G = _make_test_graph()
        G = annotate_surface_types(G)
        assert G[1][2][0]["is_steps"] is False

    def test_existing_surface_preserved(self) -> None:
        G = _make_test_graph()
        G = annotate_surface_types(G)
        # Edge 1→4 has surface="gravel" set explicitly
        assert G[1][4][0]["surface"] == "gravel"

    def test_default_surface_assigned(self) -> None:
        G = _make_test_graph()
        G = annotate_surface_types(G)
        # Edge 1→2 (footway) should get default "asphalt"
        assert G[1][2][0]["surface"] == "asphalt"


# --- Scenic score tests ---

class TestScenicScores:
    def test_footway_higher_than_residential(self) -> None:
        G = _make_test_graph()
        G = compute_scenic_scores(G)
        footway_score = G[1][2][0]["scenic_score"]
        residential_score = G[3][4][0]["scenic_score"]
        assert footway_score > residential_score

    def test_path_has_high_score(self) -> None:
        G = _make_test_graph()
        G = compute_scenic_scores(G)
        assert G[1][4][0]["scenic_score"] >= 0.7

    def test_all_scores_in_range(self) -> None:
        G = _make_test_graph()
        G = compute_scenic_scores(G)
        for _, _, data in G.edges(data=True):
            assert 0.0 <= data["scenic_score"] <= 1.0


# --- Graph summary tests ---

class TestGraphSummary:
    def test_summary_fields(self) -> None:
        G = _make_test_graph()
        G = annotate_surface_types(G)
        summary = graph_summary(G)
        assert summary["nodes"] == 4
        assert summary["edges"] == 5
        assert "highway_types" in summary
        assert summary["steps_edges"] >= 1

    def test_total_length(self) -> None:
        G = _make_test_graph()
        summary = graph_summary(G)
        expected_km = (150 + 200 + 100 + 300 + 150) / 1000
        assert summary["total_length_km"] == pytest.approx(expected_km, abs=0.01)


# --- Crowding annotation tests ---

class TestCrowdingAnnotation:
    def test_primary_road_has_high_crowding(self) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        G.add_edge(1, 2, key=0, highway="primary")
        G = annotate_crowding_level(G)
        assert G[1][2][0]["crowding_level"] >= 0.8

    def test_path_has_low_crowding(self) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        G.add_edge(1, 2, key=0, highway="path")
        G = annotate_crowding_level(G)
        assert G[1][2][0]["crowding_level"] <= 0.2

    def test_steps_has_lowest_crowding(self) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        G.add_edge(1, 2, key=0, highway="steps")
        G = annotate_crowding_level(G)
        assert G[1][2][0]["crowding_level"] == pytest.approx(0.1)

    def test_all_edges_annotated(self) -> None:
        G = _make_test_graph()
        G = annotate_crowding_level(G)
        for _, _, data in G.edges(data=True):
            assert "crowding_level" in data
            assert 0.0 <= data["crowding_level"] <= 1.0


# --- Weather exposure tests ---

class TestWeatherExposure:
    def test_covered_path_low_exposure(self) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        G.add_edge(1, 2, key=0, covered="yes")
        G = annotate_weather_exposure(G)
        assert G[1][2][0]["weather_exposure"] == pytest.approx(0.1)

    def test_uncovered_path_high_exposure(self) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        G.add_edge(1, 2, key=0)
        G = annotate_weather_exposure(G)
        assert G[1][2][0]["weather_exposure"] == pytest.approx(0.9)

    def test_all_edges_annotated(self) -> None:
        G = _make_test_graph()
        G = annotate_weather_exposure(G)
        for _, _, data in G.edges(data=True):
            assert "weather_exposure" in data


# --- Safety lighting tests ---

class TestSafetyLighting:
    def test_lit_path_high_score(self) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        G.add_edge(1, 2, key=0, lit="yes")
        G = annotate_safety_lighting(G)
        assert G[1][2][0]["safety_lighting"] == pytest.approx(0.9)

    def test_unlit_path_low_score(self) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        G.add_edge(1, 2, key=0, lit="no")
        G = annotate_safety_lighting(G)
        assert G[1][2][0]["safety_lighting"] == pytest.approx(0.1)

    def test_unknown_lit_moderate_score(self) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        G.add_edge(1, 2, key=0)
        G = annotate_safety_lighting(G)
        assert G[1][2][0]["safety_lighting"] == pytest.approx(0.5)

    def test_all_edges_annotated(self) -> None:
        G = _make_test_graph()
        G = annotate_safety_lighting(G)
        for _, _, data in G.edges(data=True):
            assert "safety_lighting" in data
            assert 0.0 <= data["safety_lighting"] <= 1.0


# --- Graph loading tests ---

class TestLoadCampusGraph:
    def test_loads_with_correct_types(self) -> None:
        G = load_campus_graph("data/campus/campus_graph.graphml")
        # Spot-check a single edge for float types
        _, _, data = next(iter(G.edges(data=True)))
        assert isinstance(data["length"], float)
        assert isinstance(data["walk_time_s"], float)

    def test_bool_attributes_parsed(self) -> None:
        G = load_campus_graph("data/campus/campus_graph.graphml")
        _, _, data = next(iter(G.edges(data=True)))
        assert isinstance(data["is_steps"], bool)

    def test_node_coordinates_are_float(self) -> None:
        G = load_campus_graph("data/campus/campus_graph.graphml")
        _, data = next(iter(G.nodes(data=True)))
        assert isinstance(data["x"], float)
        assert isinstance(data["y"], float)

    def test_graph_size(self) -> None:
        G = load_campus_graph("data/campus/campus_graph.graphml")
        assert G.number_of_nodes() >= 500
        assert G.number_of_edges() >= 1000
