import os
from dataclasses import dataclass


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
