# APEX ADB Regression Tests

Python regression tests for Oracle ADB-hosted APEX upgrade checks.

## Setup

```bash
uv python install 3.13
uv sync
uv run playwright install chromium
```

## Run

```bash
uv run pytest tests --run-mode=regular --env=preprod --html=artifacts/regular/report.html
uv run pytest tests --run-mode=before --env=preprod --html=artifacts/before/report.html
uv run pytest tests --run-mode=after --env=preprod --compare-with=artifacts/before --html=artifacts/after/report.html
uv run ruff check .
```

Configuration is read from environment variables. See `.env.example`.
