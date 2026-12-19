import json
import math

import pytest
from fastapi.testclient import TestClient

from app import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.parametrize(
    ("request_body", "expected_score", "expected_category"),
    [
        (
            {
                "building_age": 0,
                "previous_claims": 0,
                "security_system": True,
            },
            0,
            "Low",
        ),
        (
            {
                "building_age": 10,
                "previous_claims": 1,
                "security_system": True,
            },
            40,
            "Medium",
        ),
        (
            {
                "building_age": 30,
                "previous_claims": 3,
                "security_system": True,
            },
            80,
            "High",
        ),
    ],
)
def test_predict_success_and_response_structure(
    request_body,
    expected_score,
    expected_category,
):
    response = client.post("/predict", json=request_body)

    assert response.status_code == 200
    assert response.json() == {
        "risk_score": expected_score,
        "risk_category": expected_category,
    }
    assert isinstance(response.json()["risk_score"], int)
    assert isinstance(response.json()["risk_category"], str)


@pytest.mark.parametrize(
    ("request_body", "missing_field"),
    [
        (
            {"previous_claims": 0, "security_system": True},
            "building_age",
        ),
        (
            {"building_age": 0, "security_system": True},
            "previous_claims",
        ),
        (
            {"building_age": 0, "previous_claims": 0},
            "security_system",
        ),
    ],
)
def test_predict_rejects_missing_inputs(request_body, missing_field):
    response = client.post("/predict", json=request_body)

    assert response.status_code == 422
    assert missing_field in {
        error["loc"][-1] for error in response.json()["detail"]
    }


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("building_age", -1),
        ("previous_claims", -1),
    ],
)
def test_predict_rejects_negative_counts(field, value):
    request_body = {
        "building_age": 0,
        "previous_claims": 0,
        "security_system": True,
    }
    request_body[field] = value

    response = client.post("/predict", json=request_body)

    assert response.status_code == 422
    assert any(error["loc"][-1] == field for error in response.json()["detail"])


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("building_age", True),
        ("building_age", 1.5),
        ("building_age", "1"),
        ("building_age", None),
        ("building_age", math.nan),
        ("building_age", math.inf),
        ("building_age", -math.inf),
        ("previous_claims", False),
        ("previous_claims", 1.5),
        ("previous_claims", "1"),
        ("previous_claims", None),
        ("previous_claims", math.nan),
        ("previous_claims", math.inf),
        ("previous_claims", -math.inf),
    ],
)
def test_predict_rejects_non_strict_integer_inputs(field, value):
    request_body = {
        "building_age": 0,
        "previous_claims": 0,
        "security_system": True,
    }
    request_body[field] = value

    response = client.post(
        "/predict",
        content=json.dumps(request_body, allow_nan=True),
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 422
    assert any(error["loc"][-1] == field for error in response.json()["detail"])


@pytest.mark.parametrize(
    ("value", "expected_input"),
    [
        ({"nested": [math.nan]}, {"nested": ["nan"]}),
        ([{"nested": math.inf}], [{"nested": "inf"}]),
        (
            {"outer": [{"value": -math.inf}]},
            {"outer": [{"value": "-inf"}]},
        ),
    ],
)
def test_predict_rejects_nested_non_finite_values(value, expected_input):
    response = client.post(
        "/predict",
        content=json.dumps(
            {
                "building_age": value,
                "previous_claims": 0,
                "security_system": True,
            },
            allow_nan=True,
        ),
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 422
    error = next(
        error
        for error in response.json()["detail"]
        if error["loc"][-1] == "building_age"
    )
    assert error["input"] == expected_input


@pytest.mark.parametrize(
    "value",
    [
        1,
        0,
        1.0,
        "true",
        "false",
        None,
        math.nan,
        math.inf,
    ],
)
def test_predict_rejects_non_boolean_security_system(value):
    response = client.post(
        "/predict",
        content=json.dumps(
            {
                "building_age": 0,
                "previous_claims": 0,
                "security_system": value,
            },
            allow_nan=True,
        ),
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 422
    assert any(
        error["loc"][-1] == "security_system"
        for error in response.json()["detail"]
    )


def test_predict_rejects_non_json_request_body():
    response = client.post(
        "/predict",
        content="not json",
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 422
