import json
from dataclasses import asdict, dataclass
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
