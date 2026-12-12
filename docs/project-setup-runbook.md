# Master Python Project Runbook (Windows + uv + VS Code + GitHub)

This runbook is a preflight checklist and step-by-step guide for Python projects. It covers first-time machine setup, new projects, existing projects, daily work, releases, Docker, and Google Cloud Run deployment.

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

    P3Merge --> Q6{"Ready to publish\na release?"}
    Q6 -- "Yes" --> P3Rel["3.5 Publish Release on GitHub"]
    Q6 -- "No" --> Q7{"Ready to containerize\nwith Docker?"}
    P3Rel --> Q7
    Q7 -- "Yes" --> P4["Phase 4: Containerize with Docker"]
    Q7 -- "No" --> P3
    P4 --> Q8{"Ready to deploy\nto Google Cloud Run?"}
    Q8 -- "Yes" --> Q9{"First deployment\nto Cloud Run?"}
    Q8 -- "No" --> P3
    Q9 -- "Yes" --> P5A["Phase 5A: First Manual Deploy"]
    Q9 -- "No" --> P5B["Phase 5B: Automated GitHub Actions CD"]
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

3. Create `src/my_project/main.py` as your web app entry point (using FastAPI + Uvicorn):
```powershell
# Install FastAPI and Uvicorn as runtime dependencies
uv add fastapi uvicorn
```
```python
import logging

from fastapi import FastAPI

from my_project.logging_config import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="My Project")
logger.info("Application initialized.")


def get_status() -> dict[str, str]:
    return {"status": "running"}


@app.get("/")
async def root() -> dict[str, str]:
    return get_status()
```
```powershell
# Run the web app locally with auto-reload on port 8080
uv run uvicorn my_project.main:app --reload --port 8080
```
> **Building a CLI app instead?** Skip `uv add fastapi uvicorn`, replace `app = FastAPI(...)` with a `def main() -> None:` function and `if __name__ == "__main__": main()`, and run it with `uv run python -m my_project.main`.

4. Update `pyproject.toml` with Ruff rules:
```toml
# Set maximum line length for Ruff formatting and linting
[tool.ruff]
line-length = 100

# Enable pycodestyle (E), Pyflakes (F), isort (I), pyupgrade (UP), and bugbear (B)
[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B"]
```
> **Why configure Ruff in `pyproject.toml`?** Putting `[tool.ruff]` here ensures VS Code, `pre-commit`, and GitHub Actions CI all enforce the exact same rules (`line-length = 100` and lint checks):
> - `E` (pycodestyle): Style and spacing errors.
> - `F` (Pyflakes): Unused imports, unused variables, and undefined names.
> - `I` (isort): Import grouping and alphabetical sorting.
> - `UP` (pyupgrade): Modernizes syntax for your target Python version (for example, `datetime.UTC`).
> - `B` (flake8-bugbear): Catches common Python bugs and anti-patterns.
>
> **Building a CLI app instead?** Also add `[project.scripts]` (`my-project = "my_project.main:main"`) so you can run `uv run my-project` directly from the terminal.

### 1A.5 Create a Starter Test (`tests/test_main.py`)
CI runs `pytest`, and `pytest` fails with exit code 5 if zero tests exist. Always include at least one test. Do not put `__init__.py` inside `tests/`. Create `tests/test_main.py`:
```python
from my_project.main import get_status


def test_get_status() -> None:
    assert get_status() == {"status": "running"}
```

### 1A.6 Create `.env.example` and Update `.gitignore`
`.env` is gitignored so secrets and local overrides are never pushed to GitHub. Instead, create `.env.example` as a committed template showing the environment variables the app supports:
```env
# Safe template of supported environment variables (copy to .env for local overrides or secrets)
LOG_LEVEL=INFO
API_KEY=your_api_key_here
```
Copy `.env.example` to `.env` (`Copy-Item .env.example .env`) only if you need local overrides or secrets (`.env` is optional when your code provides defaults), and run with `uv run --env-file .env my-project`. Append these lines to `.gitignore`:
```gitignore
# Local secrets
.env

# Tool caches
.pytest_cache/
.ruff_cache/
```
> **Note:** Double-check `.gitignore` for any other files or folders your project creates (such as local log files like `logs/` or `*.log`, generated data, or temporary outputs) so they are not committed to Git.

### 1A.7 Configure `pre-commit` (`.pre-commit-config.yaml`)
> `pre-commit` runs Ruff and `pytest` automatically on your machine before every `git commit`. This catches lint, formatting, and test errors in seconds before you push code to GitHub. (For unfinished work-in-progress commits, [Phase 3](#32-write-code-and-commit-normal-vs-work-in-progress) shows how to bypass this hook.)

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
> These files automate Pull Request checks, release notes, and PR documentation on GitHub. `ci.yml` tests every Pull Request in a clean GitHub environment, `release-drafter` updates draft release notes when you merge to `main`, and `pull_request_template.md` adds a standard summary and decision log to each PR.
>
> **Why `runs-on: ubuntu-latest`?** GitHub Actions requires `runs-on` on every job because there is no default operating system. `ubuntu-latest` is the standard choice because Linux virtual machines start fastest and consume the fewest **Actions minutes**.
>
> **What are Actions minutes?** GitHub tracks the compute time your workflows use on GitHub-hosted servers as **Actions minutes**. Standard runners are free and unlimited on public repositories, while private repositories get a monthly free allowance—Linux runners consume **1×** minutes per minute of runtime, whereas Windows (`2×`) and macOS (`10×`) cost more.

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
2. **Check `.vscode/settings.json`:** Confirm `python.defaultInterpreterPath` is not hardcoded (for example, to `.venv/bin/python`). If it is present, remove that line and run **Developer: Reload Window** (`Ctrl+Shift+P`) in VS Code.
   - *Why:* `.venv/bin/python` is a Linux/macOS path that does not exist on Windows (Windows creates `.venv\Scripts\python.exe`). Hardcoding it causes the VS Code Ruff extension to fail with an `ENOENT` error on startup and fall back to its bundled binary instead of your project's `.venv`. Removing it lets VS Code auto-detect `.venv` on all operating systems.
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
   - **General → Pull Requests:** Check **Automatically delete head branches** — Deletes merged feature branches on GitHub automatically so stale branches do not accumulate.
   - **Issues → Labels:** Keep `enhancement`, `bug`, `dependencies`; rename `documentation` to `docs`; create `breaking` (red) and `chore` (gray) — Matches the label names in `.github/release-drafter.yml` so Release Drafter groups PRs and calculates `MAJOR.MINOR.PATCH` version bumps correctly.
   - **Rules → Rulesets → New branch ruleset:** Target **Default branch (`main`)**, set **Enforcement status** to **Active**, and enable:
     - **Restrict deletions** — Prevents accidental deletion of the `main` branch.
     - **Require a pull request before merging** *(keep Required approvals = `0`)* — Routes all changes through PRs (which triggers `ci.yml` and `release-drafter.yml`) without requiring a second reviewer on solo projects.
     - **Block force pushes** — Protects `main` from history rewrites (`git push --force`).
     - **Require status checks to pass before merging** → add **`test-and-lint`** — Blocks the **Merge pull request** button until `ci.yml` passes (without this, failed CI checks are only informational and still allow merging).
       - *Note:* GitHub only auto-suggests checks that ran within the last 7 days. If `test-and-lint` does not appear in the dropdown, type `test-and-lint` manually and add it.
       - *Note:* Leave **Require branches to be up to date before merging** unchecked (avoiding extra CI re-runs when `main` moves on solo work) and leave **Do not require status checks on creation** unchecked (`main` already exists).

---

## Phase 3: Daily Branch, Hook & PR Cycle

*From this point on, `main` is protected. All changes happen on feature or fix branches.*

### How Quality Checks Work Together (Automatic, Hook, Manual, and CI)
| Stage | Tool | Mode | What It Checks and Commands |
| :--- | :--- | :--- | :--- |
| **On file save** | VS Code + Ruff extension | **Automatic** | Formats and sorts imports in **only the active Python file you save** (does not check the rest of the repo). |
| **On `git commit`** | `pre-commit` (`.pre-commit-config.yaml`) | **Automatic** *(bypassable)* | Runs `uv run ruff check .`, `uv run ruff format --check .`, and `uv run pytest` across the whole repo (including `.md` Python blocks and non-auto-fixable lint errors). |
| **Manual check** | PowerShell + `uv` | **Manual** | First preview all checks without editing files (`uv run ruff check --diff .`, `uv run ruff format --check --diff .`, `uv run pytest`, or `uv run pre-commit run --all-files`), then fix any issues with `uv run ruff check --fix .` and `uv run ruff format .`. |
| **On PR to `main`** | GitHub Actions (`ci.yml`) | **Automatic** *(required gate)* | Runs `uv sync --frozen`, `uv run ruff check . && uv run ruff format --check .`, and `uv run pytest` on a clean GitHub runner. Blocks merge if red. |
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

### 3.5 Publish a Release (Draft vs. Published)
- **Drafts stay private until published:** Release Drafter updates a single **Draft** release after every merge to `main` and never publishes it automatically.
- **Publish all release levels:** Publish `MAJOR`, `MINOR`, and `PATCH` releases when ready for a milestone or urgent fix.
- **How to publish:**
  1. Go to **Releases** on the right side of your GitHub repository page.
  2. Click **Edit** (pencil icon) on the **Draft** release.
  3. Review the version tag and release notes.
  4. Leave **Set as a pre-release** unchecked (`v0.x.y` already signals early-stage development).
  5. Click **Publish release** (instead of *Save draft*).

---

## Phase 4: Containerize with Docker

### 4.1 Prerequisite: Install Docker
Before building or testing containers locally, your computer must have **Docker Desktop** (or Docker Engine) installed and running:
```powershell
# Verify Docker is installed and the Docker daemon is running
docker --version
```

### 4.2 Add Docker Support (via Branch + PR)
Once your app structure and `uv.lock` are stable, add `.dockerignore` and `Dockerfile` on a branch (`git checkout -b chore/add-docker`):

1. **`.dockerignore`** (keeps the Docker build context small and excludes secrets and local caches):
```dockerignore
# Exclude Git history, GitHub workflows, and local editor/hook config
.git
.gitignore
.github
.vscode
.pre-commit-config.yaml

# Exclude local virtual environment and secrets
.venv
.env

# Exclude Python bytecode and tool caches
__pycache__
*.py[oc]
.pytest_cache
.ruff_cache

# Exclude tests and documentation not needed at runtime
tests/
docs/
```
> **Note:** Double-check `.dockerignore` for any other project-specific files or folders (such as local log files like `logs/` or `*.log`, sample data, or docs) so they are not copied into the Docker image.

2. **`Dockerfile`** (non-root multi-stage build using `uv.lock` and a pinned `uv` version):
```dockerfile
# Stage 1: Builder image (isolates uv and build steps from the final runtime image)
# Use -slim instead of full python:3.12 to avoid ~1 GB of unused Debian build
# tools while keeping glibc compatibility
FROM python:3.12-slim AS builder

# Pin uv to match your local uv version (check with 'uv --version') for reproducible builds
COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /uvx /bin/

# Set the working directory inside the container
WORKDIR /app

# Copy dependency manifests first so Docker caches the dependency layer
# unless pyproject.toml or uv.lock changes
COPY pyproject.toml uv.lock ./

# Install locked runtime dependencies only (--frozen enforces uv.lock;
# --no-dev excludes test/lint tools; --no-install-project skips your app for now)
RUN uv sync --frozen --no-install-project --no-dev

# Copy the remaining project files (filtered by .dockerignore)
COPY . .

# Install your local application package into /app/.venv
RUN uv sync --frozen --no-dev

# Stage 2: Minimal non-root production runtime image (no uv binaries or build cache)
FROM python:3.12-slim

# Create a non-root user so the app never runs with root privileges in production
RUN useradd --create-home appuser

# Set the runtime working directory
WORKDIR /app

# Copy only the built virtual environment and application source from Stage 1
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/src /app/src

# Switch to the non-root user before starting the application
USER appuser

# Put the virtual environment's python and uvicorn executables on PATH
ENV PATH="/app/.venv/bin:$PATH"

# Run the web app with Uvicorn (works identically in local Docker and Google Cloud Run):
# - sh -c: runs a shell so ${PORT:-8080} expands (exec form alone does not expand env vars)
# - exec: replaces sh with uvicorn as PID 1 so Ctrl+C and Cloud Run SIGTERM shut down cleanly
# - --host 0.0.0.0: listens on all container interfaces so external/Cloud Run traffic can connect
# - --port ${PORT:-8080}: uses Cloud Run's injected $PORT, defaulting to 8080 locally
CMD ["sh", "-c", "exec uvicorn my_project.main:app --host 0.0.0.0 --port ${PORT:-8080}"]
```
> **Building a Docker image for a CLI app instead?** Replace the `CMD` line above with `CMD ["python", "-m", "my_project.main"]` (no shell or port binding needed).

3. **Build and verify the Docker image** (same image you will push to Cloud Run). On Windows, Docker Desktop stores images inside its own internal WSL 2 virtual disk (managed via `docker images`, not File Explorer):
```powershell
# Build the Docker image from the Dockerfile in the current directory.
# Commonly my-project is the name of the GitHub project repo for consistency.
docker build -t my-project .

# Above we did not specify a build version for the image. This is standard practice.
# Instead the tag defaults to 'latest'. Confirm this by listing the local image.
docker images my-project
```

### 4.3 Local Container Smoke Test
`docker build` only builds the image; it does not run your app. Run the container locally to test the full packaged environment (Linux, `appuser` permissions, `.venv`, Uvicorn, and endpoints) before pushing to Google Cloud:
```powershell
# Map local port 8080 to container port 8080 and remove the container automatically when stopped
docker run --rm -p 8080:8080 my-project
```
1. **Check the VS Code terminal:**
   - Confirm your single-line JSON startup log appears (`"severity": "INFO"`).
   - Confirm Uvicorn is listening on `http://0.0.0.0:8080` with no permission errors.
   - Watch live HTTP request logs appear as you test in the browser.
2. **Check your web browser:**
   - `http://127.0.0.1:8080/` — Your main app or mounted Gradio UI (test interactive inputs end-to-end).
   - `http://127.0.0.1:8080/health` — Status JSON (if you expose a health endpoint alongside a mounted UI).
   - `http://127.0.0.1:8080/docs` — FastAPI Swagger UI.
3. Press **`Ctrl+C`** (and **`Enter`** if the prompt has not redrawn) in the VS Code terminal to stop and automatically remove (`--rm`) the test container.
   - *Why `exec` in `Dockerfile` matters:* Without `exec`, `sh` stays as PID 1 and swallows `Ctrl+C` (and Cloud Run's `SIGTERM`), leaving the container running in the background.
   - *If the terminal freezes or `port 8080 is already allocated`:* Open a second VS Code terminal tab (`+` or `Ctrl+Shift+\``) and stop the container manually:
```powershell
# List running containers to find the container ID
docker ps

# Stop and auto-remove (--rm) the container
docker stop <CONTAINER_ID>
```

> **Building a Docker image for a CLI app instead?** Omit `-p 8080:8080`, run `docker run --rm my-project` to verify terminal output, and skip [Phase 5A/5B](#phase-5a-first-deployment-to-google-cloud-run-manual-via-gcloud) since CLI tools are not hosted on Cloud Run.

---

## Phase 5A: First Deployment to Google Cloud Run (Manual via `gcloud`)

*Run this phase once for your first deployment after [Phase 4](#phase-4-containerize-with-docker). For automated deployments on future updates, continue to [Phase 5B](#phase-5b-subsequent-deployments-automated-via-github-actions-cd).*

### 5A.1 Prerequisite: Install and Sign In to Google Cloud CLI
Google Cloud CLI (`gcloud`) lets you manage Google Cloud resources and deploy containers directly from the VS Code terminal; we use it instead of browser-based Cloud Shell (which lacks your local files) or GitHub Actions CD (which requires extra OIDC/service-account setup before your first deploy).

Run this one-time setup on your Windows computer:
1. Download and run the official Windows installer from the [Google Cloud CLI Windows installation guide](https://docs.cloud.google.com/sdk/docs/install-sdk?hl=en#windows).
2. Complete the **`gcloud init` installer prompt** (before restarting VS Code):
   - At the end of installation, the wizard asks to **Start Google Cloud SDK Shell** and **Run `gcloud init`**. Leave both checked and click **Finish**.
   - A shell window opens and runs `gcloud init`. When prompted *"Would you like to sign in (Y/n)?"*, enter `Y` and sign in with your Google account in the browser.
   - After sign-in, select an existing cloud project from the numbered list (or choose the option to create a new project). If you prefer to create a new project and link Billing in the browser first, you can select any existing project now and switch to the new project in [Section 5A.2](#5a2-create-or-select-a-google-cloud-project-and-link-billing).
   - If asked *"Do you want to configure a default Compute Region and Zone? (Y/n)"*, enter `n` (or select your preferred region). Cloud Run deployment specifies `--region` explicitly in [Section 5A.6](#5a6-deploy-to-cloud-run). Alternatively, set a default Cloud Run region from any terminal (`europe-west1` in Belgium is a Tier 1 lowest-cost region with low latency to Dublin):
```powershell
# Set the default Cloud Run region (europe-west1 = Belgium, Tier 1 pricing, low latency to Dublin)
gcloud config set run/region europe-west1

# Check this and all current settings
gcloud config list
```
3. Restart VS Code so `gcloud` loads into `PATH`.
4. Verify the installation and active account in the VS Code terminal:
```powershell
# Confirm gcloud is installed and available on PATH
gcloud --version

# Confirm your Google account is signed in (run 'gcloud auth login' only if no account is listed)
gcloud auth list
```

### 5A.2 Create (or Select) a Google Cloud Project and Link Billing
A Google Cloud project isolates your app's APIs, permissions, and billing from other apps; we create a dedicated project rather than reusing an existing one so unrelated apps do not share permissions, quotas, or costs.

1. If you already created or selected your target project during `gcloud init` in [Section 5A.1](#5a1-prerequisite-install-and-sign-in-to-google-cloud-cli), skip to step 3.
2. Otherwise, open the [Google Cloud Console](https://console.cloud.google.com/), click the project dropdown at the top, select **New Project**, enter a project name, note the **Project ID**, and click **Create**.
3. Open **Billing** in the Cloud Console and link an active billing account to your project.
   - *Note:* Artifact Registry and Cloud Run require an active billing account even when usage stays within the free tier.

### 5A.3 Enable APIs and Create an Artifact Registry Repository
Artifact Registry stores your private Docker images and the Cloud Run API runs them on managed serverless infrastructure; we use them instead of deploying straight from source with `gcloud run deploy --source .`, because `--source .` hides the build in Cloud Build and skips testing the exact image locally first.

1. **Set your active Google Cloud project** in the VS Code terminal so all later `gcloud` commands target the right project:
```powershell
# Set your active Google Cloud project in gcloud
gcloud config set project <PROJECT_ID>

# Check this and all current settings
gcloud config list
```
2. **Enable the Artifact Registry and Cloud Run APIs** using either method:
   - **Option A (Cloud Console):**
     - Search for **Artifact Registry** in the top search bar, open it, and click **Enable**.
     - Search for **Cloud Run** in the top search bar, open it, and click **Enable**.
   - **Option B (VS Code terminal):**
```powershell
# Enable both Artifact Registry and Cloud Run APIs
# You could add --project=<PROJECT_ID>, otherwise we use the currently set project
gcloud services enable artifactregistry.googleapis.com run.googleapis.com

# Confirm by querying Google Cloud directly for active services on your current project
gcloud services list --enabled --filter="NAME:(artifactregistry.googleapis.com OR run.googleapis.com)"
```
3. **Create an Artifact Registry repository:**
   - Open **Artifact Registry** in the Cloud Console and click **Create Repository**.
   - Configure these settings and leave everything else as default:
     - **Name:** Enter a short repository name (for example, `apps`).
     - **Format:** Select **Docker**.
     - **Mode:** Select **Standard**.
     - **Location type / Region:** Select a **Region** close to you or your users (for example, `europe-west1`).
     - **Encryption:** Select **Google-managed encryption key**.
     - **Vulnerability scanning:** Select **Disabled** to avoid extra costs.
4. **Optional (for AI Studio / Gemini agent API keys):** If this project will use Gemini API keys in Google AI Studio, also enable the Generative Language API:
```powershell
# Enable the Gemini / Generative Language API for Google AI Studio API keys
# You could add --project=<PROJECT_ID>, otherwise we use the currently set project
gcloud services enable generativelanguage.googleapis.com

# Confirm by querying Google Cloud directly for an active service on your current project
gcloud services list --enabled --filter="config.name:generativelanguage.googleapis.com"
```
   - Then create an API key in [Google AI Studio](https://aistudio.google.com/apikey) linked to `<PROJECT_ID>`, store it in your local `.env` for local runs, and configure it in Cloud Run **Variables & Secrets** (or Secret Manager) for live deployment.

### 5A.4 Authenticate Docker with Artifact Registry
Configuring Docker authentication lets your local Docker client push images securely to Google Cloud Artifact Registry using your `gcloud` credentials; we use this instead of a static service-account JSON key because JSON keys must be stored and rotated safely, whereas `gcloud` uses short-lived tokens.

Run this command in the VS Code terminal so Docker can push images to your Artifact Registry region:
```powershell
# Grant Docker permission to push images to your Artifact Registry region 
gcloud auth configure-docker <REGION>-docker.pkg.dev

# To confirm, check that there is a credHelpers entry "<REGION>-docker.pkg.dev": "gcloud"
Get-Content "$env:USERPROFILE\.docker\config.json"

# Verify that Docker's Google Cloud credential helper can fetch a live access token for your region
"https://<REGION>-docker.pkg.dev" | docker-credential-gcloud get
```

### 5A.5 Tag and Push the Docker Image
Tagging links your local Docker image to a specific Artifact Registry path and version so Cloud Run knows where to pull it from; we tag and push locally instead of building remotely in Cloud Build so we deploy the exact image we already verified with `docker run`.

Tag your local Docker image with the full Artifact Registry path (`<REGION>-docker.pkg.dev/<PROJECT_ID>/<REPO_NAME>/<IMAGE_NAME>:<TAG>`) and push it:
```powershell
# Tag the local image with the full Artifact Registry path and version tag
docker tag my-project:latest <REGION>-docker.pkg.dev/<PROJECT_ID>/<REPO_NAME>/my-project:v0.1.0

# Confirm both 'my-project:latest' and the new Artifact Registry tag share the same IMAGE ID
docker images

# Push the tagged image to Artifact Registry
docker push <REGION>-docker.pkg.dev/<PROJECT_ID>/<REPO_NAME>/my-project:v0.1.0
```
> **Why use a version tag like `v0.1.0`?** Tagging each push with a version instead of only `:latest` makes it clear which release is running in Cloud Run and simplifies rollbacks.

### 5A.6 Deploy to Cloud Run
Deploying creates or updates a live, HTTPS-enabled Cloud Run service from your pushed image and scales containers automatically to match traffic; we use `gcloud run deploy` instead of clicking through the Cloud Console UI (slower to repeat) or GitHub Actions CD (better added after your first manual deploy succeeds).

Deploy the pushed image from Artifact Registry to Cloud Run:
```powershell
# Deploy the container image to Cloud Run with public unauthenticated access
gcloud run deploy <SERVICE_NAME> --image <REGION>-docker.pkg.dev/<PROJECT_ID>/<REPO_NAME>/my-project:v0.1.0 --region <REGION> --allow-unauthenticated
```
When the deployment succeeds, `gcloud` prints the active revision and your live HTTPS `Service URL`, for example:
```text
Service [my-project] revision [my-project-00001-abc] has been deployed and is serving 100 percent of traffic.
Service URL: https://my-project-123456789012.europe-west1.run.app
```
- **Public vs. private access:** Use `--allow-unauthenticated` for public web apps and demos so anyone with the URL can open it. Use `--no-allow-unauthenticated` if only authenticated IAM users should access the service.
- **Environment variables and secrets:** Because `.env` is excluded from the Docker image, pass runtime settings (such as `LOG_LEVEL=INFO`) using `--set-env-vars LOG_LEVEL=INFO` or configure them in **Cloud Console → Cloud Run → Variables & Secrets**.

### 5A.7 Verify and Share
Verifying the live URL and Cloud Logging confirms that your container starts, serves HTTP requests, and emits structured JSON logs before you share it; we check Logs in the Cloud Console instead of `gcloud run services logs read` in the terminal because the Console provides `severity` filters and cleaner traceback inspection.

1. Copy the **Service URL** printed by `gcloud run deploy` and open it in your browser (for example, test `/` and `/health`).
2. Open **Cloud Console → Cloud Run → your service → Logs** to confirm your `python-json-logger` JSON entries appear with the expected `severity` badges.
3. Share the Service URL with colleagues.

---

## Phase 5B: Subsequent Deployments (Automated via GitHub Actions CD)

*Set up this phase after your first manual deployment in [Phase 5A](#phase-5a-first-deployment-to-google-cloud-run-manual-via-gcloud) succeeds.*

### 5B.1 Configure Keyless Authentication (Workload Identity Federation)
Workload Identity Federation lets GitHub Actions deploy to Google Cloud using short-lived OIDC tokens. Use this method instead of a static service-account JSON key so no long-lived secret is ever stored in GitHub.

#### 1. Create a Dedicated Deployer Service Account
Create a separate `github-deployer` Service Account for CI/CD deployments. Do not edit or reuse the **Default compute service account** (`<PROJECT_NUMBER>-compute@developer.gserviceaccount.com`), because Cloud Run uses that account as the *runtime* identity for your running containers.

1. Open **IAM & Admin → Service Accounts** in the Cloud Console.
2. Click **+ Create service account**.
3. Enter `github-deployer` as the **Service account name** and click **Create and continue**.
4. Grant these three roles on `<PROJECT_ID>` and leave **IAM Condition** blank for each role:
   - **Artifact Registry Writer** (`roles/artifactregistry.writer`) — Allows pushing Docker images.
   - **Cloud Run Developer** (`roles/run.developer`) — Allows deploying revisions to Cloud Run.
   - **Service Account User** (`roles/iam.serviceAccountUser`) — Allows attaching the runtime service account to Cloud Run during deployment.
5. Click **Done**.

#### 2. Enable the IAM Service Account Credentials API and Create a Workload Identity Pool
Enable `iamcredentials.googleapis.com` before creating the pool so GitHub Actions can impersonate `github-deployer` without permission errors. A Workload Identity Pool groups external identity providers (such as GitHub) that exchange OIDC tokens for short-lived Google Cloud credentials.

1. Enable the **IAM Service Account Credentials API** in the VS Code terminal (or enable it in the Cloud Console under **APIs & Services**):
```powershell
# Enable the IAM Service Account Credentials API for Workload Identity impersonation
gcloud services enable iamcredentials.googleapis.com --project=<PROJECT_ID>
```
2. Open **IAM & Admin → Workload Identity Federation** in the Cloud Console.
3. Click **+ Create pool**.
4. Enter `github-pool` as the **Name** (and an optional description), then click **Continue**.

#### 3. Add the GitHub OIDC Provider and Attribute Rules
Setting `https://token.actions.githubusercontent.com` as the issuer lets Google Cloud verify GitHub's signed OIDC tokens. Adding an attribute condition rejects tokens from other GitHub accounts at the pool level.

1. Under **Select a provider**, choose **OpenID Connect (OIDC)**.
2. Enter `github-provider` as the **Provider name**.
3. Enter `https://token.actions.githubusercontent.com` as the **Issuer (URL)**.
4. Leave **Default audience** selected and click **Continue**.
5. Under **Configure provider attributes**, enter two attribute mappings:
   - **Google 1:** `google.subject` → **OIDC 1:** `assertion.sub`
   - **Google 2** *(click **Add mapping**)*: `attribute.repository` → **OIDC 2:** `assertion.repository`
6. Under **Attribute conditions**, enter one of these conditions:
   - `assertion.repository_owner == '<your-username>'` — Allows any repository owned by your GitHub account into the pool (useful when sharing one Google Cloud project across multiple small repositories).
   - `assertion.repository == '<your-username>/my-project'` — Restricts the pool to a single repository.
7. Click **Save**.

#### 4. Grant the Pool Access to Impersonate `github-deployer`
Select **Grant access using service account impersonation** instead of *Grant access using federated identities* so GitHub Actions uses `github-deployer` and its three roles. Filtering by `repository` ensures only the approved repository can impersonate `github-deployer`.

1. On the `github-pool` details page, click **Grant access**.
2. Select **Grant access using service account impersonation**.
3. Select `github-deployer@<PROJECT_ID>.iam.gserviceaccount.com` under **Service account**.
4. Under **Select principals**, select **Only identities matching the filter**.
5. Enter `repository` as the **Attribute name**.
6. Enter `<your-username>/my-project` as the **Attribute value** (always use the full `owner/repo` format).
7. Click **Save**, and dismiss the *Configure your application* dialog if it appears.

#### 5. Copy the Provider Resource Name and Add GitHub Repository Variables
Repository Variables store non-secret identifiers that `google-github-actions/auth@v2` uses to request short-lived OIDC credentials.

1. Run this command in the VS Code terminal to print the exact provider resource name:
```powershell
# Print the full Workload Identity Provider resource name for GitHub Actions
gcloud iam workload-identity-pools providers describe github-provider --location=global --workload-identity-pool=github-pool --format="value(name)"
```
2. Open your GitHub repository and go to **Settings → Secrets and variables → Actions → Variables**.
3. Add two **Repository Variables** (not Secrets—neither value is private):
   - `GCP_WORKLOAD_IDENTITY_PROVIDER` — Full provider resource name (`projects/<PROJECT_NUMBER>/locations/global/workloadIdentityPools/github-pool/providers/github-provider`).
   - `GCP_SERVICE_ACCOUNT` — Email of the deployer service account (`github-deployer@<PROJECT_ID>.iam.gserviceaccount.com`).

### 5B.2 Add `.github/workflows/deploy.yml` (via Branch + PR)
Automating deployments on merge to `main` ensures every reviewed, CI-passing PR ships consistently; we trigger on `push` to `main` (or `release: types: [published]`) instead of manual `gcloud` commands so you never deploy unreviewed local code.

Create `.github/workflows/deploy.yml` on a feature branch (`git checkout -b chore/add-cd`):
```yaml
name: Deploy to Cloud Run

on:
  push:
    branches:
      - main

permissions:
  contents: read
  # Required for Workload Identity Federation (OIDC) tokens
  id-token: write

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      # Authenticate to Google Cloud using short-lived OIDC tokens
      - id: auth
        uses: google-github-actions/auth@v2
        with:
          workload_identity_provider: ${{ vars.GCP_WORKLOAD_IDENTITY_PROVIDER }}
          service_account: ${{ vars.GCP_SERVICE_ACCOUNT }}

      # Configure Docker to push to your Artifact Registry region
      - uses: google-github-actions/setup-gcloud@v2
      - run: gcloud auth configure-docker <REGION>-docker.pkg.dev --quiet

      # Build and push the image tagged with the Git commit SHA
      - name: Build and push image
        run: |
          docker build -t <REGION>-docker.pkg.dev/<PROJECT_ID>/<REPO_NAME>/my-project:${{ github.sha }} .
          docker push <REGION>-docker.pkg.dev/<PROJECT_ID>/<REPO_NAME>/my-project:${{ github.sha }}

      # Deploy the newly pushed image revision to Cloud Run
      - uses: google-github-actions/deploy-cloudrun@v2
        with:
          service: <SERVICE_NAME>
          region: <REGION>
          image: <REGION>-docker.pkg.dev/<PROJECT_ID>/<REPO_NAME>/my-project:${{ github.sha }}
```

### 5B.3 What to Expect After You Merge a Pull Request
Once `deploy.yml`, `github-deployer`, and Workload Identity Federation are configured, every merged pull request deploys automatically without manual `gcloud` or `docker` commands.

1. **While the pull request is open:** Only the CI workflow (`test-and-lint`) runs. `deploy.yml` does not deploy unmerged branches.
2. **When you merge the pull request to `main`:** GitHub triggers the **Deploy to Cloud Run** workflow automatically.
3. **Keyless sign-in:** `google-github-actions/auth@v2` requests a short-lived OIDC token from GitHub and impersonates `github-deployer`.
4. **Build and push:** GitHub Actions builds the Docker image from `Dockerfile`, tags it with the Git commit SHA, and pushes it to Artifact Registry.
5. **Rollout:** `google-github-actions/deploy-cloudrun@v2` deploys a new Cloud Run revision and routes 100% of traffic to it while keeping the same Service URL.
6. **Verify the deployment and find the live URL:**
   - Open the **Actions** tab in GitHub and confirm the **Deploy to Cloud Run** run shows a green checkmark (`✓`).
   - Find your live **Service URL** using any of these methods:
     - Expand the `deploy-cloudrun` step in the GitHub Actions log to view the printed URL.
     - Open **Cloud Console → Cloud Run → `<SERVICE_NAME>`** and copy the **URL** at the top of the page.
     - Run this command in the VS Code terminal:
```powershell
# Print the live Cloud Run Service URL
gcloud run services describe <SERVICE_NAME> --region <REGION> --format="value(status.url)"
```
   - Open the **Service URL** in a browser to verify the updated app.

### 5B.4 Alternative: Manual Redeploy Before CD Is Configured
If you need to push an urgent update before setting up `deploy.yml`, repeat the build, tag (with a new version such as `v0.1.1`), push, and deploy commands from [Sections 4.2](#42-add-docker-support-via-branch--pr) and [5A.5–5A.7](#5a5-tag-and-push-the-docker-image).
