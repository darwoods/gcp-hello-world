# Master Python Project Runbook (Windows + uv + VS Code + GitHub)

This runbook is a preflight checklist and step-by-step guide for Python projects. It covers first-time machine setup, new projects, existing projects, daily work, Docker, and releases.

---

## Workflow Overview

Use this flow diagram to find your current stage and jump to the matching section.

```mermaid
flowchart TD
    Start(["Start"]) --> Q1{"New Windows machine\nor first VS Code setup?"}
    Q1 -- "Yes" --> P0["Phase 0: Machine & VS Code Setup"]
    Q1 -- "No" --> P0B["Phase 0.5: VS Code Startup Preflight"]
    P0 --> P0B

    P0B --> Q2{"New project or\nexisting project?"}
    Q2 -- "New project" --> P1A["Phase 1A: Initialize New Project"]
    Q2 -- "Existing project" --> P1B["Phase 1B: Existing Project Preflight"]

    P1A --> Q3{"Package fails on\ncurrent Python version?"}
    Q3 -- "Yes" --> P1C["Phase 1C: Pin Compatible Python Version"]
    Q3 -- "No" --> Q4{"GitHub repo\nconfigured?"}
    P1C --> Q4
    P1B --> Q4

    Q4 -- "No" --> P2["Phase 2: Create & Protect GitHub Repo"]
    Q4 -- "Yes" --> P3["Phase 3: Daily Branch, Hook & PR Cycle"]
    P2 --> P3

    P3 --> Q5{"CI test-and-lint\npasses?"}
    Q5 -- "No" --> P3Fix["Fix locally, commit, and push to PR"]
    P3Fix --> Q5
    Q5 -- "Yes" --> P3Merge["Merge PR to main & sync locally"]

    P3Merge --> Q6{"Ready for Docker\nor a release?"}
    Q6 -- "Yes" --> P4["Phase 4: Docker & Publish Release"]
    Q6 -- "No" --> P3
```

---

## Phase 0: Machine & VS Code Setup

Run these steps once on a new Windows computer. Skip to [Phase 0.5](#phase-05-vs-code-startup-preflight) if your machine is already configured.

### 0.1 Handle Windows Smart App Control
Windows Smart App Control can block unsigned executables, such as Python binaries downloaded by `uv`, with the message *"Part of this app has been blocked"*.
1. Open **Windows Security → App & browser control → Smart App Control settings**.
2. Turn Smart App Control **Off** if it blocks `uv` Python binaries.

### 0.2 Install `uv`
1. Download and run the official Windows standalone installer from the [Astral `uv` installation page](https://docs.astral.sh/uv/getting-started/installation/#standalone-installer).
   - The installer places `uv.exe` in `%USERPROFILE%\.local\bin` and adds that folder to your Windows User `PATH` automatically.
2. Open (or restart) VS Code so the updated `PATH` loads.
   - *Optional:* If a PowerShell window was already open before the install, run this command to update that session only:
```powershell
# Add the uv binary folder to the current PowerShell session PATH
$env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
```
3. Verify the installation in the VS Code terminal:
```powershell
# Confirm uv is available on PATH
uv --version
```

### 0.3 Configure Global Git Settings
Run these commands once in the **VS Code terminal** (they apply globally to all repositories on your computer):
```powershell
# Remove stale remote-tracking branches automatically on every git fetch or pull
git config --global fetch.prune true

# Create a 'git cleanup' alias that deletes local branches already merged into main
git config --global alias.cleanup '!git fetch -p && git branch --merged main | grep -v "^\*\|main" | xargs -r git branch -d'
```

### 0.4 Install Required VS Code Extensions
Install these extensions in VS Code:
- **Python** (`ms-python.python`) — Python language support and environment detection.
- **Pylance** (`ms-python.vscode-pylance`) — IntelliSense and static type checking.
- **Ruff** (`charliermarsh.ruff`) — Real-time lint warnings, formatting, and import sorting.
- **Antigravity** — Gemini AI assistant in the VS Code sidebar.
- **GitHub Pull Requests** (`GitHub.vscode-pull-request-github`) — *(Optional)* Manage PRs in VS Code.

### 0.5 Configure Personal VS Code User Settings
VS Code uses two settings levels:
- **Project settings** (`.vscode/settings.json` in the repo): Shared rules that all developers on the project must follow (such as Ruff and Pylance rules).
- **Personal user settings** (global on your PC): Personal workflow options that affect only you.

Set `git.allowNoVerifyCommit` to on/true in your **personal user settings** so you can bypass pre-commit hooks for work-in-progress commits without changing the project for other developers:
1. Press `Ctrl+Shift+P` in VS Code.
2. Run **Preferences: Open User Settings (JSON)**.
3. Using the search bar, look for the `git.allowNoVerifyCommit` option
4. Check the box for this option to det it to true/on

### 0.6 Trust Your Parent `repos` Folder (One-Time)
1. Open `C:\Users\<your-username>\repos` in VS Code once.
2. When VS Code opens in **Restricted Mode**, select **Trust** for the parent `repos` folder.
   - VS Code remembers this choice permanently, so all current and future project subfolders inside `repos` are trusted automatically.

---

## Phase 0.5: VS Code Startup Preflight

Run this quick checklist every time you start VS Code:
1. **Open your project folder** inside `C:\Users\<your-username>\repos`.
2. **Check the Antigravity sidebar and Gemini credits:**
   - Open the **Antigravity** sidebar and confirm you are signed in.
   - Click the model selector in the sidebar to choose your Gemini model.
   - Click **View Usage** in the model menu (or open **Antigravity Settings → View Usage**) to check your 5-hour and weekly Gemini credit limits.

---

## Phase 1A: Initialize New Project

Follow this section for a brand-new project. For an existing project, go to [Phase 1B](#phase-1b-existing-project-preflight).

### 1A.1 Create the Project with `uv`
Choose `--package` (recommended for apps, libraries, tests, and Docker) or `--no-package` (single-script experiments):
```powershell
# Create the project folder and move into it
mkdir my-project ; cd my-project

# Initialize an installable src/my_project/ package layout with pyproject.toml and .venv support
uv init --package
# or simply 'uv init', as --package is implied
```
> **How `uv init` and `uv add` fit together:** `uv init` creates your project skeleton (`pyproject.toml`, `.python-version`, `.gitignore`, and `.git/`). `uv add` creates your isolated `.venv` if it does not exist yet, installs the requested packages into `.venv`, records them in `pyproject.toml`, and locks exact versions in `uv.lock`. Think of `pyproject.toml` as your shopping list, `.venv` as your isolated pantry, and `uv.lock` as the receipt.

### 1A.2 Add Development Tools (`ruff`, `pytest`, `pre-commit`)
```powershell
# Install Ruff, pytest, and pre-commit into the dev dependency group and update uv.lock
uv add --dev ruff pytest pre-commit
```
> **Why `--dev`?** `--dev` puts `ruff`, `pytest`, and `pre-commit` under `[dependency-groups] dev` in `pyproject.toml`. Local environments and CI install them, while production Docker builds (`uv sync --frozen --no-dev`) exclude them to keep the runtime image small.
>
> **Why install both the VS Code Ruff extension and the `uv` Ruff package?** The VS Code extension formats and highlights issues while you edit. The `uv` package pins the exact Ruff version in `uv.lock` so local hooks and GitHub Actions CI run identical rules.

If a package fails to install because your pinned Python version is too new, go to [Phase 1C](#phase-1c-pin-compatible-python-version).

### 1A.3 Create Project VS Code Settings (`.vscode/settings.json`)
Create `.vscode/settings.json` in the project root and commit it to Git:
```json
{
  "editor.rulers": [80, 100],
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.formatOnSave": true,
    "editor.codeActionsOnSave": {
      "source.fixAll.ruff": "explicit",
      "source.organizeImports.ruff": "explicit"
    }
  },
  "python.analysis.typeCheckingMode": "standard"
}
```
> **What each setting does:**
> - `"editor.rulers": [80, 100]` — Shows vertical guides at 80 characters (PEP 8 docstring width) and 100 characters (maximum line length).
> - `"editor.defaultFormatter": "charliermarsh.ruff"` — Sets Ruff as the formatter for Python files.
> - `"editor.formatOnSave": true` — Formats the active Python file automatically when you save it.
> - `"source.fixAll.ruff": "explicit"` — Applies safe Ruff lint fixes automatically when you save a file.
> - `"source.organizeImports.ruff": "explicit"` — Sorts and groups Python imports automatically when you save a file.
> - `"python.analysis.typeCheckingMode": "standard"` — Enables Pylance static type checks without the extra noise of `strict` mode.
>
> **Important:** Do **not** set `"python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python"`. On Windows, `uv` creates `.venv\Scripts\python.exe`, not `.venv/bin/python`. Leave `python.defaultInterpreterPath` unset so VS Code detects `.venv` automatically on any operating system.

### 1A.4 Set Up the Package Layout (`src/my_project/`)
1. Keep `src/my_project/__init__.py` minimal and free of startup side effects:
```python
"""My Project package."""
```
> **Why include a one-line docstring?** It gives Pylance a description to show on hover, satisfies docstring linters, and signals that the file is intentionally minimal rather than empty by mistake.

2. Add `python-json-logger` and create `src/my_project/logging_config.py` for console-only structured JSON logging:
```powershell
# Install python-json-logger as a runtime dependency
uv add python-json-logger
```
```python
import logging
import os

from pythonjsonlogger.json import JsonFormatter


def setup_logging() -> None:
    """Configure root logging to emit structured JSON to the console."""
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()

    # Format logs as single-line JSON with 'severity' for Google Cloud Logging
    formatter = JsonFormatter(
        "%(asctime)s %(levelname)s %(name)s %(message)s",
        rename_fields={"levelname": "severity"},
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # force=True ensures existing handlers (such as Uvicorn) use this JSON handler
    logging.basicConfig(
        level=getattr(logging, log_level, logging.INFO),
        handlers=[console_handler],
        force=True,
    )
```
> **Why console-only JSON?** In Docker and Cloud Run, container disks are ephemeral and `stdout`/`stderr` are captured automatically into **Cloud Logging**. Single-line JSON with `"severity"` lets Cloud Logging filter by log level and group multi-line tracebacks into one entry.
>
> **Larger multi-service systems:** For large microservice architectures that need automatic per-request context binding (`request_id`, `user_id`), consider `structlog` instead.

3. Create `src/my_project/main.py` as your entry point (and use `logging.getLogger(__name__)` inside modules):
```python
import logging

from my_project.logging_config import setup_logging


def add(a: int, b: int) -> int:
    return a + b


def main() -> None:
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.info("Application started.")


if __name__ == "__main__":
    main()
```

4. Add the script entry point and Ruff rules to `pyproject.toml`:
```toml
# Expose 'my-project' as a CLI command via uv run
[project.scripts]
my-project = "my_project.main:main"

# Set maximum line length for Ruff formatting and linting
[tool.ruff]
line-length = 100

# Enable pycodestyle (E), Pyflakes (F), isort (I), pyupgrade (UP), and bugbear (B)
[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B"]
```

### 1A.5 Create a Starter Test (`tests/test_main.py`)
CI runs `pytest`, and `pytest` fails with exit code 5 if zero tests exist. Always include at least one test. Do not put `__init__.py` inside `tests/`.
```powershell
# Create the tests directory
New-Item -ItemType Directory -Force -Path tests
```
Create `tests/test_main.py`:
```python
from my_project.main import add


def test_add() -> None:
    assert add(2, 3) == 5
    assert add(-1, 1) == 0
```

### 1A.6 Create `.env.example` and Update `.gitignore`
Create `.env.example` (no `.txt` extension) as a safe template:
```env
# Example environment variables (copy this file to .env and fill in real values)
LOG_LEVEL=INFO
API_KEY=your_api_key_here
```
Copy `.env.example` to `.env` for local runs (`Copy-Item .env.example .env`) and run with `uv run --env-file .env my-project`. Append these lines to `.gitignore`:
```gitignore
# Local secrets
.env

# Local runtime logs
logs/
*.log
```

### 1A.7 Configure `pre-commit` (`.pre-commit-config.yaml`)
Create `.pre-commit-config.yaml` in the project root:
```yaml
repos:
  - repo: local
    hooks:
      # Check lint rules without modifying files
      - id: ruff-check
        name: ruff check
        entry: uv run ruff check .
        language: system
        types: [python]
        pass_filenames: false

      # Check formatting without modifying files
      - id: ruff-format
        name: ruff format --check
        entry: uv run ruff format --check .
        language: system
        types: [python]
        pass_filenames: false

      # Run unit tests in the pinned uv environment
      - id: pytest
        name: pytest
        entry: uv run pytest
        language: system
        types: [python]
        pass_filenames: false
```
Install the hook into `.git\hooks\pre-commit`:
```powershell
# Activate the pre-commit hook for this local clone (Git never auto-enables hooks on clone)
uv run pre-commit install
```

### 1A.8 Create `.github/` Workflows and Templates
```powershell
# Create the GitHub workflows directory
New-Item -ItemType Directory -Force -Path .github/workflows
```

1. **`.github/workflows/ci.yml`** (runs read-only checks on every Pull Request to `main`):
```yaml
name: CI

on:
  pull_request:
    branches:
      - main

jobs:
  test-and-lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v5
      - name: Install dependencies
        # Install exact locked versions from uv.lock and fail if lockfile is out of date
        run: uv sync --frozen
      - name: Lint and check formatting
        # Read-only gatekeeper: fail the PR if any lint or formatting error exists
        run: uv run ruff check . && uv run ruff format --check .
      - name: Run tests
        # Read-only gatekeeper: fail the PR if any test fails or zero tests exist
        run: uv run pytest
```

2. **`.github/release-drafter.yml`** (groups merged PRs and computes `MAJOR.MINOR.PATCH`):
```yaml
name-template: 'v$RESOLVED_VERSION'
tag-template: 'v$RESOLVED_VERSION'

categories:
  - title: '💥 Breaking Changes'
    labels:
      - 'breaking'
  - title: '🚀 Features'
    labels:
      - 'feature'
      - 'enhancement'
  - title: '🐛 Bug Fixes'
    labels:
      - 'fix'
      - 'bug'
  - title: '🧰 Maintenance'
    labels:
      - 'chore'
      - 'dependencies'
      - 'docs'

change-template: '- $TITLE (#$NUMBER)'

version-resolver:
  major:
    labels:
      - 'breaking'
  minor:
    labels:
      - 'feature'
      - 'enhancement'
  patch:
    labels:
      - 'fix'
      - 'bug'
      - 'chore'
      - 'dependencies'
      - 'docs'
  default: patch

template: |
  ## Changes

  $CHANGES
```

3. **`.github/workflows/release-drafter.yml`** (updates the Draft Release when a PR merges to `main`):
```yaml
name: Release Drafter

on:
  push:
    branches:
      - main

permissions:
  contents: write
  pull-requests: read

jobs:
  update_release_draft:
    runs-on: ubuntu-latest
    steps:
      - uses: release-drafter/release-drafter@v6
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

4. **`.github/pull_request_template.md`** (decision log and label reminder for every PR):
```markdown
## What Changed
<!-- Briefly summarize the code changes in 1-2 sentences. -->


## Why / Decision Log
<!-- Record the reasoning behind this change:
     - What problem were you solving?
     - What alternatives did you consider and reject?
     - Are there any trade-offs or caveats to remember later? -->


## Type of Change (Remember to add the matching GitHub label!)
- [ ] 💥 `breaking` — Incompatible API or behavior change (bumps MAJOR)
- [ ] 🚀 `feature` / `enhancement` — New backward-compatible feature (bumps MINOR)
- [ ] 🐛 `fix` / `bug` — Bug fix (bumps PATCH)
- [ ] 🧰 `chore` / `docs` / `dependencies` — Maintenance or docs (bumps PATCH)
```

### 1A.9 Verify Locally and Make Your Initial Commit
```powershell
# Run lint, formatting check, and unit tests before committing
uv run ruff check . ; uv run ruff format --check . ; uv run pytest

# Stage all files and create the initial commit on main
git add . ; git commit -m "Initial project setup with uv, CI, pre-commit, and GitHub templates"
```
Next, continue to [Phase 2](#phase-2-create--protect-github-repo).

---

## Phase 1B: Existing Project Preflight

Run these checks when you clone or return to an existing project before starting new work:

1. **Sync `main`, environment, and local hooks:**
```powershell
# Switch to main and download the latest commits
git switch main ; git pull

# Create or update .venv from uv.lock
uv sync

# Install the pre-commit hook for this clone (safe to re-run)
uv run pre-commit install
```
2. **Check `.vscode/settings.json`:** Confirm it does not hardcode `.venv/bin/python`. Remove `python.defaultInterpreterPath` if present, then run **Developer: Reload Window** (`Ctrl+Shift+P`) in VS Code.
3. **Preview and clean up any legacy lint or formatting issues** (recommended in a dedicated PR before enabling required CI checks):
```powershell
# Preview lint and formatting changes without editing files
uv run ruff check --diff . ; uv run ruff format --check --diff .

# Apply safe lint fixes and format all files
uv run ruff check --fix . ; uv run ruff format .

# Verify all checks and tests pass
uv run ruff check . ; uv run ruff format --check . ; uv run pytest
```
Next, verify GitHub settings in [Phase 2](#phase-2-create--protect-github-repo), or start coding in [Phase 3](#phase-3-daily-branch-hook--pr-cycle).

---

## Phase 1C: Pin Compatible Python Version

Use this edge-case procedure when `uv add <package>` fails because a library does not support the project's current Python version (for example, Python 3.15):
1. Open `pyproject.toml` and set `requires-python` to a supported range:
```toml
# Allow Python 3.12 and newer compatible versions
requires-python = ">=3.12"
```
2. Pin the target Python version and re-run `uv add`:
```powershell
# Pin the project Python version in .python-version (example: 3.12)
uv python pin 3.12

# Re-run the failed package installation
uv add <package-name>
```

---

## Phase 2: Create & Protect GitHub Repo

1. **Create a new Public repository on GitHub** (leave README, `.gitignore`, and license unchecked).
2. **Push `main` to GitHub:**
```powershell
# Connect the local repository to GitHub
git remote add origin https://github.com/<your-username>/my-project.git

# Ensure the default branch is named main
git branch -M main

# Push main and set upstream tracking
git push -u origin main
```
3. **Configure GitHub Repository Settings:**
   - **General → Pull Requests:** Check **Automatically delete head branches**.
   - **Issues → Labels:** Keep `enhancement`, `bug`, `dependencies`; rename `documentation` to `docs`; create `breaking` (red) and `chore` (gray).
   - **Rules → Rulesets → New branch ruleset:** Target **Default branch (`main`)**, set **Enforcement status** to **Active**, and enable:
     - **Restrict deletions**
     - **Require a pull request before merging** *(keep Required approvals = `0`)*
     - **Block force pushes**
     - **Require status checks to pass before merging** → add **`test-and-lint`**
       - *Note:* GitHub only auto-suggests checks that ran within the last 7 days. If `test-and-lint` does not appear in the dropdown, type `test-and-lint` manually and add it.
       - *Note:* Leave **Require branches to be up to date before merging** and **Do not require status checks on creation** unchecked for solo workflows.

---

## Phase 3: Daily Branch, Hook & PR Cycle

*From this point on, `main` is protected. All changes happen on feature or fix branches.*

### How Quality Checks Work Together (Automatic, Hook, Manual, and CI)
| Stage | Tool | Mode | What It Catches |
| :--- | :--- | :--- | :--- |
| **On file save** | VS Code + Ruff extension | **Automatic** | Formats the open Python file and sorts imports immediately. |
| **On `git commit`** | `pre-commit` (`.pre-commit-config.yaml`) | **Automatic** *(bypassable)* | Runs `ruff check .`, `ruff format --check .`, and `pytest` across all files (including `.md` code blocks and unfixable lint errors) in milliseconds. |
| **Manual check** | PowerShell + `uv` | **Manual** | Preview changes (`--diff`), apply safe fixes (`--fix`), or run `uv run pre-commit run --all-files`. |
| **On PR to `main`** | GitHub Actions (`ci.yml`) | **Automatic** *(required gate)* | Runs `uv sync --frozen`, `ruff check .`, `ruff format --check .`, and `pytest` on a clean Linux runner. Blocks merge if red. |
| **On merge to `main`** | GitHub Actions (`release-drafter.yml`) | **Automatic** | Updates the Draft Release notes and next version tag on GitHub. |

### 3.1 Create a Branch and Add Dependencies
```powershell
# Create and switch to a new branch from main
git checkout -b feat/your-feature

# Add a runtime dependency (updates pyproject.toml and uv.lock)
uv add <package-name>
```
If you need to remove a dependency later:
```powershell
# Remove a runtime dependency and update uv.lock
uv remove <package-name>
```

### 3.2 Write Code and Commit (Normal vs. Work-in-Progress)
- **Normal commit:** Stage your changes and commit (via VS Code Source Control or terminal). The `pre-commit` hook runs automatically. If it fails, run `uv run ruff check --fix . ; uv run ruff format .`, fix any remaining errors or failing tests, re-stage, and commit again.
- **Work-in-progress (WIP) commit on a broken branch:**
  - **Terminal:**
```powershell
# Bypass local pre-commit hooks for a temporary WIP commit
git commit --no-verify -m "WIP: saving progress"
```
  - **VS Code Source Control sidebar:** Click **`...` (More Actions) → Commit → Commit (No Verify)** (requires `"git.allowNoVerifyCommit": true` in your personal User settings from [Phase 0.5](#05-configure-personal-vs-code-user-settings)).

### 3.3 Push and Open a Pull Request
```powershell
# Push the branch to GitHub and set upstream tracking
git push -u origin feat/your-feature
```
On GitHub:
1. Click **Compare & pull request**.
2. Fill in **What Changed** and **Why / Decision Log** in the auto-loaded PR template.
3. Attach a matching label (`breaking`, `enhancement`, `bug`, `chore`, `docs`, or `dependencies`) and click **Create pull request**.
4. Wait for **`test-and-lint`** to pass (`✓`).
   - *Note:* If CI fails, fix the error locally, commit, and push to the same branch. CI re-runs automatically.
   - *Note:* Any `Node.js 20 is deprecated` annotation in the post-job step is a GitHub warning, not a failure; check the step that returned `exit code 1`.
5. Click **Merge pull request** (GitHub deletes the remote feature branch automatically).

### 3.4 Sync `main` Locally
```powershell
# Switch back to main, pull the merged commit, and delete merged local branches
git switch main ; git pull ; git cleanup
```

---

## Phase 4: Docker & Publish Release

### 4.1 Add Docker Support (via Branch + PR)
Once your app structure and `uv.lock` are stable, add `.dockerignore` and `Dockerfile` on a branch (`git checkout -b chore/add-docker`):

1. **`.dockerignore`** (keeps the Docker build context small and excludes secrets, logs, and local caches):
```dockerignore
.git
.github
.vscode
.venv
.env
__pycache__
*.pyc
logs/
*.log
tests/
.pytest_cache
.ruff_cache
```

2. **`Dockerfile`** (non-root multi-stage build using `uv.lock`):
```dockerfile
# Stage 1: Build dependencies in an isolated layer
FROM python:3.12-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev

COPY . .
RUN uv sync --frozen --no-dev

# Stage 2: Minimal non-root production runtime image
FROM python:3.12-slim
RUN useradd --create-home appuser
WORKDIR /app

COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/src /app/src

USER appuser
ENV PATH="/app/.venv/bin:$PATH"
CMD ["python", "-m", "my_project.main"]
```

### 4.2 Publish a Release (Draft vs. Published)
- **Drafts stay private until published:** Release Drafter updates a single **Draft** release after every merge to `main` and never publishes it automatically.
- **Publish all release levels:** Publish `MAJOR`, `MINOR`, and `PATCH` releases when ready for a milestone or urgent fix.
- **How to publish:**
  1. Go to **Releases** on the right side of your GitHub repository page.
  2. Click **Edit** (pencil icon) on the **Draft** release.
  3. Review the version tag and release notes.
  4. Leave **Set as a pre-release** unchecked (`v0.x.y` already signals early-stage development).
  5. Click **Publish release** (instead of *Save draft*).
