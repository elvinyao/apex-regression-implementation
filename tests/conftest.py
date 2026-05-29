from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from tests.api.client import ApiClient
from tests.config import RegressionConfig
from tests.data_loader import load_page_definitions
from tests.reporting.artifacts import ArtifactPaths
from tests.reporting.business_summary import BusinessSummary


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


@pytest.fixture(scope="session")
def artifact_paths(artifact_root: Path) -> ArtifactPaths:
    paths = ArtifactPaths(artifact_root)
    paths.ensure()
    return paths


@pytest.fixture(scope="session")
def api_client(regression_config: RegressionConfig) -> ApiClient:
    return ApiClient(
        base_url=regression_config.api_base_url,
        username=regression_config.apex_username,
        password=regression_config.apex_password,
    )


@pytest.fixture(scope="session")
def business_summary(
    pytestconfig: pytest.Config,
    regression_config: RegressionConfig,
) -> BusinessSummary:
    summary = BusinessSummary(
        run_mode=regression_config.run_mode,
        env_name=regression_config.env_name,
    )
    pytestconfig._regression_business_summary = summary
    pytestconfig._regression_artifact_root = Path(regression_config.artifact_root)
    return summary


@pytest.fixture(scope="session")
def page_definitions() -> list[dict[str, Any]]:
    return load_page_definitions(Path(__file__).parent / "data")


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    summary = getattr(session.config, "_regression_business_summary", None)
    artifact_root = getattr(session.config, "_regression_artifact_root", None)
    if summary is not None and artifact_root is not None:
        summary.write(artifact_root)
