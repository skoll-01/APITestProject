from __future__ import annotations

import pytest

from petstore_tests.http import request_with_retry


@pytest.mark.smoke
def test_delete_pet_success(base_url, session, new_pet, pet_endpoints):
    create = request_with_retry(
        "POST",
        pet_endpoints["pet_url"](),
        session=session,
        json=new_pet.to_payload(),
    )
    assert create.status_code == 200

    delete = request_with_retry(
        "DELETE",
        pet_endpoints["pet_by_id_url"](new_pet.id),
        session=session,
    )
    assert delete.status_code in (200, 204), delete.text

    get = request_with_retry(
        "GET",
        pet_endpoints["pet_by_id_url"](new_pet.id),
        session=session,
    )
    assert get.status_code == 404


@pytest.mark.negative
def test_delete_pet_not_found_returns_404(base_url, session, pet_endpoints):
    resp = request_with_retry(
        "DELETE",
        pet_endpoints["pet_by_id_url"](9_999_999_998),
        session=session,
    )
    assert resp.status_code == 404


@pytest.mark.negative
def test_delete_pet_twice_second_is_404(base_url, session, new_pet, pet_endpoints):
    create = request_with_retry(
        "POST",
        pet_endpoints["pet_url"](),
        session=session,
        json=new_pet.to_payload(),
    )
    assert create.status_code == 200

    delete1 = request_with_retry(
        "DELETE",
        pet_endpoints["pet_by_id_url"](new_pet.id),
        session=session,
    )
    assert delete1.status_code in (200, 204)

    delete2 = request_with_retry(
        "DELETE",
        pet_endpoints["pet_by_id_url"](new_pet.id),
        session=session,
    )
    assert delete2.status_code == 404
