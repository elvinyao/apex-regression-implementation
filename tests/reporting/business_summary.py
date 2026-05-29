import json
from dataclasses import asdict, dataclass
from pathlib import Path

ACCEPTED_STATUSES = {"PASS", "FAIL", "WARN", "SKIP"}
STATUS_PRIORITY = {"FAIL": 0, "WARN": 1, "PASS": 2, "SKIP": 3}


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
        if result.status not in ACCEPTED_STATUSES:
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

        grouped_results: dict[tuple[str, str], list[CheckResult]] = {}
        for result in self.results:
            grouped_results.setdefault((result.page_id, result.page_name), []).append(result)

        for (page_id, page_name), results in grouped_results.items():
            page_status = min(results, key=lambda result: STATUS_PRIORITY[result.status]).status
            lines.append(f"Page {page_id} - {page_name}: {page_status}")
            for result in results:
                lines.append(f"  {result.category}: {result.status}")
                if result.evidence:
                    lines.append(f"  evidence: {result.evidence}")
            lines.append("")

        return "\n".join(lines)
