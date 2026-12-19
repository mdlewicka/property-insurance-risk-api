import math

import pytest

from risk import calculate_risk_score


@pytest.mark.parametrize(
    ("building_age", "previous_claims", "security_system", "expected"),
    [
        (0, 0, True, (0, "Low")),
        (9, 0, True, (0, "Low")),
        (10, 0, True, (20, "Low")),
        (29, 2, True, (40, "Medium")),
        (30, 2, True, (60, "Medium")),
        (30, 3, True, (80, "High")),
        (30, 3, False, (100, "High")),
    ],
)
def test_risk_categories_boundaries_and_scores(
    building_age,
    previous_claims,
    security_system,
    expected,
):
    assert calculate_risk_score(
        building_age,
        previous_claims,
        security_system,
    ) == expected


@pytest.mark.parametrize(
    ("building_age", "expected_points"),
    [
        (0, 0),
        (9, 0),
        (10, 20),
        (29, 20),
        (30, 40),
        (100, 40),
    ],
)
def test_building_age_boundaries(building_age, expected_points):
    score, _ = calculate_risk_score(building_age, 0, True)
    assert score == expected_points


@pytest.mark.parametrize(
    ("previous_claims", "expected_points"),
    [
        (0, 0),
        (1, 20),
        (2, 20),
        (3, 40),
        (100, 40),
    ],
)
def test_claims_boundaries(previous_claims, expected_points):
    score, _ = calculate_risk_score(0, previous_claims, True)
    assert score == expected_points


@pytest.mark.parametrize(
    ("security_system", "expected_points"),
    [
        (True, 0),
        (False, 20),
    ],
)
def test_security_system_states(security_system, expected_points):
    score, _ = calculate_risk_score(0, 0, security_system)
    assert score == expected_points


def test_minimum_score():
    assert calculate_risk_score(0, 0, True) == (0, "Low")


def test_maximum_score():
    assert calculate_risk_score(30, 3, False) == (100, "High")


@pytest.mark.parametrize("building_age", [-1, -100])
def test_negative_building_age(building_age):
    with pytest.raises(
        ValueError,
        match="building_age must be a non-negative integer",
    ):
        calculate_risk_score(building_age, 0, True)


@pytest.mark.parametrize("previous_claims", [-1, -100])
def test_negative_previous_claims(previous_claims):
    with pytest.raises(
        ValueError,
        match="previous_claims must be a non-negative integer",
    ):
        calculate_risk_score(0, previous_claims, True)


@pytest.mark.parametrize(
    "building_age",
    [True, False, 10.0, 10.5, "10", None, math.nan, math.inf, -math.inf],
)
def test_invalid_building_age_types(building_age):
    with pytest.raises(
        TypeError,
        match="building_age must be a non-negative integer",
    ):
        calculate_risk_score(building_age, 0, True)


@pytest.mark.parametrize(
    "previous_claims",
    [True, False, 1.0, 1.5, "1", None, math.nan, math.inf, -math.inf],
)
def test_invalid_previous_claim_types(previous_claims):
    with pytest.raises(
        TypeError,
        match="previous_claims must be a non-negative integer",
    ):
        calculate_risk_score(0, previous_claims, True)


@pytest.mark.parametrize(
    "security_system",
    [1, 0, 1.0, 0.0, "yes", "no", None, math.nan, math.inf],
)
def test_invalid_security_system_types(security_system):
    with pytest.raises(
        TypeError,
        match="security_system must be a boolean",
    ):
        calculate_risk_score(0, 0, security_system)
