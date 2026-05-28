# APEX ADB Playwright Regression Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first Python regression-test framework for APEX/ADB upgrade checks with replayable per-page baseline data, UI workflows, API contract validation, artifact reporting, and before/after comparison.

**Architecture:** The suite uses pytest as the orchestration layer, Playwright Python for APEX UI automation, httpx/jsonschema for REST API contract checks, YAML files for per-page test definitions, and small reporting modules for business summaries and upgrade comparison. Page Objects isolate APEX locator instability so tests express business actions rather than DOM details.

**Tech Stack:** Python 3.13, uv, pytest, pytest-playwright, Playwright Chromium, httpx, jsonschema, PyYAML, pytest-html, Pillow, ruff.

---

## File Structure

Create this structure under the repository root:

```text
pyproject.toml
.python-version
uv.lock
.gitignore
.env.example
README.md

tests/
  conftest.py
  test_ui_smoke.py
  test_page_workflows.py
  test_api_contracts.py
  test_baseline_compare.py

  pages/
    __init__.py
    base_apex_page.py
    login_page.py
    registry.py
    generic_function_page.py

  data/
    page_01.yaml
    page_02.yaml
    page_03.yaml
    page_04.yaml
    page_05.yaml
    page_06.yaml
    page_07.yaml
    page_08.yaml
    page_09.yaml
    page_10.yaml

  api/
    __init__.py
    client.py
    contract.py

  cleanup/
    __init__.py
    ui_cleanup.py
    db_cleanup.py

  reporting/
    __init__.py
    artifacts.py
    business_summary.py
    compare_baseline.py
    visual.py

  unit/
    test_config_loader.py
    test_contract.py
    test_business_summary.py
    test_compare_baseline.py
```

Boundaries:

- `tests/conftest.py`: CLI options, environment configuration, fixtures, login-state setup, page data loading.
- `tests/pages/*`: UI interaction only. No API schema validation and no report writing.
- `tests/api/*`: API request execution and contract validation only.
- `tests/reporting/*`: artifact paths, summary writing, before/after comparison, visual comparison.
- `tests/cleanup/*`: cleanup orchestration. UI cleanup is default; DB cleanup is guarded.
- `tests/test_*.py`: business-level test scenarios.

---

### Task 1: Project Metadata and Dependencies

**Files:**
- Create: `pyproject.toml`
- Create: `.python-version`
- Generate: `uv.lock`
- Create: `.gitignore`
- Create: `.env.example`
- Create: `README.md`

- [ ] **Step 1: Create Python project metadata**

Create `pyproject.toml`:

```toml
[project]
name = "apex-regression-tests"
version = "0.1.0"
description = "Python regression tests for Oracle ADB-hosted APEX upgrade checks."
requires-python = ">=3.13,<3.15"
dependencies = [
  "pytest==8.3.4",
  "pytest-playwright==0.5.2",
  "playwright==1.49.1",
  "httpx==0.28.1",
  "jsonschema==4.23.0",
  "PyYAML==6.0.2",
  "pytest-html==4.1.1",
  "Pillow==11.0.0",
]

[dependency-groups]
dev = [
  "ruff==0.8.4",
]

[tool.pytest.ini_options]
addopts = "-ra --strict-markers --strict-config"
testpaths = ["tests"]
markers = [
  "ui: APEX UI tests",
  "api: REST API contract tests",
  "workflow: end-to-end page workflow tests",
  "baseline: before/after artifact comparison tests"
]
pythonpath = ["."]

[tool.ruff]
line-length = 100
target-version = "py313"

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B"]
```

- [ ] **Step 2: Pin the project interpreter**

Create `.python-version`:

```text
3.13
```

- [ ] **Step 3: Generate lockfile**

Run:

```bash
uv lock
```

Expected: `uv.lock` is created and contains locked versions for runtime and dev dependencies.

- [ ] **Step 4: Add git ignore rules**

Create `.gitignore`:

```gitignore
.env
.venv/
__pycache__/
.pytest_cache/
test-results/
playwright-report/
artifacts/
*.pyc
*.pyo
*.log
```

- [ ] **Step 5: Add environment example**

Create `.env.example`:

```text
APEX_BASE_URL=https://apex-preprod.example.com/ords/r/app/workspace/app
APEX_USERNAME=regression_user
APEX_PASSWORD=change-me
API_BASE_URL=https://apex-preprod.example.com/ords/api
TEST_DATA_PREFIX=PW_REGRESSION_
ALLOW_DB_CLEANUP=false
BASELINE_ARTIFACT_DIR=artifacts
```

- [ ] **Step 6: Add initial README**

Create `README.md`:

```markdown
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
```

- [ ] **Step 7: Verify dependencies are internally consistent**

Run:

```bash
uv python pin 3.13
uv sync --locked
uv pip check
uv run ruff check .
```

Expected: `.python-version` remains `3.13`, dependency installation succeeds, `uv pip check` reports `No broken requirements found`, and ruff reports no lint errors. If Playwright browser install is needed locally, run `uv run playwright install chromium`.

- [ ] **Step 8: Commit**

```bash
git add pyproject.toml .python-version uv.lock .gitignore .env.example README.md
git commit -m "chore: add Python test project metadata"
```

---

### Task 2: CLI Options and Environment Configuration

**Files:**
- Create: `tests/__init__.py`
- Create: `tests/config.py`
- Create: `tests/conftest.py`
- Test: `tests/unit/test_config_loader.py`

- [ ] **Step 1: Write configuration tests**

Create `tests/unit/test_config_loader.py`:

```python
from tests.config import RegressionConfig


def test_config_reads_required_environment(monkeypatch):
    monkeypatch.setenv("APEX_BASE_URL", "https://example.com/apex")
    monkeypatch.setenv("APEX_USERNAME", "user1")
    monkeypatch.setenv("APEX_PASSWORD", "secret")
    monkeypatch.setenv("API_BASE_URL", "https://example.com/api")
    monkeypatch.setenv("TEST_DATA_PREFIX", "PW_REGRESSION_")
    monkeypatch.setenv("ALLOW_DB_CLEANUP", "false")
    monkeypatch.setenv("BASELINE_ARTIFACT_DIR", "artifacts")

    config = RegressionConfig.from_env(run_mode="before", env_name="preprod", compare_with=None)

    assert config.apex_base_url == "https://example.com/apex"
    assert config.apex_username == "user1"
    assert config.apex_password == "secret"
    assert config.api_base_url == "https://example.com/api"
    assert config.test_data_prefix == "PW_REGRESSION_"
    assert config.allow_db_cleanup is False
    assert config.artifact_root == "artifacts/before"


def test_after_mode_requires_compare_with(monkeypatch):
    monkeypatch.setenv("APEX_BASE_URL", "https://example.com/apex")
    monkeypatch.setenv("APEX_USERNAME", "user1")
    monkeypatch.setenv("APEX_PASSWORD", "secret")
    monkeypatch.setenv("API_BASE_URL", "https://example.com/api")

    try:
        RegressionConfig.from_env(run_mode="after", env_name="preprod", compare_with=None)
    except ValueError as exc:
        assert "--compare-with is required when --run-mode=after" in str(exc)
    else:
        raise AssertionError("expected after mode to require compare_with")
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
uv run pytest tests/unit/test_config_loader.py -v
```

Expected: FAIL with `ModuleNotFoundError: No module named 'tests.config'`.

- [ ] **Step 3: Add package marker**

Create `tests/__init__.py`:

```python
"""APEX regression test package."""
```

- [ ] **Step 4: Implement configuration object**

Create `tests/config.py`:

```python
from dataclasses import dataclass
import os


@dataclass(frozen=True)
class RegressionConfig:
    apex_base_url: str
    apex_username: str
    apex_password: str
    api_base_url: str
    test_data_prefix: str
    allow_db_cleanup: bool
    artifact_root: str
    run_mode: str
    env_name: str
    compare_with: str | None

    @classmethod
    def from_env(
        cls,
        *,
        run_mode: str,
        env_name: str,
        compare_with: str | None,
    ) -> "RegressionConfig":
        if run_mode not in {"before", "after", "regular"}:
            raise ValueError("--run-mode must be one of before, after, regular")
        if run_mode == "after" and not compare_with:
            raise ValueError("--compare-with is required when --run-mode=after")

        artifact_base = os.environ.get("BASELINE_ARTIFACT_DIR", "artifacts")
        required = {
            "APEX_BASE_URL": os.environ.get("APEX_BASE_URL"),
            "APEX_USERNAME": os.environ.get("APEX_USERNAME"),
            "APEX_PASSWORD": os.environ.get("APEX_PASSWORD"),
            "API_BASE_URL": os.environ.get("API_BASE_URL"),
        }
        missing = [name for name, value in required.items() if not value]
        if missing:
            joined = ", ".join(missing)
            raise ValueError(f"Missing required environment variables: {joined}")

        return cls(
            apex_base_url=required["APEX_BASE_URL"],
            apex_username=required["APEX_USERNAME"],
            apex_password=required["APEX_PASSWORD"],
            api_base_url=required["API_BASE_URL"],
            test_data_prefix=os.environ.get("TEST_DATA_PREFIX", "PW_REGRESSION_"),
            allow_db_cleanup=os.environ.get("ALLOW_DB_CLEANUP", "false").lower() == "true",
            artifact_root=f"{artifact_base}/{run_mode}",
            run_mode=run_mode,
            env_name=env_name,
            compare_with=compare_with,
        )
```

- [ ] **Step 5: Add pytest options and config fixture**

Create `tests/conftest.py`:

```python
from collections.abc import Iterator
from pathlib import Path

import pytest

from tests.config import RegressionConfig


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--run-mode",
        action="store",
        default="regular",
        choices=["before", "after", "regular"],
        help="Regression run mode.",
    )
    parser.addoption(
        "--env",
        action="store",
        default="preprod",
        help="Environment name for reports.",
    )
    parser.addoption(
        "--compare-with",
        action="store",
        default=None,
        help="Artifact directory from the before run.",
    )


@pytest.fixture(scope="session")
def regression_config(pytestconfig: pytest.Config) -> RegressionConfig:
    config = RegressionConfig.from_env(
        run_mode=pytestconfig.getoption("--run-mode"),
        env_name=pytestconfig.getoption("--env"),
        compare_with=pytestconfig.getoption("--compare-with"),
    )
    Path(config.artifact_root).mkdir(parents=True, exist_ok=True)
    return config


@pytest.fixture(scope="session")
def artifact_root(regression_config: RegressionConfig) -> Iterator[Path]:
    path = Path(regression_config.artifact_root)
    path.mkdir(parents=True, exist_ok=True)
    yield path
```

- [ ] **Step 6: Run tests**

Run:

```bash
uv run pytest tests/unit/test_config_loader.py -v
```

Expected: PASS.

- [ ] **Step 7: Commit**

```bash
git add tests/__init__.py tests/config.py tests/conftest.py tests/unit/test_config_loader.py
git commit -m "feat: add regression configuration"
```

---

### Task 3: Page Data Loader and Ten Page Definitions

**Files:**
- Create: `tests/data_loader.py`
- Create: `tests/data/page_01.yaml` through `tests/data/page_10.yaml`
- Modify: `tests/conftest.py`
- Test: `tests/unit/test_config_loader.py`

- [ ] **Step 1: Add page data loader tests**

Append to `tests/unit/test_config_loader.py`:

```python
from pathlib import Path

from tests.data_loader import load_page_definitions


def test_load_page_definitions_reads_yaml_files(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "page_01.yaml").write_text(
        """
page_id: page_01
name: Function 01
path: /page-01
selectors:
  root: "#P01_ROOT"
  group_select: "#P01_GROUP"
  settings_button: "#P01_SETTINGS"
  task_input: "#P01_TASK"
  submit_button: "#P01_SUBMIT"
  status_region: "#P01_STATUS"
cleanup:
  search_text: PW_REGRESSION_PAGE_01
tasks:
  normal:
    name: PW_REGRESSION_PAGE_01_NORMAL
    expected_status: SUCCESS
  errors:
    - name: PW_REGRESSION_PAGE_01_ERROR_MISSING_FIELD
      expected_status: ERROR
api_contracts:
  - name: task_status
    method: GET
    path: /tasks/{task_name}
    expected_status: 200
    required_headers:
      - content-type
visual_regions:
  - name: status_region
    selector: "#P01_STATUS"
""",
        encoding="utf-8",
    )

    pages = load_page_definitions(data_dir)

    assert len(pages) == 1
    assert pages[0]["page_id"] == "page_01"
    assert pages[0]["tasks"]["normal"]["expected_status"] == "SUCCESS"
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
uv run pytest tests/unit/test_config_loader.py::test_load_page_definitions_reads_yaml_files -v
```

Expected: FAIL with `ModuleNotFoundError` for `tests.data_loader`.

- [ ] **Step 3: Implement YAML loader**

Create `tests/data_loader.py`:

```python
from pathlib import Path
from typing import Any

import yaml


REQUIRED_PAGE_KEYS = {
    "page_id",
    "name",
    "path",
    "selectors",
    "cleanup",
    "tasks",
    "api_contracts",
    "visual_regions",
}


def load_page_definitions(data_dir: Path) -> list[dict[str, Any]]:
    pages: list[dict[str, Any]] = []
    for path in sorted(data_dir.glob("page_*.yaml")):
        with path.open("r", encoding="utf-8") as file:
            data = yaml.safe_load(file)
        missing = REQUIRED_PAGE_KEYS - set(data)
        if missing:
            joined = ", ".join(sorted(missing))
            raise ValueError(f"{path} is missing required keys: {joined}")
        pages.append(data)
    if not pages:
        raise ValueError(f"No page definitions found in {data_dir}")
    return pages
```

- [ ] **Step 4: Create ten page YAML definitions**

Create `tests/data/page_01.yaml` through `tests/data/page_10.yaml`. Use the same structure for each page, changing the page number and selector prefixes.

Example for `tests/data/page_01.yaml`:

```yaml
page_id: page_01
name: Function 01
path: /page-01
selectors:
  root: "#P01_ROOT"
  group_select: "#P01_GROUP"
  settings_button: "#P01_SETTINGS"
  task_input: "#P01_TASK"
  submit_button: "#P01_SUBMIT"
  status_region: "#P01_STATUS"
  delete_button: "#P01_DELETE"
cleanup:
  search_text: PW_REGRESSION_PAGE_01
tasks:
  normal:
    name: PW_REGRESSION_PAGE_01_NORMAL
    expected_status: SUCCESS
  errors:
    - name: PW_REGRESSION_PAGE_01_ERROR_MISSING_FIELD
      expected_status: ERROR
api_contracts:
  - name: task_status
    method: GET
    path: /tasks/{task_name}
    expected_status: 200
    required_headers:
      - content-type
    schema:
      type: object
      required:
        - task_name
        - status
      properties:
        task_name:
          type: string
        status:
          type: string
visual_regions:
  - name: status_region
    selector: "#P01_STATUS"
```

For `page_02.yaml`, use `P02`, `/page-02`, `Function 02`, and `PW_REGRESSION_PAGE_02`. Continue through `page_10.yaml` using `P10`, `/page-10`, and `PW_REGRESSION_PAGE_10`.

- [ ] **Step 5: Add page definitions fixture**

Append to `tests/conftest.py`:

```python
from tests.data_loader import load_page_definitions


@pytest.fixture(scope="session")
def page_definitions() -> list[dict]:
    return load_page_definitions(Path("tests/data"))
```

- [ ] **Step 6: Run tests**

Run:

```bash
uv run pytest tests/unit/test_config_loader.py -v
```

Expected: PASS.

- [ ] **Step 7: Commit**

```bash
git add tests/data_loader.py tests/data tests/conftest.py tests/unit/test_config_loader.py
git commit -m "feat: add page data definitions"
```

---

### Task 4: Artifact Manager and Business Summary

**Files:**
- Create: `tests/reporting/__init__.py`
- Create: `tests/reporting/artifacts.py`
- Create: `tests/reporting/business_summary.py`
- Test: `tests/unit/test_business_summary.py`

- [ ] **Step 1: Write summary tests**

Create `tests/unit/test_business_summary.py`:

```python
import json

from tests.reporting.business_summary import BusinessSummary, CheckResult


def test_business_summary_writes_json_and_markdown(tmp_path):
    summary = BusinessSummary(run_mode="before", env_name="preprod")
    summary.add(
        CheckResult(
            page_id="page_01",
            page_name="Function 01",
            category="ui_smoke",
            status="PASS",
            evidence="artifacts/before/traces/page_01.zip",
        )
    )

    summary.write(tmp_path)

    data = json.loads((tmp_path / "business-summary.json").read_text(encoding="utf-8"))
    markdown = (tmp_path / "business-summary.md").read_text(encoding="utf-8")

    assert data["run_mode"] == "before"
    assert data["results"][0]["page_id"] == "page_01"
    assert "Page page_01 - Function 01: PASS" in markdown
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
uv run pytest tests/unit/test_business_summary.py -v
```

Expected: FAIL with `ModuleNotFoundError` for `tests.reporting`.

- [ ] **Step 3: Implement reporting package marker**

Create `tests/reporting/__init__.py`:

```python
"""Reporting helpers for regression artifacts."""
```

- [ ] **Step 4: Implement artifact path helper**

Create `tests/reporting/artifacts.py`:

```python
from pathlib import Path


class ArtifactPaths:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.screenshots = root / "screenshots"
        self.traces = root / "traces"
        self.api_responses = root / "api-normalized-responses"
        self.api_schemas = root / "api-schemas"

    def ensure(self) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        self.screenshots.mkdir(parents=True, exist_ok=True)
        self.traces.mkdir(parents=True, exist_ok=True)
        self.api_responses.mkdir(parents=True, exist_ok=True)
        self.api_schemas.mkdir(parents=True, exist_ok=True)
```

- [ ] **Step 5: Implement business summary**

Create `tests/reporting/business_summary.py`:

```python
from dataclasses import asdict, dataclass
import json
from pathlib import Path


@dataclass(frozen=True)
class CheckResult:
    page_id: str
    page_name: str
    category: str
    status: str
    evidence: str | None = None


class BusinessSummary:
    def __init__(self, *, run_mode: str, env_name: str) -> None:
        self.run_mode = run_mode
        self.env_name = env_name
        self.results: list[CheckResult] = []

    def add(self, result: CheckResult) -> None:
        if result.status not in {"PASS", "FAIL", "WARN", "SKIP"}:
            raise ValueError(f"Invalid check status: {result.status}")
        self.results.append(result)

    def write(self, artifact_root: Path) -> None:
        artifact_root.mkdir(parents=True, exist_ok=True)
        payload = {
            "run_mode": self.run_mode,
            "env_name": self.env_name,
            "results": [asdict(result) for result in self.results],
        }
        (artifact_root / "business-summary.json").write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        (artifact_root / "business-summary.md").write_text(
            self.to_markdown(),
            encoding="utf-8",
        )

    def to_markdown(self) -> str:
        lines = [f"# Business Summary ({self.env_name}, {self.run_mode})", ""]
        for result in self.results:
            lines.append(f"Page {result.page_id} - {result.page_name}: {result.status}")
            lines.append(f"  {result.category}: {result.status}")
            if result.evidence:
                lines.append(f"  evidence: {result.evidence}")
            lines.append("")
        return "\n".join(lines)
```

- [ ] **Step 6: Add summary fixture**

Append to `tests/conftest.py`:

```python
from tests.reporting.artifacts import ArtifactPaths
from tests.reporting.business_summary import BusinessSummary


@pytest.fixture(scope="session")
def artifact_paths(artifact_root: Path) -> ArtifactPaths:
    paths = ArtifactPaths(artifact_root)
    paths.ensure()
    return paths


@pytest.fixture(scope="session")
def business_summary(regression_config: RegressionConfig) -> BusinessSummary:
    return BusinessSummary(run_mode=regression_config.run_mode, env_name=regression_config.env_name)


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    summary = getattr(session.config, "_regression_business_summary", None)
    artifact_root = getattr(session.config, "_regression_artifact_root", None)
    if summary is not None and artifact_root is not None:
        summary.write(artifact_root)
```

Then modify the `business_summary` fixture to store itself:

```python
@pytest.fixture(scope="session")
def business_summary(pytestconfig: pytest.Config, regression_config: RegressionConfig) -> BusinessSummary:
    summary = BusinessSummary(run_mode=regression_config.run_mode, env_name=regression_config.env_name)
    pytestconfig._regression_business_summary = summary
    pytestconfig._regression_artifact_root = Path(regression_config.artifact_root)
    return summary
```

- [ ] **Step 7: Run tests**

Run:

```bash
uv run pytest tests/unit/test_business_summary.py -v
```

Expected: PASS.

- [ ] **Step 8: Commit**

```bash
git add tests/reporting tests/conftest.py tests/unit/test_business_summary.py
git commit -m "feat: add business summary reporting"
```

---

### Task 5: REST API Client and Contract Validation

**Files:**
- Create: `tests/api/__init__.py`
- Create: `tests/api/client.py`
- Create: `tests/api/contract.py`
- Create: `tests/test_api_contracts.py`
- Test: `tests/unit/test_contract.py`

- [ ] **Step 1: Write contract unit tests**

Create `tests/unit/test_contract.py`:

```python
from tests.api.contract import validate_contract


def test_validate_contract_accepts_matching_response():
    contract = {
        "name": "task_status",
        "method": "GET",
        "path": "/tasks/{task_name}",
        "expected_status": 200,
        "required_headers": ["content-type"],
        "schema": {
            "type": "object",
            "required": ["task_name", "status"],
            "properties": {
                "task_name": {"type": "string"},
                "status": {"type": "string", "enum": ["SUCCESS", "ERROR"]},
            },
        },
    }

    errors = validate_contract(
        contract,
        status_code=200,
        headers={"content-type": "application/json"},
        body={"task_name": "PW_REGRESSION_PAGE_01_NORMAL", "status": "SUCCESS"},
    )

    assert errors == []


def test_validate_contract_reports_schema_errors():
    contract = {
        "name": "task_status",
        "expected_status": 200,
        "required_headers": ["content-type"],
        "schema": {
            "type": "object",
            "required": ["task_name", "status"],
            "properties": {
                "task_name": {"type": "string"},
                "status": {"type": "string"},
            },
        },
    }

    errors = validate_contract(
        contract,
        status_code=500,
        headers={},
        body={"task_name": "PW_REGRESSION_PAGE_01_NORMAL"},
    )

    assert "Expected status 200, got 500" in errors
    assert "Missing required header: content-type" in errors
    assert any("'status' is a required property" in error for error in errors)
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
uv run pytest tests/unit/test_contract.py -v
```

Expected: FAIL with `ModuleNotFoundError` for `tests.api`.

- [ ] **Step 3: Implement API package marker**

Create `tests/api/__init__.py`:

```python
"""REST API helpers for APEX regression tests."""
```

- [ ] **Step 4: Implement contract validation**

Create `tests/api/contract.py`:

```python
from typing import Any

from jsonschema import Draft202012Validator


def validate_contract(
    contract: dict[str, Any],
    *,
    status_code: int,
    headers: dict[str, str],
    body: Any,
) -> list[str]:
    errors: list[str] = []
    expected_status = contract.get("expected_status")
    if expected_status is not None and status_code != expected_status:
        errors.append(f"Expected status {expected_status}, got {status_code}")

    lowered_headers = {name.lower(): value for name, value in headers.items()}
    for header in contract.get("required_headers", []):
        if header.lower() not in lowered_headers:
            errors.append(f"Missing required header: {header}")

    schema = contract.get("schema")
    if schema:
        validator = Draft202012Validator(schema)
        for validation_error in sorted(validator.iter_errors(body), key=str):
            errors.append(validation_error.message)

    return errors
```

- [ ] **Step 5: Implement API client**

Create `tests/api/client.py`:

```python
from typing import Any

import httpx


class ApiClient:
    def __init__(self, *, base_url: str, username: str, password: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.auth = (username, password)

    def request_json(
        self,
        *,
        method: str,
        path: str,
        path_params: dict[str, str] | None = None,
    ) -> tuple[int, dict[str, str], Any]:
        formatted_path = path.format(**(path_params or {}))
        url = f"{self.base_url}/{formatted_path.lstrip('/')}"
        with httpx.Client(auth=self.auth, timeout=30.0) as client:
            response = client.request(method, url)
        try:
            body = response.json()
        except ValueError:
            body = {"raw_body": response.text}
        return response.status_code, dict(response.headers), body
```

- [ ] **Step 6: Add API client fixture**

Append to `tests/conftest.py`:

```python
from tests.api.client import ApiClient


@pytest.fixture(scope="session")
def api_client(regression_config: RegressionConfig) -> ApiClient:
    return ApiClient(
        base_url=regression_config.api_base_url,
        username=regression_config.apex_username,
        password=regression_config.apex_password,
    )
```

- [ ] **Step 7: Add API contract test**

Create `tests/test_api_contracts.py`:

```python
import json

import pytest

from tests.api.contract import validate_contract


@pytest.mark.api
def test_page_api_contracts(page_definitions, api_client, artifact_paths):
    failures: list[str] = []
    for page_definition in page_definitions:
        task_name = page_definition["tasks"]["normal"]["name"]
        for contract in page_definition["api_contracts"]:
            status_code, headers, body = api_client.request_json(
                method=contract["method"],
                path=contract["path"],
                path_params={"task_name": task_name},
            )
            output = artifact_paths.api_responses / f"{page_definition['page_id']}-{contract['name']}.json"
            output.write_text(json.dumps(body, indent=2, ensure_ascii=False), encoding="utf-8")

            errors = validate_contract(contract, status_code=status_code, headers=headers, body=body)
            for error in errors:
                failures.append(f"{page_definition['page_id']} {contract['name']}: {error}")

    assert failures == []
```

- [ ] **Step 8: Run unit tests**

Run:

```bash
uv run pytest tests/unit/test_contract.py -v
```

Expected: PASS.

- [ ] **Step 9: Commit**

```bash
git add tests/api tests/conftest.py tests/test_api_contracts.py tests/unit/test_contract.py
git commit -m "feat: add API contract validation"
```

---

### Task 6: Page Objects, Login, and Storage State

**Files:**
- Create: `tests/pages/__init__.py`
- Create: `tests/pages/base_apex_page.py`
- Create: `tests/pages/login_page.py`
- Create: `tests/pages/generic_function_page.py`
- Create: `tests/pages/registry.py`
- Modify: `tests/conftest.py`

- [ ] **Step 1: Create page package marker**

Create `tests/pages/__init__.py`:

```python
"""Page objects for APEX UI automation."""
```

- [ ] **Step 2: Implement base APEX page**

Create `tests/pages/base_apex_page.py`:

```python
from playwright.sync_api import Page, expect


class BaseApexPage:
    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url.rstrip("/")

    def goto_path(self, path: str) -> None:
        self.page.goto(f"{self.base_url}/{path.lstrip('/')}")

    def expect_visible(self, selector: str) -> None:
        expect(self.page.locator(selector)).to_be_visible()
```

- [ ] **Step 3: Implement login page**

Create `tests/pages/login_page.py`:

```python
from playwright.sync_api import Page, expect


class LoginPage:
    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url.rstrip("/")

    def login(self, username: str, password: str) -> None:
        self.page.goto(self.base_url)
        self.page.get_by_label("Username").fill(username)
        self.page.get_by_label("Password").fill(password)
        self.page.get_by_role("button", name="Sign In").click()
        expect(self.page.get_by_text(username, exact=False)).to_be_visible(timeout=15_000)
```

- [ ] **Step 4: Implement generic function page**

Create `tests/pages/generic_function_page.py`:

```python
from typing import Any

from playwright.sync_api import Page, expect

from tests.pages.base_apex_page import BaseApexPage


class GenericFunctionPage(BaseApexPage):
    def __init__(self, page: Page, base_url: str, definition: dict[str, Any]) -> None:
        super().__init__(page, base_url)
        self.definition = definition
        self.selectors = definition["selectors"]

    def open(self) -> None:
        self.goto_path(self.definition["path"])
        self.expect_visible(self.selectors["root"])

    def select_group(self, group_name: str) -> None:
        self.page.locator(self.selectors["group_select"]).select_option(label=group_name)

    def open_settings(self) -> None:
        self.page.locator(self.selectors["settings_button"]).click()

    def create_task(self, task: dict[str, str]) -> None:
        self.page.locator(self.selectors["task_input"]).fill(task["name"])
        self.page.locator(self.selectors["submit_button"]).click()

    def expect_task_status(self, expected_status: str) -> None:
        expect(self.page.locator(self.selectors["status_region"])).to_contain_text(
            expected_status,
            timeout=30_000,
        )

    def delete_test_data(self) -> None:
        delete_selector = self.selectors.get("delete_button")
        if delete_selector:
            self.page.locator(delete_selector).click()
```

- [ ] **Step 5: Implement registry**

Create `tests/pages/registry.py`:

```python
from typing import Any

from playwright.sync_api import Page

from tests.pages.generic_function_page import GenericFunctionPage


def build_function_page(page: Page, base_url: str, definition: dict[str, Any]) -> GenericFunctionPage:
    return GenericFunctionPage(page, base_url, definition)
```

- [ ] **Step 6: Add authenticated page fixture**

Append to `tests/conftest.py`:

```python
from playwright.sync_api import Browser, Page

from tests.pages.login_page import LoginPage


@pytest.fixture(scope="session")
def storage_state_path(artifact_root: Path) -> Path:
    return artifact_root / "storage-state.json"


@pytest.fixture(scope="session")
def authenticated_storage_state(
    browser: Browser,
    regression_config: RegressionConfig,
    storage_state_path: Path,
) -> str:
    page = browser.new_page()
    LoginPage(page, regression_config.apex_base_url).login(
        regression_config.apex_username,
        regression_config.apex_password,
    )
    page.context.storage_state(path=str(storage_state_path))
    page.close()
    return str(storage_state_path)


@pytest.fixture()
def apex_page(browser: Browser, authenticated_storage_state: str) -> Page:
    context = browser.new_context(storage_state=authenticated_storage_state)
    page = context.new_page()
    yield page
    context.close()
```

- [ ] **Step 7: Run collection**

Run:

```bash
uv run pytest --collect-only
```

Expected: collection succeeds. UI tests may not exist yet.

- [ ] **Step 8: Commit**

```bash
git add tests/pages tests/conftest.py
git commit -m "feat: add APEX page objects and login state"
```

---

### Task 7: UI Smoke, Workflow, and Cleanup Tests

**Files:**
- Create: `tests/cleanup/__init__.py`
- Create: `tests/cleanup/ui_cleanup.py`
- Create: `tests/cleanup/db_cleanup.py`
- Create: `tests/test_ui_smoke.py`
- Create: `tests/test_page_workflows.py`

- [ ] **Step 1: Implement cleanup package marker**

Create `tests/cleanup/__init__.py`:

```python
"""Cleanup helpers for regression test data."""
```

- [ ] **Step 2: Implement UI cleanup**

Create `tests/cleanup/ui_cleanup.py`:

```python
from tests.pages.generic_function_page import GenericFunctionPage


def cleanup_page_data(function_page: GenericFunctionPage) -> None:
    function_page.open()
    function_page.delete_test_data()
```

- [ ] **Step 3: Implement guarded DB cleanup stub**

Create `tests/cleanup/db_cleanup.py`:

```python
def guarded_db_cleanup(*, allow_db_cleanup: bool, test_data_prefix: str) -> bool:
    if not allow_db_cleanup:
        return False
    if not test_data_prefix.startswith("PW_REGRESSION_"):
        raise ValueError("DB cleanup requires a PW_REGRESSION_ test prefix")
    return True
```

- [ ] **Step 4: Add UI smoke tests**

Create `tests/test_ui_smoke.py`:

```python
import pytest

from tests.pages.registry import build_function_page
from tests.reporting.business_summary import CheckResult


@pytest.mark.ui
def test_all_pages_open_and_core_controls_are_visible(
    apex_page,
    regression_config,
    page_definitions,
    business_summary,
):
    for definition in page_definitions:
        function_page = build_function_page(
            apex_page,
            regression_config.apex_base_url,
            definition,
        )
        function_page.open()
        for selector_name in ["group_select", "settings_button", "task_input", "submit_button"]:
            function_page.expect_visible(definition["selectors"][selector_name])
        business_summary.add(
            CheckResult(
                page_id=definition["page_id"],
                page_name=definition["name"],
                category="ui_smoke",
                status="PASS",
            )
        )
```

- [ ] **Step 5: Add workflow tests**

Create `tests/test_page_workflows.py`:

```python
import pytest

from tests.cleanup.db_cleanup import guarded_db_cleanup
from tests.cleanup.ui_cleanup import cleanup_page_data
from tests.pages.registry import build_function_page
from tests.reporting.business_summary import CheckResult


@pytest.mark.workflow
@pytest.mark.ui
def test_page_normal_and_error_workflows(
    apex_page,
    regression_config,
    page_definitions,
    business_summary,
):
    for definition in page_definitions:
        function_page = build_function_page(apex_page, regression_config.apex_base_url, definition)
        try:
            cleanup_page_data(function_page)
            function_page.open()
            normal_task = definition["tasks"]["normal"]
            function_page.create_task(normal_task)
            function_page.expect_task_status(normal_task["expected_status"])

            for error_task in definition["tasks"]["errors"]:
                function_page.create_task(error_task)
                function_page.expect_task_status(error_task["expected_status"])

            business_summary.add(
                CheckResult(
                    page_id=definition["page_id"],
                    page_name=definition["name"],
                    category="workflow",
                    status="PASS",
                )
            )
        finally:
            try:
                cleanup_page_data(function_page)
            except Exception:
                guarded_db_cleanup(
                    allow_db_cleanup=regression_config.allow_db_cleanup,
                    test_data_prefix=regression_config.test_data_prefix,
                )
                raise
```

- [ ] **Step 6: Run collection**

Run:

```bash
uv run pytest tests/test_ui_smoke.py tests/test_page_workflows.py --collect-only
```

Expected: collection succeeds.

- [ ] **Step 7: Commit**

```bash
git add tests/cleanup tests/test_ui_smoke.py tests/test_page_workflows.py
git commit -m "feat: add UI smoke and workflow tests"
```

---

### Task 8: Visual Region Capture

**Files:**
- Create: `tests/reporting/visual.py`
- Modify: `tests/test_ui_smoke.py`

- [ ] **Step 1: Implement visual capture helper**

Create `tests/reporting/visual.py`:

```python
from pathlib import Path

from playwright.sync_api import Page


def capture_visual_regions(page: Page, *, page_id: str, regions: list[dict], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for region in regions:
        locator = page.locator(region["selector"])
        locator.screenshot(path=str(output_dir / f"{page_id}-{region['name']}.png"))
```

- [ ] **Step 2: Capture regions in smoke test**

Modify `tests/test_ui_smoke.py` after core controls are visible:

```python
from tests.reporting.visual import capture_visual_regions
```

Inside the loop, after selector checks:

```python
        capture_visual_regions(
            apex_page,
            page_id=definition["page_id"],
            regions=definition["visual_regions"],
            output_dir=artifact_paths.screenshots,
        )
```

Add `artifact_paths` to the test function parameters.

- [ ] **Step 3: Run collection**

Run:

```bash
uv run pytest tests/test_ui_smoke.py --collect-only
```

Expected: collection succeeds.

- [ ] **Step 4: Commit**

```bash
git add tests/reporting/visual.py tests/test_ui_smoke.py
git commit -m "feat: capture visual regression regions"
```

---

### Task 9: Before/After Baseline Comparison

**Files:**
- Create: `tests/reporting/compare_baseline.py`
- Create: `tests/test_baseline_compare.py`
- Test: `tests/unit/test_compare_baseline.py`

- [ ] **Step 1: Write comparison unit tests**

Create `tests/unit/test_compare_baseline.py`:

```python
import json

from tests.reporting.compare_baseline import compare_business_summaries


def test_compare_business_summaries_reports_changed_status(tmp_path):
    before = tmp_path / "before"
    after = tmp_path / "after"
    before.mkdir()
    after.mkdir()
    (before / "business-summary.json").write_text(
        json.dumps(
            {
                "results": [
                    {
                        "page_id": "page_01",
                        "page_name": "Function 01",
                        "category": "workflow",
                        "status": "PASS",
                        "evidence": None,
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    (after / "business-summary.json").write_text(
        json.dumps(
            {
                "results": [
                    {
                        "page_id": "page_01",
                        "page_name": "Function 01",
                        "category": "workflow",
                        "status": "FAIL",
                        "evidence": "trace.zip",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    comparison = compare_business_summaries(before, after)

    assert comparison.changed == ["page_01 workflow: PASS -> FAIL"]
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
uv run pytest tests/unit/test_compare_baseline.py -v
```

Expected: FAIL with `ModuleNotFoundError` for `tests.reporting.compare_baseline`.

- [ ] **Step 3: Implement comparison helper**

Create `tests/reporting/compare_baseline.py`:

```python
from dataclasses import dataclass
import json
from pathlib import Path


@dataclass(frozen=True)
class ComparisonResult:
    changed: list[str]
    missing_after: list[str]
    added_after: list[str]

    @property
    def has_failures(self) -> bool:
        return bool(self.changed or self.missing_after)


def _load_summary(path: Path) -> dict[tuple[str, str], str]:
    payload = json.loads((path / "business-summary.json").read_text(encoding="utf-8"))
    results = {}
    for item in payload.get("results", []):
        results[(item["page_id"], item["category"])] = item["status"]
    return results


def compare_business_summaries(before_dir: Path, after_dir: Path) -> ComparisonResult:
    before = _load_summary(before_dir)
    after = _load_summary(after_dir)
    changed: list[str] = []
    missing_after: list[str] = []
    added_after: list[str] = []

    for key, before_status in before.items():
        if key not in after:
            missing_after.append(f"{key[0]} {key[1]}")
            continue
        after_status = after[key]
        if before_status != after_status:
            changed.append(f"{key[0]} {key[1]}: {before_status} -> {after_status}")

    for key in after:
        if key not in before:
            added_after.append(f"{key[0]} {key[1]}")

    return ComparisonResult(changed=changed, missing_after=missing_after, added_after=added_after)
```

- [ ] **Step 4: Add baseline comparison test**

Create `tests/test_baseline_compare.py`:

```python
from pathlib import Path

import pytest

from tests.reporting.compare_baseline import compare_business_summaries


@pytest.mark.baseline
def test_after_run_matches_before_business_summary(regression_config):
    if regression_config.run_mode != "after":
        pytest.skip("baseline comparison only runs in after mode")

    before_dir = Path(regression_config.compare_with)
    after_dir = Path(regression_config.artifact_root)
    comparison = compare_business_summaries(before_dir, after_dir)

    report = after_dir / "comparison-report.md"
    report.write_text(
        "\n".join(
            [
                "# Baseline Comparison",
                "",
                "## Changed",
                *comparison.changed,
                "",
                "## Missing After",
                *comparison.missing_after,
                "",
                "## Added After",
                *comparison.added_after,
                "",
            ]
        ),
        encoding="utf-8",
    )

    assert not comparison.has_failures
```

- [ ] **Step 5: Run unit tests**

Run:

```bash
uv run pytest tests/unit/test_compare_baseline.py -v
```

Expected: PASS.

- [ ] **Step 6: Commit**

```bash
git add tests/reporting/compare_baseline.py tests/test_baseline_compare.py tests/unit/test_compare_baseline.py
git commit -m "feat: add before after baseline comparison"
```

---

### Task 10: Final Verification and Documentation

**Files:**
- Modify: `README.md`
- Modify: `docs/superpowers/specs/2026-05-29-apex-adb-playwright-regression-design.md` only if implementation discoveries require clarification.

- [ ] **Step 1: Update README with artifact behavior**

Append to `README.md`:

```markdown
## Artifacts

The suite writes run artifacts under `artifacts/<run-mode>/`.

- `business-summary.json`: machine-readable pass/fail summary.
- `business-summary.md`: human-readable pass/fail summary.
- `api-normalized-responses/`: REST API response evidence.
- `screenshots/`: targeted UI region screenshots.
- `traces/`: reserved for Playwright traces.
- `comparison-report.md`: generated in `after` mode.

## Test Data Safety

Test data must use the `PW_REGRESSION_` prefix. UI cleanup is the default cleanup path. Database cleanup is disabled unless `ALLOW_DB_CLEANUP=true`, and any database cleanup implementation must only delete data with the configured regression prefix.
```

- [ ] **Step 2: Run unit tests**

Run:

```bash
uv run pytest tests/unit -v
```

Expected: PASS.

- [ ] **Step 3: Run collection**

Run:

```bash
uv run pytest tests --collect-only
```

Expected: collection succeeds.

- [ ] **Step 4: Run lint**

Run:

```bash
uv run ruff check .
```

Expected: PASS.

- [ ] **Step 5: Run regular mode against a configured APEX test environment**

Run after exporting real environment variables:

```bash
uv run pytest tests --run-mode=regular --env=preprod --html=artifacts/regular/report.html
```

Expected: either PASS against the real test environment, or actionable failures tied to page YAML selectors and real APEX behavior.

- [ ] **Step 6: Commit**

```bash
git add README.md docs/superpowers/specs/2026-05-29-apex-adb-playwright-regression-design.md
git commit -m "docs: document regression test execution"
```

---

## Self-Review

Spec coverage:

- Python/pytest/Playwright stack: Tasks 1, 2, 6, 7.
- Per-page independent YAML baseline data: Task 3.
- UI creation, workflow, and cleanup: Tasks 6 and 7.
- Optional guarded DB cleanup: Task 7.
- API contract validation from golden-style YAML schema rules: Task 5.
- Targeted visual capture: Task 8.
- Before/after comparison with artifacts: Tasks 4 and 9.
- Platform-neutral CI command shape: Tasks 1 and 10.
- Business and technical reporting: Tasks 4, 5, 8, 9, 10.

Placeholder scan:

- The plan intentionally uses sample APEX selectors such as `#P01_ROOT` because real APEX Static IDs are not yet available in the repository. These are executable YAML values and must be replaced with real page selectors during environment onboarding.
- No step relies on undefined functions without creating them in an earlier step.

Type consistency:

- `RegressionConfig`, `ArtifactPaths`, `BusinessSummary`, `ApiClient`, and `GenericFunctionPage` names are consistent across tasks.
- Page definitions use `dict[str, Any]` at loader boundaries and structured keys in tests.
