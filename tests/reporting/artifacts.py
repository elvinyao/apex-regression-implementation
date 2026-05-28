from pathlib import Path


class ArtifactPaths:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.screenshots = root / "screenshots"
        self.traces = root / "traces"
        self.api_responses = root / "api-normalized-responses"
        self.api_schemas = root / "api-schemas"

    def ensure(self) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        self.screenshots.mkdir(parents=True, exist_ok=True)
        self.traces.mkdir(parents=True, exist_ok=True)
        self.api_responses.mkdir(parents=True, exist_ok=True)
        self.api_schemas.mkdir(parents=True, exist_ok=True)
