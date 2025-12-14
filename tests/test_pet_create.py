from __future__ import annotations

import json

import pytest

from petstore_tests.http import request_with_retry


@pytest.mark.smoke
def test_create_pet_success(base_url, session, new_pet, pet_endpoints):
    resp = request_with_retry(
        "POST",
        pet_endpoints["pet_url"](),
        session=session,
        json=new_pet.to_payload(),
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["id"] == new_pet.id
    assert body["name"] == new_pet.name

    request_with_retry(
        "DELETE",
        pet_endpoints["pet_by_id_url"](new_pet.id),
        session=session,
    )


@pytest.mark.negative
@pytest.mark.parametrize(
    "raw_body, content_type, expected_codes",
    [
        ("{not-json}", "application/json", (400, 405, 415, 500)),
        (json.dumps({"id": 1}), "text/plain", (200, 400, 415, 500)),
    ],
)
def test_create_pet_invalid_payload_variants(base_url, session, raw_body, content_type, expected_codes, pet_endpoints):
    resp = request_with_retry(
        "POST",
        pet_endpoints["pet_url"](),
        session=session,
        data=raw_body,
        headers={"Content-Type": content_type},
    )
    assert resp.status_code in expected_codes


@pytest.mark.negative
def test_create_pet_missing_photo_urls_is_rejected_or_corrupts(base_url, session, new_pet, pet_endpoints):
    payload = new_pet.to_payload()
    payload.pop("photoUrls", None)

    resp = request_with_retry(
        "POST",
        pet_endpoints["pet_url"](),
        session=session,
        json=payload,
    )

    assert resp.status_code in (200, 400, 405, 500)

    if resp.status_code == 200:
        request_with_retry(
            "DELETE",
            pet_endpoints["pet_by_id_url"](new_pet.id),
            session=session,
        )
