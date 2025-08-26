# QoS Predictor (ML + Rules)

[![license](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A compact, educational project that demonstrates how to:

- Synthetically generate realistic network-condition samples (latency, jitter, packet loss, bandwidth).
- Label examples with an explainable rule-of-thumb oracle for MQTT QoS (0, 1, 2).
- Train a lightweight classifier (Decision Tree) to predict the appropriate QoS level.
- Provide a small CLI to generate data, train models, evaluate performance, and recommend QoS for new inputs.

This repository is intended for teaching, experimentation, and as a minimal starting point for IoT QoS research or prototyping.

## TL;DR (quick run)

Create a virtual environment, install dependencies, generate data, train and request a recommendation:

```bash
# create and activate venv (macOS / zsh)
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

# generate a small dataset
python -m src.qos_predictor.main generate --n 200

# train a model
python -m src.qos_predictor.main train --max-depth 4

# ask the model for a QoS recommendation
python -m src.qos_predictor.main recommend --latency 100 --loss 5 --jitter 20 --bandwidth 500
```

## Why this project matters (educational notes)

- MQTT QoS levels: 0 = at most once (fast, no guarantees); 1 = at least once (retries, duplicates possible); 2 = exactly once (expensive, no duplicates).
- Network conditions influence the desired reliability: high loss or severe latency/jitter often justify higher QoS.
- Rule-based labeling provides an explainable ground truth to compare against ML generalization.

This project shows the full loop: simulate ➜ label (rules) ➜ train ➜ evaluate ➜ explain.

## Project layout

- `src/qos_predictor/`
  - `synth.py` — synthetic network generator and train/test CSV writer
  - `rules.py` — rule-of-thumb oracle (labels samples with QoS 0/1/2)
  - `features.py` — small feature-normalization helpers
  - `train.py` — trains a DecisionTree, writes `models/artifacts/qos_tree.joblib` and `models/reports/metrics.json`
  - `evaluate.py` — loads metrics (or computes accuracy from saved model) and returns a dict
  - `recommend.py` — CLI helper to predict + explain decisions for a single sample
  - `main.py` — small CLI orchestrator (subcommands: `generate`, `train`, `recommend`)
- `data/processed/` — train/test CSVs after generation
- `models/artifacts/` — serialized models
- `models/reports/` — saved metrics JSON and figures
- `tests/` — pytest unit tests demonstrating expected behaviors

## Data schema

Each sample is a row with these columns:

- `latency_ms` (float)
- `jitter_ms` (float)
- `loss_pct` (float)
- `bandwidth_kbps` (float)
- `label` (int) — target QoS (0, 1, or 2) produced by the rule oracle

## Model & training

- Model: sklearn DecisionTreeClassifier (small, interpretable)
- Features: numeric raw metrics (latency, jitter, loss, bandwidth)
- Metrics saved to `models/reports/metrics.json` include `accuracy`, `confusion_matrix`, and training params.

Design rationale: Decision trees are intentionally used for interpretability and to allow extraction of a human-readable decision path for recommendations.

## Evaluation

`evaluate.evaluate()` will try to load `models/reports/metrics.json` and return it. If that file is missing but the trained model exists, the function computes accuracy on `data/processed/test.csv` and returns at least `{"accuracy": <float>, "count": <N>}`.

Recommended metrics to track:

- Accuracy, per-class precision/recall/F1 (use sklearn metrics), confusion matrix, and prediction latency.

## Development & testing

1. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

2. Run tests:

```bash
source .venv/bin/activate
python -m pytest -q
```

3. Linting and formatting (recommended):

```bash
# Use black and ruff from your environment or configure your editor to use the .venv interpreter
black .
ruff check .
```

If `ruff` fails to install on your platform, install its supported version or use the `--break-system-packages` guidance from your pip/provider only if you understand the risks.

## Example notebook/analysis ideas (educational exercises)

- Compare rule vs. ML: measure cases where ML disagrees with the oracle and inspect decision paths.
- Try other classifiers (RandomForest, LogisticRegression) and observe tradeoffs in accuracy vs interpretability.
- Add feature transforms: log-bandwidth, interaction terms, or rolling-window statistics for streaming data.
- Perform hyperparameter tuning (grid search on `max_depth`, `min_samples_leaf`) and plot validation curves.

## CI / Reproducibility suggestions

- Add a GitHub Actions workflow that:
  - Sets up Python (matching `pyproject.toml` target), creates a venv, installs deps, runs `pytest` and `ruff`.
- Use `pre-commit` to run `black` and `ruff` on commits.
- Pin dependency versions in a lockfile for CI reproducibility (e.g., `pip-tools` or `poetry`).

## Contributing

Contributions are welcome. Suggested workflow:

1. Fork the repository.
2. Create a feature branch.
3. Add tests for new behavior.
4. Open a PR with a clear description and CI green.

## Troubleshooting

- If model training raises `SystemExit: No processed data`, run:

```bash
python -m src.qos_predictor.main generate --n 1000
```

- If linter complains about unresolved imports in your editor, ensure your editor uses the `.venv` interpreter.

## License

This project is MIT licensed — see `LICENSE`.

---

If you'd like, I can also:

- Add a `Makefile` with common targets (`venv`, `data`, `train`, `test`, `lint`).
- Add a GitHub Actions workflow and a `pre-commit` config.

Replace the badge links with your repository/CI endpoints to have live status badges.

## Files (detailed)

Top-level files

- `README.md` — this document; quickstart, usage, and project overview.
- `LICENSE` — MIT license for the project.
- `.gitignore` — files and folders excluded from Git (venv, caches, data, artifacts).
- `pyproject.toml` — basic tool config (black, ruff) and build-system table.
- `requirements.txt` — runtime and development/test dependencies used for local setup and CI.
- `Makefile` — convenience targets (you can populate it with `venv`, `data`, `train`, `test`).

Directories and important files

- `data/`

  - `raw/` — (optional) place for raw or sourced data. `.gitkeep` included to keep the directory in Git.
  - `interim/` — intermediate files during feature engineering.
  - `processed/` — resulting `train.csv` and `test.csv` used for training and evaluation.

- `models/`

  - `artifacts/` — serialized model(s). Current artifact: `qos_tree.joblib`.
  - `reports/` — training/evaluation outputs such as `metrics.json`, PNGs, or CSV reports.

- `src/qos_predictor/` (core code)

  - `__init__.py` — package marker and exports.
  - `config.py` — central paths, seeds, and threshold defaults; `ensure_dirs()` helper.
  - `schema.py` — Pydantic schemas (placeholders for typed data models if expanded).
  - `rules.py` — rule-of-thumb oracle: `best_qos()` returns a small `QosDecision` dataclass.
  - `synth.py` — `generate()` builds synthetic samples with realistic ranges and writes train/test CSVs.
  - `features.py` — `normalize()` helper for min-max scaling; add more transforms as needed.
  - `train.py` — `train_model()` reads processed CSVs, trains a DecisionTreeClassifier, writes model + metrics.
  - `evaluate.py` — `evaluate()` returns saved metrics or computes accuracy from a saved model as fallback.
  - `visualize.py` — (placeholder) plotting helpers for decision maps or metric charts.
  - `recommend.py` — `recommend()` returns a JSON with model prediction, confidence, rule baseline, and human-readable decision path.
  - `main.py` — CLI entrypoint with subcommands: `generate`, `train`, `recommend`.

- `tests/` — pytest tests

  - `conftest.py` — pytest fixtures used across tests.
  - `test_rules.py` — unit tests for the rule engine edge cases.
  - `test_synth.py` — tests that synthetic data generation writes CSVs.
  - `test_train_eval.py` — tests training and evaluation pipeline behavior.
  - `test_features.py` — tests feature normalization behavior.
  - `test_train_artifacts.py` — tests that training produces artifacts and metrics.
  - `test_recommend.py` — integration test that runs the CLI (`generate`, `train`, `recommend`) and asserts output JSON structure.

- `scripts/` — convenience shell scripts (thin wrappers) to run generate/train/eval from a POSIX shell.

- `ci/ruff.toml` — ruff configuration for linting (kept separate for CI consistency).

If you want, I can update or expand any of the above files with more documentation, inline examples, or move tests to use `tmp_path` for isolation.
