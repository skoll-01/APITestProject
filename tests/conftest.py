from __future__ import annotations

import os
import random
import time
from dataclasses import dataclass

import pytest
import requests


DEFAULT_BASE_URL = "https://petstore.swagger.io/v2"


@dataclass(frozen=True)
class Pet:
    id: int
    name: str
    status: str

    def to_payload(self) -> dict:
        return {
            "id": self.id,
            "category": {"id": 1, "name": "pytest"},
            "name": self.name,
            "photoUrls": ["https://example.com/pet.png"],
            "tags": [{"id": 1, "name": "api"}],
            "status": self.status,
        }


@pytest.fixture(scope="session")
def base_url() -> str:
    return os.getenv("PETSTORE_BASE_URL", DEFAULT_BASE_URL).rstrip("/")


@pytest.fixture()
def session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"Accept": "application/json"})
    return s


@pytest.fixture()
def new_pet() -> Pet:
    pet_id = int(time.time() * 1000) % 2_000_000_000 + random.randint(1, 1_000_000)
    return Pet(id=pet_id, name=f"pytest-pet-{pet_id}", status="available")


@pytest.fixture()
def pet_endpoints(base_url: str):
    def pet_url() -> str:
        return f"{base_url}/pet"

    def pet_by_id_url(pet_id: int) -> str:
        return f"{base_url}/pet/{pet_id}"

    def find_by_status_url(status: str) -> str:
        return f"{base_url}/pet/findByStatus?status={status}"

    return {
        "pet_url": pet_url,
        "pet_by_id_url": pet_by_id_url,
        "find_by_status_url": find_by_status_url,
    }


@pytest.fixture()
def created_pet(base_url: str, session: requests.Session, pet_endpoints, new_pet: Pet) -> Pet:
    """Creates a pet and deletes it after the test."""
    from petstore_tests.http import request_with_retry

    resp = request_with_retry(
        "POST",
        pet_endpoints["pet_url"](),
        session=session,
        json=new_pet.to_payload(),
    )
    assert resp.status_code == 200, resp.text

    yield new_pet

    request_with_retry(
        "DELETE",
        pet_endpoints["pet_by_id_url"](new_pet.id),
        session=session,
    )
