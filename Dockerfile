# Stage 1: Builder image (isolates uv and build steps from the final runtime image)
# Use -slim instead of full python:3.12 to avoid ~1 GB of unused Debian build
# tools while keeping glibc compatibility
FROM python:3.12-slim AS builder

# Pin uv to match uv.lock/pyproject.toml instead of :latest for reproducible builds
COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /uvx /bin/

# Set the working directory inside the container
WORKDIR /app

# Copy dependency manifests first so Docker caches the dependency layer
# unless pyproject.toml or uv.lock changes
COPY pyproject.toml uv.lock ./

# Install locked runtime dependencies only (--frozen enforces uv.lock;
# --no-dev excludes test/lint tools; --no-install-project skips our app for now;
# BuildKit cache mount keeps uv's download cache out of the image layer)
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-dev

# Copy the remaining project files (filtered by .dockerignore)
COPY . .

# Install the local application package into /app/.venv
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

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

# Prevent Python from writing .pyc files, ensure unbuffered logs for Cloud Run,
# and put the virtual environment's python and uvicorn executables on PATH
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

# Run the app with Uvicorn when the container starts:
# - sh -c: runs a shell so ${PORT:-8080} expands (exec form alone does not expand env vars)
# - exec: replaces sh with uvicorn as PID 1 so Ctrl+C and Cloud Run SIGTERM shut down cleanly
# - uvicorn gcp_hello_world.main:app: serves the FastAPI app (with Gradio mounted at /)
# - --host 0.0.0.0: listens on all container interfaces so external/Cloud Run traffic can connect
# - --port ${PORT:-8080}: uses Cloud Run's injected $PORT, defaulting to 8080 locally
CMD ["sh", "-c", "exec uvicorn gcp_hello_world.main:app --host 0.0.0.0 --port ${PORT:-8080}"]
