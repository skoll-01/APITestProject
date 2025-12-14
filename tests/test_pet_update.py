from __future__ import annotations

import pytest

from petstore_tests.http import request_with_retry


@pytest.mark.smoke
@pytest.mark.parametrize("new_status", ["available", "pending", "sold"])
def test_update_pet_via_put_success(base_url, session, created_pet, pet_endpoints, new_status):
    payload = created_pet.to_payload()
    payload["status"] = new_status
    payload["name"] = created_pet.name + f"-{new_status}"

    resp = request_with_retry(
        "PUT",
        pet_endpoints["pet_url"](),
        session=session,
        json=payload,
    )
    assert resp.status_code == 200, resp.text

    get_resp = request_with_retry(
        "GET",
        pet_endpoints["pet_by_id_url"](created_pet.id),
        session=session,
    )
    assert get_resp.status_code == 200
    body = get_resp.json()
    assert body.get("status") == new_status
    assert body.get("name") == payload["name"]


@pytest.mark.smoke
def test_update_pet_via_post_form(base_url, session, created_pet, pet_endpoints):
    new_name = created_pet.name + "-form"
    new_status = "pending"

    resp = request_with_retry(
        "POST",
        f"{base_url}/pet/{created_pet.id}",
        session=session,
        data={"name": new_name, "status": new_status},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )

    assert resp.status_code in (200, 405), resp.text

    if resp.status_code == 200:
        get_resp = request_with_retry(
            "GET",
            pet_endpoints["pet_by_id_url"](created_pet.id),
            session=session,
        )
        assert get_resp.status_code == 200
        body = get_resp.json()
        assert body.get("name") == new_name
        assert body.get("status") == new_status


@pytest.mark.negative
def test_update_pet_missing_required_fields_is_rejected_or_allows_invalid_update(base_url, session, created_pet, pet_endpoints):
    invalid_payload = {"id": created_pet.id}

    resp = request_with_retry(
        "PUT",
        pet_endpoints["pet_url"](),
        session=session,
        json=invalid_payload,
    )

    assert resp.status_code in (200, 400, 405, 500)

    if resp.status_code == 200:
        get_resp = request_with_retry(
            "GET",
            pet_endpoints["pet_by_id_url"](created_pet.id),
            session=session,
        )
        assert get_resp.status_code == 200
        fetched = get_resp.json()
        assert fetched.get("name") != created_pet.name or fetched.get("photoUrls") != ["https://example.com/pet.png"]
