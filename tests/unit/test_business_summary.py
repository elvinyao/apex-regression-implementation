import json
from types import SimpleNamespace

import pytest

from tests.conftest import pytest_sessionfinish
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


def test_business_summary_groups_markdown_by_page():
    summary = BusinessSummary(run_mode="before", env_name="preprod")
    summary.add(
        CheckResult(
            page_id="page_01",
            page_name="Function 01",
            category="ui_smoke",
            status="PASS",
        )
    )
    summary.add(
        CheckResult(
            page_id="page_01",
            page_name="Function 01",
            category="api_contract",
            status="WARN",
            evidence="schema drift reviewed",
        )
    )

    markdown = summary.to_markdown()

    assert markdown.count("Page page_01 - Function 01") == 1
    assert "  ui_smoke: PASS" in markdown
    assert "  api_contract: WARN" in markdown
    assert "  evidence: schema drift reviewed" in markdown


def test_business_summary_rejects_invalid_status():
    summary = BusinessSummary(run_mode="before", env_name="preprod")

    with pytest.raises(ValueError, match="Invalid check status: UNKNOWN"):
        summary.add(
            CheckResult(
                page_id="page_01",
                page_name="Function 01",
                category="ui_smoke",
                status="UNKNOWN",
            )
        )


def test_business_summary_writes_empty_summary(tmp_path):
    summary = BusinessSummary(run_mode="regular", env_name="preprod")

    summary.write(tmp_path)

    data = json.loads((tmp_path / "business-summary.json").read_text(encoding="utf-8"))
    markdown = (tmp_path / "business-summary.md").read_text(encoding="utf-8")

    assert data == {"run_mode": "regular", "env_name": "preprod", "results": []}
    assert markdown == "# Business Summary (preprod, regular)\n"


def test_pytest_sessionfinish_writes_business_summary(tmp_path):
    summary = BusinessSummary(run_mode="regular", env_name="preprod")
    summary.add(
        CheckResult(
            page_id="page_01",
            page_name="Function 01",
            category="ui_smoke",
            status="PASS",
        )
    )
    session = SimpleNamespace(
        config=SimpleNamespace(
            _regression_business_summary=summary,
            _regression_artifact_root=tmp_path,
        )
    )

    pytest_sessionfinish(session, 0)

    assert (tmp_path / "business-summary.json").exists()
    assert (tmp_path / "business-summary.md").exists()


def test_pytest_sessionfinish_ignores_missing_business_summary(tmp_path):
    session = SimpleNamespace(config=SimpleNamespace())

    pytest_sessionfinish(session, 0)

    assert list(tmp_path.iterdir()) == []
