# APEX ADB Playwright Regression Design

## Purpose

Build a Python-based regression test suite for an Oracle ADB-hosted APEX application. The suite checks whether periodic Oracle ADB upgrades break the APEX UI, page workflows, group switching, settings controls, task execution, bot progress writeback, or REST API contracts.

The first release targets a preproduction/test environment and focuses on upgrade confidence, not exhaustive business coverage.

## Scope

The application has 10 functional pages. Each page represents a different function and has its own settings, group switching behavior, task inputs, execution flow, UI status display, and related REST API usage.

The suite will cover:

- APEX built-in username/password login.
- UI smoke checks for all 10 pages.
- Settings button and group switching checks.
- Page-specific baseline data creation through the UI.
- One simple normal workflow.
- Several important abnormal workflows.
- Bot progress/status writeback checks, expected to complete within seconds to tens of seconds.
- REST API endpoint and JSON schema contract checks.
- Upgrade-before and upgrade-after artifact comparison.
- Technical reports for debugging and business summaries for release decisions.

Out of scope for the first release:

- Full business branch coverage for every page.
- Production read/write testing.
- Full-page pixel-perfect screenshot comparison as the main pass/fail mechanism.
- Assuming test data persists between pre-upgrade and post-upgrade runs.

## Recommended Approach

Use Python layered regression tests:

- Python 3.13 as the project interpreter.
- `pytest` as the test runner.
- `pytest-playwright` and Playwright Python for UI automation.
- `uv` for dependency locking, environment synchronization, and command execution.
- `httpx` for REST API checks.
- `jsonschema` for API response validation.
- `PyYAML` for per-page test data definitions.
- `pytest-html` for the first technical report implementation.
- `Pillow` and `pixelmatch`-style comparison only for targeted visual checks.
- `ruff` for linting.

The CI design must stay platform independent. GitLab CI and Jenkins should only provide environment variables, run the same commands, and archive artifacts.

## Replayable Baseline

Upgrade-before and upgrade-after runs may be separated by about one day. This is supported by using a replayable baseline.

The baseline is not a set of database rows that must survive across the upgrade window. It is a versioned test definition:

- Test data templates.
- Page workflows.
- Expected UI states.
- REST API contract rules.
- Screenshot regions and masking rules.
- Cleanup behavior.

Before the upgrade, the suite creates the baseline data, executes checks, stores artifacts, and deletes the data. After the upgrade, it creates the same logical baseline data again from the same definitions, executes the same checks, compares against the saved pre-upgrade artifacts, and deletes the data again.

## Test Data Lifecycle

Each page owns independent test data because the 10 pages represent different functions.

Each page may define:

- Test group data.
- Test settings.
- One normal task.
- Several abnormal tasks.
- API endpoints used by that page.
- Cleanup search keys.
- Screenshot regions.

Data names should use a stable regression prefix, such as:

```text
PW_REGRESSION_PAGE_01_NORMAL
PW_REGRESSION_PAGE_01_ERROR_MISSING_FIELD
PW_REGRESSION_PAGE_02_NORMAL
```

A run may also include a `run_id` for reporting and traceability, but cleanup must be able to find all data by the stable test prefix.

The lifecycle for each page is:

1. Pre-cleanup: search for old data with the page's test prefix and delete it through the UI when possible.
2. Setup via UI: create page-specific group/settings/task data through the APEX page.
3. Execute workflows: run the normal and abnormal paths selected for the first release.
4. Verify: check UI status, REST API response structure, and bot writeback.
5. Teardown: delete data through the UI.
6. Fallback cleanup: if UI cleanup fails, record residual keys and optionally run a database or management-script cleanup.

UI creation is important because it validates the APEX controls. Cleanup should use UI first, but database or management-script cleanup may be allowed as a guarded fallback in test environments.

Database fallback cleanup must be disabled by default and explicitly enabled:

```text
ALLOW_DB_CLEANUP=false
TEST_DATA_PREFIX=PW_REGRESSION_
```

Any fallback SQL or script must only delete records matching the regression prefix.

## Locator Strategy

APEX pages may have a mix of stable and unstable elements. Locator logic must be centralized in page objects rather than scattered through test cases.

Locator priority:

1. Stable APEX Static ID, label, role, or accessible name.
2. Region/card/table-scoped locators.
3. Text, table header, adjacent label, or row-content combinations.
4. CSS structure or positional locators only inside page-specific helpers.

Tests should express business actions, not DOM details:

```python
page01.select_group(group_name)
page01.open_settings()
page01.save_settings(settings)
page01.create_task(task)
page01.expect_task_status(task_name, "SUCCESS")
```

## Project Structure

The initial repository should use this structure:

```text
tests/
  conftest.py
  test_ui_smoke.py
  test_page_workflows.py
  test_api_contracts.py

  pages/
    login_page.py
    base_apex_page.py
    page_01.py
    page_02.py
    ...
    page_10.py

  data/
    page_01.yaml
    page_02.yaml
    ...
    page_10.yaml

  api/
    client.py
    contract.py
    schemas/

  cleanup/
    ui_cleanup.py
    db_cleanup.py

  reporting/
    business_summary.py
    compare_baseline.py
```

## REST API Contract Testing

There is no formal OpenAPI or Swagger source at the start. The first release will use stable current responses as golden samples, then validate future responses with schema and contract rules.

API checks include:

- Endpoint path.
- HTTP method.
- Authentication.
- Expected status code.
- Important response headers.
- Required JSON fields.
- Field types.
- Enumerated values.
- Dynamic-field handling for task IDs, timestamps, progress values, and generated messages.

API validation should not rely on byte-for-byte JSON equality. Dynamic fields must be normalized or represented as schema rules.

## Visual Comparison

Visual comparison is useful but must not be the only release decision.

The first release should use targeted screenshots for important regions, such as:

- Settings panels.
- Task list/status regions.
- Error message regions.
- Group selector area.

Dynamic content should be masked before comparison, including:

- Timestamps.
- Task IDs.
- User names.
- Progress counters.
- Generated message text when it is expected to vary.

Full-page screenshots may be saved for human review, but they should not be the primary hard-fail signal in the first release.

## Run Modes

The suite supports three run modes:

```text
before
after
regular
```

`before` runs before the Oracle ADB upgrade and stores baseline artifacts.

`after` runs after the upgrade, replays the same test definitions, and compares results with the saved `before` artifacts.

`regular` runs as a normal health check without upgrade comparison.

Example commands:

```bash
uv run pytest tests --run-mode=before --env=preprod
uv run pytest tests --run-mode=after --env=preprod --compare-with=artifacts/before
uv run pytest tests --run-mode=regular --env=preprod
```

## Configuration

Sensitive and environment-specific values must come from environment variables:

```text
APEX_BASE_URL
APEX_USERNAME
APEX_PASSWORD
API_BASE_URL
TEST_DATA_PREFIX
ALLOW_DB_CLEANUP
BASELINE_ARTIFACT_DIR
```

The same commands should work locally, in GitLab CI, and in Jenkins.

## Artifacts and Reports

Pre-upgrade artifacts:

```text
artifacts/before/
  report.html
  business-summary.json
  api-normalized-responses/
  api-schemas/
  screenshots/
  traces/
```

Post-upgrade artifacts:

```text
artifacts/after/
  report.html
  business-summary.json
  api-normalized-responses/
  screenshots/
  traces/
  comparison-report.md
```

Reports serve two audiences:

- Technical report: pytest/Playwright report, screenshots, traces, and debugging details.
- Business summary: pass/fail status by page and by check category.

Example business summary:

```text
Page 01 - Function A: PASS
  UI smoke: PASS
  normal workflow: PASS
  error workflow: PASS
  API contract: PASS
  visual check: PASS
  cleanup: PASS

Page 02 - Function B: FAIL
  UI smoke: PASS
  normal workflow: FAIL
  API contract: PASS
  cleanup: PASS
  evidence: artifacts/traces/page_02.zip
```

## CI Integration

The repository should expose platform-neutral `uv` commands. GitLab CI and Jenkins should only:

1. Run `uv sync` to install locked dependencies.
2. Install Playwright browsers.
3. Provide secrets and environment variables.
4. Run linting through `uv run ruff check .`.
5. Run pytest through `uv run pytest`.
6. Archive artifacts.

Recommended command sequence for the first implementation:

```bash
uv sync --locked
uv run playwright install --with-deps chromium
uv run ruff check .
uv run pytest tests --run-mode=before --env=preprod
```

GitLab CI and Jenkins configuration files can be added after the test suite runs reliably from a local or test-server command line. Until then, the test command is the stable interface.

## Risks and Mitigations

APEX DOM instability:
Centralize locator logic in page objects and prefer stable IDs, labels, roles, and region-scoped locators.

Cleanup failure:
Use UI cleanup first, record residual data, and allow guarded database fallback only in the test environment.

Visual diff noise:
Compare targeted regions, mask dynamic content, and treat screenshots as supporting evidence rather than the only pass/fail signal.

API golden sample drift:
Normalize dynamic fields and validate schemas/contracts instead of raw JSON equality.

Long upgrade interval:
Use replayable baseline definitions and stored artifacts, not persistent database state.

CI platform uncertainty:
Keep commands platform-neutral and integrate GitLab/Jenkins only after local/test-server execution is reliable.

## Approval Status

The selected design is Python layered regression with independent replayable data per page:

- Python and pytest-based.
- Playwright UI automation.
- REST API contract checks.
- Per-page baseline data.
- UI data creation and UI cleanup.
- Optional guarded database cleanup fallback.
- Upgrade-before and upgrade-after artifact comparison.
