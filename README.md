# Property Insurance Risk Scoring API

[![Python CI](https://github.com/mdlewicka/property-insurance-risk-api/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/mdlewicka/property-insurance-risk-api/actions/workflows/ci.yml?query=branch%3Amain)

A rule-based REST API demonstrating property risk scoring with Python, FastAPI,
and Pydantic, with strict input validation, automated tests, and continuous
integration. This educational demonstration project is not a machine-learning
system or a validated actuarial model.

## Overview

The API accepts a building's age, previous claim count, and security-system
status. It applies fixed scoring rules and returns an integer score from 0 to
100 along with a `Low`, `Medium`, or `High` category.

Key features:

- FastAPI endpoints for health checks and risk predictions.
- Strict request validation using Pydantic models.
- A separately defined, typed scoring function.
- Unit and API tests using pytest and FastAPI's `TestClient`.
- Ruff linting and GitHub Actions continuous integration.

## Technology stack

| Technology | Use |
| --- | --- |
| Python 3.12 | Application and test runtime used by CI |
| FastAPI | HTTP API and generated OpenAPI documentation |
| Pydantic | Request and response validation; installed through FastAPI |
| Uvicorn | Local ASGI server |
| pytest | Unit and API tests |
| Ruff | Linting and import-order checks |
| GitHub Actions | Lint and test workflow |

## Architecture

```text
                         +----------------------+
                         |       Client         |
                         +----------+-----------+
                                    |
                    +---------------+---------------+
                    |                               |
               GET /health                    POST /predict
                    |                               |
                    v                               v
             Health response              Pydantic validation
                                                    |
                                                    v
                                        calculate_risk_score()
                                                    |
                                                    v
                                      Validated score and category
```

`app.py` defines the HTTP routes and Pydantic models. The prediction route
passes validated values to `calculate_risk_score()` in `risk.py` and uses its
result to construct the response. The health route returns a simple status and
does not check external services.

## Repository structure

```text
.
├── .github/
│   └── workflows/
│       └── ci.yml
├── tests/
│   ├── test_api.py
│   └── test_risk.py
├── .gitignore
├── README.md
├── app.py
├── risk.py
├── requirements.txt
├── requirements-dev.txt
└── ruff.toml
```

## Scoring methodology

The score is the sum of three fixed contributions:

| Factor | Input | Points |
| --- | --- | ---: |
| Building age | 0–9 years | 0 |
| Building age | 10–29 years | 20 |
| Building age | 30 or more years | 40 |
| Previous claims | 0 claims | 0 |
| Previous claims | 1–2 claims | 20 |
| Previous claims | 3 or more claims | 40 |
| Security system | Present | 0 |
| Security system | Absent | 20 |

The category is assigned from the combined score:

| Score | Category |
| ---: | --- |
| 0–29 | Low |
| 30–69 | Medium |
| 70–100 | High |

Each component contributes a multiple of 20, so the scores currently reachable
by the rules are `0`, `20`, `40`, `60`, `80`, and `100`. Consequently, the
reachable Low scores are 0 and 20, Medium scores are 40 and 60, and High scores
are 80 and 100.

This is a deterministic rule-based calculation, not machine learning. Its
weights and thresholds are illustrative and have not been actuarially
validated.

## Installation

Clone the repository and move into the project directory:

```bash
git clone https://github.com/mdlewicka/property-insurance-risk-api.git
cd property-insurance-risk-api
```

Install Python 3.12 before continuing. From the repository root, create and
activate a virtual environment.

On macOS or Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

In Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the development requirements:

```bash
python -m pip install -r requirements-dev.txt
```

`requirements-dev.txt` includes `requirements.txt`, so this installs both the
runtime dependencies and the tools needed for tests and linting. To install
only the runtime dependencies, use `python -m pip install -r requirements.txt`.

## Run the API

From the repository root, start the development server:

```bash
uvicorn app:app --reload
```

By default, the API is available at `http://127.0.0.1:8000`. FastAPI provides
interactive API documentation at:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- OpenAPI schema: `http://127.0.0.1:8000/openapi.json`

Example request from a macOS/Linux shell:

```bash
curl -X POST "http://127.0.0.1:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"building_age":30,"previous_claims":3,"security_system":true}'
```

The response for this example is:

```json
{
  "risk_score": 80,
  "risk_category": "High"
}
```

## API

### `GET /health`

Returns an API process health response. No request body is required.

```json
{
  "status": "ok"
}
```

Successful requests return HTTP `200`.

### `POST /predict`

Calculates a score for a property. All fields are required.

#### Request

```json
{
  "building_age": 30,
  "previous_claims": 3,
  "security_system": true
}
```

#### Successful response

The example inputs produce a score of 80 and a `High` category:

```json
{
  "risk_score": 80,
  "risk_category": "High"
}
```

Successful predictions return HTTP `200`. The response contains an integer
`risk_score` from 0 to 100 and a `risk_category` of `Low`, `Medium`, or `High`.

#### Input validation and errors

| Field | Requirement |
| --- | --- |
| `building_age` | Strict integer greater than or equal to 0 |
| `previous_claims` | Strict integer greater than or equal to 0 |
| `security_system` | Strict JSON boolean (`true` or `false`) |

Booleans are not accepted as integers, and numeric strings or floating-point
values are not coerced. Missing fields and invalid values return HTTP `422`
with a JSON `detail` array describing the validation errors. For example, a
negative `building_age` produces an error in this form:

```json
{
  "detail": [
    {
      "type": "greater_than_equal",
      "loc": ["body", "building_age"],
      "msg": "Input should be greater than or equal to 0",
      "input": -1,
      "ctx": {
        "ge": 0
      }
    }
  ]
}
```

The API sanitizes non-finite floating-point values in validation details,
including values nested inside objects or arrays, so the error response remains
JSON serializable. Such values are not valid inputs for the scoring fields.

## Tests and code quality

Install `requirements-dev.txt` as described above, then run the complete test
suite:

```bash
python -m pytest -q
```

The suite currently contains 88 automated tests covering scoring rules and
boundaries, input validation, API success and error responses, response
structure, and nested non-finite values. This describes test coverage areas,
not a code coverage percentage.

Run Ruff from the repository root:

```bash
ruff check .
```

The root `ruff.toml` sets the Python target to `py312`, a line length of 88,
and enables the `E`, `F`, and `I` rule families. This covers pycodestyle,
Pyflakes, and import conventions.

## Continuous integration

The `Python CI` workflow in `.github/workflows/ci.yml` runs on pushes and pull
requests. It uses an Ubuntu GitHub-hosted runner, sets up Python 3.12, installs
`requirements-dev.txt`, runs `ruff check .`, and executes the complete pytest
suite. Workflow permissions are limited to `contents: read`.

The workflow validates code quality and tests only. It does not deploy the
application, perform security scanning, or generate code-coverage reports.
The status badge at the top of this page reports the workflow status for the
`main` branch.

## Limitations

- The scoring rules use only building age, previous claims, and security-system
  status. They do not incorporate external data or other property-specific
  factors.
- The weights and thresholds are illustrative and have not been actuarially
  validated. Results must not be used for real insurance, pricing, or
  underwriting decisions.
- Dependencies have version ranges but are not fully locked to exact versions.
- The application has not been deployed.
- This project demonstrates API and software engineering practices; it is not
  presented as a production-ready insurance system.
