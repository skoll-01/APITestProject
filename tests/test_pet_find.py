from __future__ import annotations

import pytest

from petstore_tests.http import request_with_retry


@pytest.mark.smoke
@pytest.mark.parametrize("status", ["available", "pending", "sold"])
def test_find_by_status_returns_list(base_url, session, status, pet_endpoints):
    resp = request_with_retry(
        "GET",
        pet_endpoints["find_by_status_url"](status),
        session=session,
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert isinstance(body, list)


@pytest.mark.negative
@pytest.mark.parametrize("status", ["", "nope", "AVAILABLE"])
def test_find_by_status_invalid_value_returns_error_or_empty(base_url, session, status, pet_endpoints):
    resp = request_with_retry(
        "GET",
        pet_endpoints["find_by_status_url"](status),
        session=session,
    )
    assert resp.status_code in (200, 400)
    if resp.status_code == 200:
        assert isinstance(resp.json(), list)
