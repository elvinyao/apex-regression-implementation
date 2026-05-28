from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from tests.config import RegressionConfig
from tests.data_loader import load_page_definitions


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
def page_definitions() -> list[dict[str, Any]]:
    return load_page_definitions(Path(__file__).parent / "data")
