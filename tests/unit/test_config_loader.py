from pathlib import Path

from tests.config import RegressionConfig
from tests.data_loader import load_page_definitions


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


def test_load_page_definitions_reads_yaml_files(tmp_path: Path):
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


def test_load_page_definitions_raises_for_empty_data_dir(tmp_path: Path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()

    try:
        load_page_definitions(data_dir)
    except ValueError as exc:
        assert "No page definitions found" in str(exc)
    else:
        raise AssertionError("expected empty data directory to raise ValueError")


def test_load_page_definitions_raises_for_missing_required_key(tmp_path: Path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "page_01.yaml").write_text(
        """
page_id: page_01
name: Function 01
path: /page-01
selectors: {}
cleanup: {}
tasks: {}
api_contracts: []
""",
        encoding="utf-8",
    )

    try:
        load_page_definitions(data_dir)
    except ValueError as exc:
        message = str(exc)
        assert "page_01.yaml" in message
        assert "visual_regions" in message
    else:
        raise AssertionError("expected missing required key to raise ValueError")


def test_load_page_definitions_raises_for_non_mapping_yaml(tmp_path: Path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "page_01.yaml").write_text("- page_01\n", encoding="utf-8")

    try:
        load_page_definitions(data_dir)
    except ValueError as exc:
        message = str(exc)
        assert "page_01.yaml" in message
        assert "mapping" in message
    else:
        raise AssertionError("expected non-mapping YAML to raise ValueError")


def test_load_page_definitions_reads_real_data_directory():
    data_dir = Path(__file__).parents[1] / "data"

    pages = load_page_definitions(data_dir)
    page_ids = [page["page_id"] for page in pages]

    assert len(pages) == 10
    assert len(set(page_ids)) == 10
