# gcp-hello-world

## Overview

`gcp-hello-world` is a containerized Python web application built with **FastAPI** and **Gradio**, designed for deployment to Google Cloud Run. It serves both a JSON REST API and an interactive Gradio web UI from a single Uvicorn server.

The repository also retains the original `hello_world` Rich-based terminal demo under `src/hello_world/`.

## Requirements

- **Python 3.12+** (`requires-python = ">=3.12"`)
- **[uv](https://docs.astral.sh/uv/)** (recommended) or `pip`
- **Docker** (optional, for container builds)

## Getting Started

### Option 1: Using `uv` (Recommended)

Clone the repository and synchronize the virtual environment and dependencies:

```powershell
git clone <repository-url>
cd gcp-hello-world
uv sync
```

Start the local development server:

```powershell
uv run uvicorn gcp_hello_world.main:app --reload --port 8080
```

### Option 2: Using `pip`

Create and activate a virtual environment, then install the project in editable mode:

```powershell
git clone <repository-url>
cd gcp-hello-world
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

Start the local development server:

```powershell
uvicorn gcp_hello_world.main:app --reload --port 8080
```

## What Runs in Your Browser

Once Uvicorn starts (`Uvicorn running on http://127.0.0.1:8080`), open the following URLs in your browser:

| URL | What You'll See |
| :--- | :--- |
| `http://127.0.0.1:8080/` | **Gradio Web UI** — Interactive `"Cloud Run Gradio Test"` page with a **Name** input, **Generate Greeting** button, and **Server Response** output showing the greeting and UTC server time. |
| `http://127.0.0.1:8080/health` | **Status JSON** — Returns `{"status": "running", ...}` with paths to the API, docs, and UI. |
| `http://127.0.0.1:8080/api/greet?name=Developer` | **Greeting API** — Returns a JSON object with a greeting `message` and UTC `timestamp` (`name` defaults to `"World"` if omitted). |
| `http://127.0.0.1:8080/docs` | **Swagger UI** — Interactive FastAPI documentation for exploring and testing API endpoints. |

## Running the CLI Demo

To run the standalone Rich terminal demo in `src/hello_world/`:

```powershell
uv run python src/hello_world/main.py
```

## Development & Code Quality

This repository uses **Ruff** (linting and formatting), **pytest** (unit tests), and **pre-commit** (`.pre-commit-config.yaml`) to catch issues locally before they reach GitHub Actions CI.

### 1. Enable pre-commit hooks (one-time per clone)

For security, Git does not auto-enable hooks when you clone a repository. After running `uv sync`, run:

```powershell
uv run pre-commit install
```

This installs a local Git hook in `.git/hooks/pre-commit` that automatically runs `ruff check .`, `ruff format --check .`, and `pytest` before every `git commit`.

- **Run all hooks manually:** `uv run pre-commit run --all-files`
- **Bypass for a work-in-progress commit:** `git commit --no-verify -m "WIP: ..."` (or use **Commit (No Verify)** in VS Code's Source Control menu if `"git.allowNoVerifyCommit": true` is enabled in your VS Code User settings).

### 2. Running checks manually

```powershell
# Check lint rules and formatting without modifying files
uv run ruff check .
uv run ruff format --check .

# Auto-fix safe lint issues and format files
uv run ruff check --fix .
uv run ruff format .

# Run unit tests
uv run pytest
```

## Docker

Build and run the container locally (exposing port `8080`, matching Cloud Run's default `$PORT`). Target `linux/amd64` with `--provenance=false --sbom=false` so only a single-architecture image without extra attestation manifests is built and pushed to Artifact Registry:

```powershell
docker build --platform linux/amd64 --provenance=false --sbom=false -t gcp-hello-world .
docker run --rm -p 8080:8080 gcp-hello-world
```

Then open `http://127.0.0.1:8080/` (or any of the endpoints above) in your browser.

## CI/CD & Deployment

- **Pull requests to `main`:** `.github/workflows/ci.yml` runs `ruff check`, `ruff format --check`, and `pytest`.
- **Merges to `main`:** `.github/workflows/deploy.yml` builds the `linux/amd64` Docker image, pushes it to Artifact Registry, and deploys the new revision to Google Cloud Run, while `.github/workflows/release-drafter.yml` updates draft release notes.
- For full setup, daily workflow, and cost-protection steps, see [docs/project-setup-runbook.md](docs/project-setup-runbook.md).

## Project Structure

```text
gcp-hello-world/
|-- .github/
|   |-- workflows/
|   |   |-- ci.yml                  # PR lint, format, and pytest checks
|   |   |-- deploy.yml              # Build & deploy to Cloud Run on merge to main
|   |   `-- release-drafter.yml     # Draft release notes on merge to main
|   |-- pull_request_template.md
|   `-- release-drafter.yml
|-- .vscode/
|   `-- settings.json               # Workspace Ruff & Pylance settings
|-- docs/
|   `-- project-setup-runbook.md    # Setup, deployment, and cost-protection runbook
|-- src/
|   |-- gcp_hello_world/
|   |   |-- __init__.py
|   |   |-- logic.py                # Greeting generation logic
|   |   |-- main.py                 # FastAPI app + mounted Gradio UI
|   |   `-- ui.py                   # Gradio Blocks interface
|   `-- hello_world/
|       |-- __init__.py
|       `-- main.py                 # Standalone Rich CLI demo
|-- tests/
|   `-- test_logic.py               # Unit tests for greeting logic
|-- .dockerignore
|-- .env.example
|-- .gitignore
|-- .pre-commit-config.yaml
|-- .python-version
|-- AGENTS.md
|-- CLAUDE.md
|-- Dockerfile
|-- pyproject.toml
|-- uv.lock
`-- README.md
```
