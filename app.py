"""HTTP API for the demonstration property insurance risk scorer."""

import math
from typing import Annotated, Literal

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from risk import RiskCategory, calculate_risk_score

NonNegativeStrictInt = Annotated[int, Field(strict=True, ge=0)]
RiskScore = Annotated[int, Field(strict=True, ge=0, le=100)]


class PredictionRequest(BaseModel):
    """Validated inputs required to calculate a property risk score."""

    building_age: NonNegativeStrictInt
    previous_claims: NonNegativeStrictInt
    security_system: bool = Field(strict=True)


class PredictionResponse(BaseModel):
    """Risk score and category returned by the scoring engine."""

    risk_score: RiskScore
    risk_category: RiskCategory


class HealthResponse(BaseModel):
    """Health status returned by the service."""

    status: Literal["ok"]


app = FastAPI(
    title="Property Insurance Risk Scoring API",
    description=(
        "A demonstration API for a rule-based property insurance risk scorer. "
        "This system is for demonstration purposes only and is not a validated "
        "actuarial model. Do not use it to make real insurance or underwriting "
        "decisions."
    ),
    version="1.0.0",
)


def _sanitize_json_value(value: object) -> object:
    if isinstance(value, float) and not math.isfinite(value):
        return repr(value)
    if isinstance(value, dict):
        return {
            key: _sanitize_json_value(nested_value)
            for key, nested_value in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [_sanitize_json_value(item) for item in value]
    return value


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """Return validation details as JSON, including for non-finite numbers."""
    errors = _sanitize_json_value(exc.errors())
    return JSONResponse(status_code=422, content={"detail": errors})


@app.get(
    "/health",
    response_model=HealthResponse,
    summary="Check API health",
)
def health_check() -> HealthResponse:
    """Report that the API process is responsive."""
    return HealthResponse(status="ok")


@app.post(
    "/predict",
    response_model=PredictionResponse,
    summary="Calculate a demonstration risk score",
    description=(
        "Returns a rule-based demonstration score. This is not a validated "
        "actuarial model and must not be used for real underwriting decisions."
    ),
)
def predict(request: PredictionRequest) -> PredictionResponse:
    """Calculate a risk score using the existing scoring engine."""
    risk_score, risk_category = calculate_risk_score(
        building_age=request.building_age,
        previous_claims=request.previous_claims,
        security_system=request.security_system,
    )
    return PredictionResponse(
        risk_score=risk_score,
        risk_category=risk_category,
    )
