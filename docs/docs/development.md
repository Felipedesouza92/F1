# Development & Quality Guide

Instructions for running, testing, formatting, and contributing to the F1 Dashboard project.

---

## 🛠️ Environment Setup

1. **Python Version**: Python `>=3.12,<4.0` (managed via pyenv).
2. **Dependency Management**: Poetry.

```bash
# Install dependencies
poetry install --with docs
```

---

## 🏃 Running the Dashboard

```bash
poetry run streamlit run src/f1/dashboard/app.py
```
Open your browser at `http://localhost:8501`.

---

## 🧪 Testing and Quality Tasks (`taskipy`)

The project uses `taskipy` shortcuts:

| Command | Action |
|---|---|
| `poetry run task test` | Runs unit tests with coverage (`pytest tests/unit/`) requiring ≥ 50%. |
| `poetry run task lint` | Runs Ruff linter and format check. |
| `poetry run task format` | Formats code and fixes safe lint issues with Ruff. |
| `poetry run task docs` | Builds MkDocs documentation with `--strict`. |
| `poetry run task docs-serve` | Serves interactive documentation on `http://localhost:8000`. |

---

## 🔒 Pre-commit & Security

```bash
poetry run pre-commit install
poetry run pre-commit run --all-files
```
The repository enforces clean linting, code formatting, and secret leak prevention (`detect-secrets`).
