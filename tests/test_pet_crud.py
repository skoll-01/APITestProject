"""Deprecated: tests were split into focused modules.

Keep this file as a lightweight end-to-end smoke that stitches CRUD together.
"""

from __future__ import annotations

import pytest

from petstore_tests.http import request_with_retry


@pytest.mark.smoke
def test_pet_crud_end_to_end_smoke(base_url, session, new_pet, pet_endpoints):
    create = request_with_retry(
        "POST",
        pet_endpoints["pet_url"](),
        session=session,
        json=new_pet.to_payload(),
    )
    assert create.status_code == 200

    get1 = request_with_retry(
        "GET",
        pet_endpoints["pet_by_id_url"](new_pet.id),
        session=session,
    )
    assert get1.status_code == 200

    payload = new_pet.to_payload()
    payload["status"] = "sold"
    payload["name"] = new_pet.name + "-updated"
    put = request_with_retry(
        "PUT",
        pet_endpoints["pet_url"](),
        session=session,
        json=payload,
    )
    assert put.status_code == 200

    delete = request_with_retry(
        "DELETE",
        pet_endpoints["pet_by_id_url"](new_pet.id),
        session=session,
    )
    assert delete.status_code in (200, 204)
