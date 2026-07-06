"""Integration tests for FastAPI endpoints."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from src.api.app import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


class TestHealthEndpoint:
    def test_health_ok(self, client: TestClient) -> None:
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}


class TestSurveyEndpoint:
    def test_submit_valid_survey(self, client: TestClient) -> None:
        resp = client.post(
            "/api/v1/survey",
            json={
                "responses": [4] * 15,
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "openness" in data
        assert "archetype_name" in data
        assert "weights" in data
        assert len(data["weights"]) == 8

    def test_submit_extreme_survey(self, client: TestClient) -> None:
        resp = client.post(
            "/api/v1/survey",
            json={
                "responses": [7, 1, 7, 7, 7, 1, 7, 1, 1, 1, 7, 4, 4, 4, 7],
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        # High O, high N, high SS → likely Explorer or Anxious Walker
        assert data["openness"] > 0.8
        assert data["neuroticism"] > 0.8

    def test_wrong_response_count(self, client: TestClient) -> None:
        resp = client.post(
            "/api/v1/survey",
            json={
                "responses": [4] * 10,
            },
        )
        assert resp.status_code == 422

    def test_out_of_range_response(self, client: TestClient) -> None:
        bad = [4] * 15
        bad[0] = 8
        resp = client.post("/api/v1/survey", json={"responses": bad})
        assert resp.status_code == 422

    def test_weights_sum_to_one(self, client: TestClient) -> None:
        resp = client.post(
            "/api/v1/survey",
            json={
                "responses": [4] * 15,
            },
        )
        weights = resp.json()["weights"]
        total = sum(weights.values())
        assert abs(total - 1.0) < 1e-6

    def test_persona_traits_in_range(self, client: TestClient) -> None:
        resp = client.post(
            "/api/v1/survey",
            json={
                "responses": [4] * 15,
            },
        )
        data = resp.json()
        for trait in [
            "openness",
            "conscientiousness",
            "extraversion",
            "agreeableness",
            "neuroticism",
            "sensation_seeking",
        ]:
            assert 0.0 <= data[trait] <= 1.0


class TestBuildingsEndpoint:
    def test_list_buildings(self, client: TestClient) -> None:
        resp = client.get("/api/v1/campus/buildings")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) > 0
        assert "name" in data[0]
        assert "lat" in data[0]
        assert "zone_type" in data[0]

    def test_buildings_have_types(self, client: TestClient) -> None:
        resp = client.get("/api/v1/campus/buildings")
        data = resp.json()
        types = {b["zone_type"] for b in data}
        assert "academic" in types
        assert "dormitory" in types


class TestOpenAPIDocs:
    def test_openapi_schema_available(self, client: TestClient) -> None:
        resp = client.get("/openapi.json")
        assert resp.status_code == 200
        schema = resp.json()
        assert schema["info"]["title"] == "Rota API"

    def test_docs_page_available(self, client: TestClient) -> None:
        resp = client.get("/docs")
        assert resp.status_code == 200
