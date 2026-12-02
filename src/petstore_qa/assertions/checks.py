"""Reusable checks. Each one is an Allure step, so the report reads like a test case:
"Check status code is 200" -> "Check response matches Pet" -> "Check fields"."""

from typing import Any, TypeVar

import allure
import httpx
from pydantic import BaseModel, ValidationError

M = TypeVar("M", bound=BaseModel)


def status_code(response: httpx.Response, expected: int) -> None:
    with allure.step(f"Check status code is {expected}"):
        assert response.status_code == expected, (
            f"{response.request.method} {response.request.url}: expected {expected}, "
            f"got {response.status_code}. Body: {response.text[:500]}"
        )


def model(response: httpx.Response, model_cls: type[M]) -> M:
    """Validate the body against a Pydantic contract and return the parsed object."""
    with allure.step(f"Check response matches {model_cls.__name__}"):
        try:
            return model_cls.model_validate(response.json())
        except ValidationError as exc:
            raise AssertionError(f"Response does not match {model_cls.__name__}:\n{exc}") from None


def model_list(response: httpx.Response, model_cls: type[M]) -> list[M]:
    with allure.step(f"Check response is a list of {model_cls.__name__}"):
        body = response.json()
        assert isinstance(body, list), f"expected a JSON array, got {type(body).__name__}"
        try:
            return [model_cls.model_validate(item) for item in body]
        except ValidationError as exc:
            raise AssertionError(f"Item does not match {model_cls.__name__}:\n{exc}") from None


def fields(actual: BaseModel, expected: BaseModel, *, exclude: set[str] | None = None) -> None:
    """Compare two models field by field; the report shows every mismatch at once."""
    with allure.step("Check fields match the request"):
        got = actual.model_dump(exclude=exclude, exclude_none=True)
        want = expected.model_dump(exclude=exclude, exclude_none=True)
        diff = {k: (got.get(k), v) for k, v in want.items() if got.get(k) != v}
        assert not diff, "field mismatch (actual, expected): " + repr(diff)


def equal(actual: Any, expected: Any, what: str) -> None:
    with allure.step(f"Check {what} = {expected}"):
        assert actual == expected, f"{what}: expected {expected!r}, got {actual!r}"


def response_time(response: httpx.Response, max_ms: int) -> None:
    elapsed = response.elapsed.total_seconds() * 1000
    with allure.step(f"Check response time < {max_ms} ms"):
        assert elapsed < max_ms, f"response took {elapsed:.0f} ms"
