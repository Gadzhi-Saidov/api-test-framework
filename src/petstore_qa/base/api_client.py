"""Base HTTP client on httpx.

Each request is one Allure step "[METHOD] /path" with curl, request and response attached,
one line in the test log, and one record for the swagger coverage tracker.
"""

import json
import logging
import shlex
import time
from typing import Any

import allure
import httpx
from qa_board import tracker

from petstore_qa.config import settings
from petstore_qa.enums import Endpoint

log = logging.getLogger("api")

SECRET_HEADERS = {"authorization", "api_key", "cookie"}
SECRET_FIELDS = {"password"}


def _mask_headers(headers: httpx.Headers) -> dict[str, str]:
    return {k: ("***" if k.lower() in SECRET_HEADERS else v) for k, v in headers.items()}


def _mask_body(data: Any) -> Any:
    if isinstance(data, dict):
        return {k: ("***" if k in SECRET_FIELDS else _mask_body(v)) for k, v in data.items()}
    if isinstance(data, list):
        return [_mask_body(item) for item in data]
    return data


def _pretty(content: bytes) -> tuple[str, str]:
    """Body as (text, allure type): JSON is pretty-printed and masked, anything else stays as is."""
    if not content:
        return "", allure.attachment_type.TEXT
    try:
        data = json.loads(content)
    except ValueError:
        return content.decode(errors="replace"), allure.attachment_type.TEXT
    return json.dumps(_mask_body(data), indent=2, ensure_ascii=False), allure.attachment_type.JSON


def _curl(request: httpx.Request) -> str:
    parts = ["curl", "-X", request.method, shlex.quote(str(request.url))]
    for key, value in _mask_headers(request.headers).items():
        if key.lower() in {"host", "content-length", "accept-encoding", "connection", "user-agent"}:
            continue
        parts += ["-H", shlex.quote(f"{key}: {value}")]
    if request.content:
        body, _ = _pretty(request.content)
        parts += ["-d", shlex.quote(body)]
    return " ".join(parts)


class BaseApiClient:
    def __init__(self, http: httpx.Client) -> None:
        self.http = http

    def request(
        self,
        endpoint: Endpoint,
        *,
        path_params: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
        json_body: Any = None,
        content: bytes | None = None,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        path = endpoint.format(**(path_params or {}))
        with allure.step(f"[{endpoint.method}] {path}"):
            started = time.perf_counter()
            response = self.http.request(endpoint.method, path, params=params, json=json_body, content=content, headers=headers)
            elapsed_ms = (time.perf_counter() - started) * 1000
            log.info(
                'HTTP Request: %s %s "%s %s" (%.0f ms)',
                endpoint.method,
                response.request.url,
                response.status_code,
                response.reason_phrase,
                elapsed_ms,
            )
            tracker.track(endpoint.method, endpoint.path, response.status_code, service=settings.service_key)
            self._attach(response)
        return response

    @staticmethod
    def _attach(response: httpx.Response) -> None:
        request = response.request
        allure.attach(_curl(request), "curl", allure.attachment_type.TEXT)
        request_info = f"{request.method} {request.url}\n\n" + "\n".join(
            f"{k}: {v}" for k, v in _mask_headers(request.headers).items()
        )
        if request.content:
            request_info += "\n\n" + _pretty(request.content)[0]
        allure.attach(request_info, "request", allure.attachment_type.TEXT)
        response_info = f"{response.status_code} {response.reason_phrase}\n\n" + "\n".join(
            f"{k}: {v}" for k, v in response.headers.items()
        )
        allure.attach(response_info, "response", allure.attachment_type.TEXT)
        body, body_type = _pretty(response.content)
        if body:
            allure.attach(body, "response body", body_type)


def new_http_client() -> httpx.Client:
    return httpx.Client(
        base_url=settings.base_url,
        timeout=settings.timeout,
        headers={"Accept": "application/json"},
    )
