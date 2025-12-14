# Petstore API tests (pytest + requests)

CRUD API tests for the Swagger Petstore **pet** endpoints:
- Base: `https://petstore.swagger.io/v2`
- Endpoints used:
  - `POST /pet`
  - `GET /pet/{petId}`
  - `PUT /pet`
  - `DELETE /pet/{petId}`

These tests include **positive** CRUD coverage and a set of **negative** scenarios. Note: the public Petstore environment is not perfectly consistent, so a couple negative tests are written to be resilient across deployments.

## Project layout

- `tests/test_pet_*.py` – split tests by operation (create/read/update/delete/find)
- `tests/conftest.py` – base URL/session fixtures + test data
- `src/petstore_tests/http.py` – tiny request helper with retries for 5xx/429

## Local setup (any PC)

### Prerequisites

- Python 3.9+ (3.10+ recommended)
- Internet access to `petstore.swagger.io`

### Get the project

Put the project anywhere on your machine (example uses this repo path):

```zsh
cd /Users/yevhenii/Study/APITestProject
```

If you’re cloning from Git, it will look like:

```zsh
git clone <your-repo-url>
cd <repo-folder>
```

### Create a virtual environment

```zsh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

### Install dependencies

```zsh
pip install -r requirements.txt
```

## Run tests

```zsh
PYTHONPATH=src pytest
```

## Configuration

Override the base URL (optional):

```zsh
export PETSTORE_BASE_URL="https://petstore.swagger.io/v2"
```

## Useful options

Run only smoke tests:

```zsh
PYTHONPATH=src pytest -m smoke
```

Run only negative tests:

```zsh
PYTHONPATH=src pytest -m negative
```

## Notes / troubleshooting

- Because this is a shared public sandbox, you can occasionally see transient failures (5xx / rate limiting). The helper retries on `5xx` and `429` with a small backoff.
- If you’re behind a corporate proxy, configure it via standard `requests` env vars like `HTTPS_PROXY`.
