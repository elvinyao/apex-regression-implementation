from collections.abc import Mapping
from typing import Any

import httpx


class ApiClient:
    def __init__(self, *, base_url: str, username: str, password: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.auth = (username, password)

    def request_json(
        self,
        method: str,
        path: str,
        path_params: Mapping[str, Any] | None = None,
    ) -> tuple[int, dict[str, str], Any]:
        formatted_path = path.format(**(path_params or {}))
        url = f"{self.base_url}/{formatted_path.lstrip('/')}"
        with httpx.Client(auth=self.auth, timeout=30.0) as client:
            response = client.request(method, url)

        try:
            body = response.json()
        except ValueError:
            body = {"raw_body": response.text}

        return response.status_code, dict(response.headers), body
