from __future__ import annotations

import time
from typing import Any, Callable

import requests


def request_with_retry(
    method: str,
    url: str,
    *,
    session: requests.Session | None = None,
    retries: int = 3,
    retry_delay_s: float = 0.25,
    retry_on: Callable[[requests.Response], bool] | None = None,
    **kwargs: Any,
) -> requests.Response:
    """Send an HTTP request with small retries for flaky public environments.

    Retries by default on 5xx and 429.
    """

    s = session or requests.Session()

    def default_retry_on(resp: requests.Response) -> bool:
        return resp.status_code >= 500 or resp.status_code == 429

    predicate = retry_on or default_retry_on

    last_resp: requests.Response | None = None
    for attempt in range(retries + 1):
        resp = s.request(method, url, timeout=10, **kwargs)
        last_resp = resp

        if attempt >= retries or not predicate(resp):
            return resp

        time.sleep(retry_delay_s * (attempt + 1))

    return last_resp  # type: ignore[return-value]
