import json
from typing import Any

import pytest

from tests.api.client import ApiClient
from tests.api.contract import validate_contract
from tests.reporting.artifacts import ArtifactPaths


@pytest.mark.api
def test_page_api_contracts(
    page_definitions: list[dict[str, Any]],
    api_client: ApiClient,
    artifact_paths: ArtifactPaths,
):
    for page in page_definitions:
        path_params = {"task_name": page["tasks"]["normal"]["name"]}
        for contract in page["api_contracts"]:
            status_code, headers, body = api_client.request_json(
                contract["method"],
                contract["path"],
                path_params=path_params,
            )
            artifact_path = artifact_paths.api_responses / (
                f"{page['page_id']}_{contract['name']}.json"
            )
            artifact_path.write_text(
                json.dumps(
                    {
                        "status_code": status_code,
                        "headers": headers,
                        "body": body,
                    },
                    indent=2,
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )

            failures = validate_contract(
                contract,
                status_code=status_code,
                headers=headers,
                body=body,
            )

            assert failures == []
