from collections.abc import Mapping
from typing import Any

from jsonschema import Draft202012Validator


def validate_contract(
    contract: Mapping[str, Any],
    *,
    status_code: int,
    headers: Mapping[str, str],
    body: Any,
) -> list[str]:
    failures: list[str] = []

    expected_status = contract.get("expected_status")
    if status_code != expected_status:
        failures.append(f"Expected status {expected_status}, got {status_code}")

    normalized_headers = {name.lower(): value for name, value in headers.items()}
    for header in contract.get("required_headers", []):
        if header.lower() not in normalized_headers:
            failures.append(f"Missing required header: {header}")

    schema = contract.get("schema")
    if schema:
        validator = Draft202012Validator(schema)
        errors = sorted(validator.iter_errors(body), key=lambda error: list(error.path))
        failures.extend(error.message for error in errors)

    return failures
