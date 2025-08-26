# CI / CD Guidance

This document describes a recommended Continuous Integration (CI) setup for the QoS Predictor project and a sample GitHub Actions workflow to run tests, linters, and optionally build artifacts.

Why CI

- Ensure tests pass on every PR and push.
- Run lint/format checks to keep code quality consistent.
- Optionally build and archive model artifacts and reports for reproducibility.

Goals for CI

- Run tests (pytest) on supported Python versions.
- Run static checks (`ruff`, `black`, `mypy`) where appropriate.
- Cache dependencies for speed.
- Upload model/report artifacts when requested (optional: on `main` branch or tags).

Example: GitHub Actions workflow

Save as `.github/workflows/ci.yml` (adapt to your repo):

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: [3.11, 3.12]
    steps:
      - uses: actions/checkout@v4

      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: ${{ matrix.python-version }}

      - name: Cache pip
        uses: actions/cache@v4
        with:
          path: ~/.cache/pip
          key: ${{ runner.os }}-pip-${{ matrix.python-version }}-${{ hashFiles('**/requirements.txt') }}
          restore-keys: |
            ${{ runner.os }}-pip-${{ matrix.python-version }}-

      - name: Create venv and install
        run: |
          python -m venv .venv
          source .venv/bin/activate
          python -m pip install --upgrade pip
          python -m pip install -r requirements.txt

      - name: Run linters
        run: |
          source .venv/bin/activate
          # run black in check-mode
          black --check . || true
          # run ruff (adjust version constraints in requirements)
          ruff check . || true

      - name: Run tests
        run: |
          source .venv/bin/activate
          python -m pytest -q

      - name: Upload test reports (optional)
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: pytest-report-${{ matrix.python-version }}
          path: tests

  release-model:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main' && github.event_name == 'push'
    steps:
      - uses: actions/checkout@v4
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: 3.11
      - name: Install deps
        run: |
          python -m venv .venv
          source .venv/bin/activate
          python -m pip install --upgrade pip
          python -m pip install -r requirements.txt
      - name: Generate data & train
        run: |
          source .venv/bin/activate
          python -m src.qos_predictor.main generate --n 1000
          python -m src.qos_predictor.main train --max-depth 6
      - name: Upload model artifact
        uses: actions/upload-artifact@v4
        with:
          name: qos-model
          path: models/artifacts/qos_tree.joblib
```

Recommendations and notes

- Limit the matrix to Python versions you support (see `pyproject.toml` target versions).
- Install only what's needed for CI: if `ruff` doesn't install due to Python constraints, run it via a separate action or use `pipx`/container image.
- Use `actions/cache` to speed up pip installs.
- For deterministic builds, produce a `requirements.lock` or use `pip-tools`/`poetry`.
- For model artifacts consider storing them in an artifact store (GitHub Releases, S3) instead of the repo.

Secrets and security

- Do not store secrets in the repository. Use GitHub Secrets for post-processing steps that require credentials (S3 upload, model registries).

Rollout and branches

- Run full train+release only on `main` or when a tag is pushed.
- Keep quick checks (lint + tests) for PRs to keep feedback fast.
