# API Test Framework: Swagger Petstore

[![API tests](https://github.com/Gadzhi-Saidov/api-test-framework/actions/workflows/tests.yml/badge.svg)](https://github.com/Gadzhi-Saidov/api-test-framework/actions/workflows/tests.yml)
[![Swagger coverage](https://img.shields.io/endpoint?url=https://gadzhi-saidov.github.io/api-test-framework/coverage/petstore/badge.json)](https://gadzhi-saidov.github.io/api-test-framework/coverage/petstore/)
[![QA Board](https://img.shields.io/badge/QA-Board-3157d5)](https://gadzhi-saidov.github.io/api-test-framework/)
[![Allure report](https://img.shields.io/badge/Allure-report-orange)](https://gadzhi-saidov.github.io/api-test-framework/allure/)

Production-style API test framework for the public [Swagger Petstore v3](https://petstore3.swagger.io/) API.
It is built the way API testing is organised in real teams: a **reusable test library** (HTTP client, API clients,
contracts, checks, test data), **thin readable tests**, and **swagger coverage** that shows which endpoints and
status codes are tested at all.

**Reports:** [QA Board](https://gadzhi-saidov.github.io/api-test-framework/) ·
[Allure report](https://gadzhi-saidov.github.io/api-test-framework/allure/) ·
[Swagger coverage](https://gadzhi-saidov.github.io/api-test-framework/coverage/petstore/)

![QA Board](docs/qa-board.png)

## Stack

Python 3.12 · pytest · httpx · Pydantic v2 · Allure · Faker · pytest-xdist · GitHub Actions · Docker · Ruff

## Architecture

```
src/petstore_qa/              # the test library (installable package, like an internal qa-backend lib)
├── config.py                 # settings from env: PETSTORE_URL, API_TIMEOUT, ...
├── enums/                    # Endpoint (method + path template), PetStatus, OrderStatus
├── base/
│   └── api_client.py         # httpx client: Allure step per request, curl, request/response, log line,
│                             # and a coverage record (method, path template, status) for QA Board
├── api/                      # PetApi, StoreApi, UserApi + ApiManager (api.pet / api.store / api.user)
├── models/                   # Pydantic contracts, extra="forbid": a new/renamed field fails the test
├── assertions/               # check.status_code / check.model / check.fields ... each is an Allure step
└── fake/                     # Faker factories with unique ids (safe for parallel runs)
tests/                        # only test logic: pet/, store/, user/
qa-board.json                 # service catalog for QA Board (key, spec, coverage target)
```

A test reads like a test case:

```python
@allure.story("[GET] /pet/{petId}")
@allure.title("Base positive check: get pet by id")
def test_get_pet(api, created_pet):
    response = api.pet.get_pet(created_pet.id)

    check.status_code(response, 200)
    pet = check.model(response, Pet)
    check.equal(pet.id, created_pet.id, "id")
```

## Allure report

Grouped by **Epic → Feature → `[METHOD] /endpoint`**, every test has severity, tags and a description.
Inside a test: business step (`Get pet by id 42`) → HTTP step (`[GET] /pet/42`) with **curl**, request, response
and response body attached (secrets masked) → check steps → the HTTP log of the test.

![Allure report](docs/allure-report.png)

## Swagger coverage and QA Board

Coverage and the dashboard come from [**qa-board**](https://github.com/Gadzhi-Saidov/qa-board), my reusable
GitHub Action / GitLab CI template. This project is its reference integration:

- `BaseApiClient` records every call as `(service, method, path template, status)`; the qa-board pytest plugin
  saves the calls when the session ends;
- CI saves the OpenAPI spec of the stand and fails if fewer than **90 %** of operations are called;
- the `report` job runs `uses: Gadzhi-Saidov/qa-board@v1`: Allure report, coverage per status code
  (including codes the service returns but **the spec does not document**) and the
  [**QA Board**](https://gadzhi-saidov.github.io/api-test-framework/) with the trend across runs. No server, no manual steps:
  it is rebuilt after every push and daily on schedule.

## What is tested

| Area | Checks |
|---|---|
| Pet | create (each status, required fields only, malformed JSON), read, update (PUT and form), find by status / tags, image upload, delete, invalid / unknown ids |
| Store | inventory contract, place order (each status), get / delete order, unknown and invalid ids |
| User | create, create with list, get, update, delete, unknown user, login (session + rate-limit headers), logout |

Positive tests compare the response with the request field by field and validate the full contract;
negative tests cover 400 / 404 paths. Test data is created through the API in fixtures and cleaned up after.

## Bugs found

| # | Endpoint | Spec says | Service does | Test |
|---|---|---|---|---|
| 1 | `DELETE /user/{username}` (unknown user) | 404 User not found | 200, empty body | `test_delete_unknown_user` (strict xfail) |
| 2 | `POST /pet`, `POST /user` under parallel load (4 clients) | 200 | intermittent 500 "error processing your request" | found by running the suite with `pytest -n 4`; CI runs sequentially until it is fixed |

Known bugs are kept as **strict xfail** tests: the suite stays green, the bug is visible in the report,
and the test fails as soon as the bug is fixed, reminding to turn it into a regular check.

## Run locally

```bash
pip install -e ".[dev]"
# isolated local stand (the same one CI uses)
docker run -d -p 8080:8080 swaggerapi/petstore3:unstable
export PETSTORE_URL=http://localhost:8080/api/v3

pytest                                       # all tests
pytest -m smoke                              # critical path only
allure serve allure-results                  # Allure report

# QA Board locally -> qa-board-site/index.html
curl -s $PETSTORE_URL/openapi.json -o qa-board-results/openapi.json
qa-board run --config qa-board.json
```

Docker:

```bash
docker build -t petstore-tests . && docker run --rm petstore-tests
```

## CI

The service under test runs in CI as a Docker **service container** (`swaggerapi/petstore3`), so every run gets a
clean, isolated stand: no shared state with other users of the public demo and no flakiness from its outages.

`lint` (ruff) → `api-tests` (sequential because of bug #2, one rerun for network flakiness, swagger coverage gate)
→ `report` (`Gadzhi-Saidov/qa-board@v1`: QA Board, Allure with run history and coverage pages on GitHub Pages).
Also runs daily on a schedule.
