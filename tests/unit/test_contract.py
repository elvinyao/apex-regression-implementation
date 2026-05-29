from tests.api.contract import validate_contract


def test_validate_contract_accepts_matching_response():
    contract = {
        "expected_status": 200,
        "required_headers": ["content-type"],
        "schema": {
            "type": "object",
            "required": ["task_name", "status"],
            "properties": {
                "task_name": {"type": "string"},
                "status": {"type": "string"},
            },
        },
    }

    failures = validate_contract(
        contract,
        status_code=200,
        headers={"Content-Type": "application/json"},
        body={"task_name": "PW_REGRESSION_PAGE_01_NORMAL", "status": "SUCCESS"},
    )

    assert failures == []


def test_validate_contract_reports_schema_errors():
    contract = {
        "expected_status": 201,
        "required_headers": ["content-type", "x-request-id"],
        "schema": {
            "type": "object",
            "required": ["task_name", "status"],
            "properties": {
                "task_name": {"type": "string"},
                "status": {"type": "string"},
            },
        },
    }

    failures = validate_contract(
        contract,
        status_code=200,
        headers={"Content-Type": "application/json"},
        body={"task_name": 123},
    )

    assert "Expected status 201, got 200" in failures
    assert "Missing required header: x-request-id" in failures
    assert any("'status' is a required property" in failure for failure in failures)
    assert any("123 is not of type 'string'" in failure for failure in failures)
