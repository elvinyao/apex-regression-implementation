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
