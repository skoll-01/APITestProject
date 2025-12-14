from __future__ import annotations

import pytest

from petstore_tests.http import request_with_retry


@pytest.mark.smoke
def test_get_pet_by_id_success(base_url, session, created_pet, pet_endpoints):
    resp = request_with_retry(
        "GET",
        pet_endpoints["pet_by_id_url"](created_pet.id),
        session=session,
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["id"] == created_pet.id


@pytest.mark.negative
@pytest.mark.parametrize("pet_id", [2_147_483_600, 2_000_000_001, 1_999_999_999])
def test_get_missing_pet_candidates_eventually_404(base_url, session, pet_id, pet_endpoints):
    resp = request_with_retry(
        "GET",
        pet_endpoints["pet_by_id_url"](pet_id),
        session=session,
    )
    assert resp.status_code in (200, 404)


@pytest.mark.negative
def test_get_missing_pet_must_have_at_least_one_404(base_url, session, pet_endpoints):
    candidate_ids = [2_147_483_600, 2_000_000_001, 1_999_999_999]
    statuses = []
    for pid in candidate_ids:
        resp = request_with_retry(
            "GET",
            pet_endpoints["pet_by_id_url"](pid),
            session=session,
        )
        statuses.append(resp.status_code)
        if resp.status_code == 404:
            break

    assert 404 in statuses, f"Expected at least one 404 among {candidate_ids}, got {statuses}"


@pytest.mark.negative
@pytest.mark.parametrize("pet_id", ["not-an-int", "1.5", "-1"])  # type: ignore[list-item]
def test_get_pet_with_non_integer_id_returns_400_or_404(base_url, session, pet_id, pet_endpoints):
    resp = request_with_retry(
        "GET",
        f"{base_url}/pet/{pet_id}",
        session=session,
    )
    assert resp.status_code in (400, 404)
