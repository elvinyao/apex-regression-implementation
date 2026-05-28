from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml

REQUIRED_PAGE_KEYS = {
    "page_id",
    "name",
    "path",
    "selectors",
    "cleanup",
    "tasks",
    "api_contracts",
    "visual_regions",
}


def load_page_definitions(data_dir: Path) -> list[dict[str, Any]]:
    pages: list[dict[str, Any]] = []
    for path in sorted(data_dir.glob("page_*.yaml")):
        with path.open("r", encoding="utf-8") as file:
            data = yaml.safe_load(file)
        if not isinstance(data, Mapping):
            raise ValueError(f"{path} must contain a top-level mapping")
        missing = REQUIRED_PAGE_KEYS - set(data)
        if missing:
            joined = ", ".join(sorted(missing))
            raise ValueError(f"{path} is missing required keys: {joined}")
        pages.append(data)
    if not pages:
        raise ValueError(f"No page definitions found in {data_dir}")
    return pages
