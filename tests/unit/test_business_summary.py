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
