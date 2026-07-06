# Rota — developer tasks. Everything runs through `uv` (reproducible env from uv.lock).
.DEFAULT_GOAL := help
.PHONY: help setup test test-all lint format format-check typecheck check demo api dashboard hero reproduce clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
	  awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

setup: ## Install the pinned dev environment (Python 3.12 via uv)
	uv sync --extra dev

hero: ## Regenerate the README hero figure (assets/hero.png)
	uv run python scripts/make_hero.py

test: ## Run the fast suite (unit + property-based; integration/slow excluded)
	uv run pytest -m "not integration and not slow" -q

test-all: ## Run the full test suite (407 tests)
	uv run pytest

lint: ## Lint with ruff
	uv run ruff check .

format: ## Auto-format with ruff
	uv run ruff format .

format-check: ## Verify formatting without writing (CI gate)
	uv run ruff format --check .

typecheck: ## Type-check with mypy (advisory — not yet clean)
	uv run mypy src simulation || true

check: lint format-check test ## Run everything CI runs, locally

demo: ## Launch the Streamlit pilot app in demo mode (no DB, no keys)
	ROTA_DEMO=1 uv run streamlit run src/api/pilot_app.py

api: ## Launch the FastAPI GPS-ingest endpoint
	uv run uvicorn src.api.app:app --reload --port 8000

dashboard: ## Launch the admin dashboard
	uv run streamlit run src/api/admin_dashboard.py --server.port 8502

reproduce: ## Re-run the multi-modal simulation experiment (uses tracked campus data)
	uv run python -m simulation.experiments.multimodal_experiment

clean: ## Remove caches and build artifacts
	rm -rf .pytest_cache .ruff_cache .mypy_cache .hypothesis htmlcov .coverage coverage.xml
	find . -type d -name __pycache__ -not -path './.venv/*' -exec rm -rf {} + 2>/dev/null || true
