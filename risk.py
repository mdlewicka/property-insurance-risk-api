"""Rule-based property insurance risk scoring."""

from typing import Literal

RiskCategory = Literal["Low", "Medium", "High"]

LOW_AGE_LIMIT = 10
MEDIUM_AGE_LIMIT = 30

NEW_BUILDING_POINTS = 0
MIDDLE_AGE_POINTS = 20
OLD_BUILDING_POINTS = 40

NO_CLAIMS_POINTS = 0
FEW_CLAIMS_POINTS = 20
MANY_CLAIMS_POINTS = 40

SECURITY_PRESENT_POINTS = 0
SECURITY_ABSENT_POINTS = 20

LOW_CATEGORY_LIMIT = 30
MEDIUM_CATEGORY_LIMIT = 70
FEW_CLAIMS_LIMIT = 2


def calculate_risk_score(
    building_age: int,
    previous_claims: int,
    security_system: bool,
) -> tuple[int, RiskCategory]:
    """Calculate a property insurance risk score and category.

    Args:
        building_age: Building age in whole years. Must be a non-negative integer.
        previous_claims: Number of previous claims. Must be a non-negative integer.
        security_system: Whether a security system is present.

    Returns:
        A tuple containing the risk score (0–100) and category ("Low", "Medium",
        or "High").

    Raises:
        TypeError: If building_age or previous_claims is not an integer, or
            security_system is not a boolean.
        ValueError: If building_age or previous_claims is negative.
    """
    if type(building_age) is not int:
        raise TypeError("building_age must be a non-negative integer")
    if building_age < 0:
        raise ValueError("building_age must be a non-negative integer")

    if type(previous_claims) is not int:
        raise TypeError("previous_claims must be a non-negative integer")
    if previous_claims < 0:
        raise ValueError("previous_claims must be a non-negative integer")

    if type(security_system) is not bool:
        raise TypeError("security_system must be a boolean")

    if building_age < LOW_AGE_LIMIT:
        age_points = NEW_BUILDING_POINTS
    elif building_age < MEDIUM_AGE_LIMIT:
        age_points = MIDDLE_AGE_POINTS
    else:
        age_points = OLD_BUILDING_POINTS

    if previous_claims == 0:
        claims_points = NO_CLAIMS_POINTS
    elif previous_claims <= FEW_CLAIMS_LIMIT:
        claims_points = FEW_CLAIMS_POINTS
    else:
        claims_points = MANY_CLAIMS_POINTS

    security_points = (
        SECURITY_PRESENT_POINTS
        if security_system
        else SECURITY_ABSENT_POINTS
    )

    risk_score = age_points + claims_points + security_points

    if risk_score < LOW_CATEGORY_LIMIT:
        risk_category = "Low"
    elif risk_score < MEDIUM_CATEGORY_LIMIT:
        risk_category = "Medium"
    else:
        risk_category = "High"

    return risk_score, risk_category