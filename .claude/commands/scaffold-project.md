---
name: scaffold-project
description: Initialize a new agent framework project with directory structure, pyproject.toml, and config
---

# /scaffold-project

Initialize a new Agent Framework Getting Started project. Perform the following steps:

1. Create the directory structure:
   ```
   src/taskflow/
     __init__.py
     config.py
     models.py
     agents/__init__.py
     tools/__init__.py
     middleware/__init__.py
     providers/__init__.py
     orchestrations/__init__.py
     workflows/__init__.py
     mcp/__init__.py
     a2a/__init__.py
     declarative/__init__.py
     discovery/__init__.py
     hosting/__init__.py
     observability/__init__.py
   tests/
     __init__.py
     test_phase_01/__init__.py
     ...through...
     test_phase_10/__init__.py
   examples/
   docs/
   ```

2. Create `pyproject.toml` with:
   - Project name and Python >=3.12 requirement
   - Core dependency: `agent-framework-core>=1.0.0b251120`
   - Optional dependency groups: azure, ollama, anthropic, orchestrations, declarative, a2a, devui, observability, all, dev
   - Hatch build system targeting `src/taskflow`
   - Pytest with asyncio_mode="auto"
   - Ruff config with line-length=120

3. Create `taskflow.config.yaml.example` with all provider configurations commented out.

4. Create `.env.example` with all provider environment variables commented out.

5. Create `src/taskflow/config.py` with the `create_client()` factory that reads from `taskflow.config.yaml` and `.env`.

6. Create `src/taskflow/models.py` with base Pydantic models: `Task`, `Project`, `TaskStatus`, `TaskPriority`.

7. Create `.python-version` with `3.13`.

8. Run:
   ```
   uv venv --python 3.13
   source .venv/bin/activate
   uv sync --all-extras
   ```

9. Verify the setup by running `uv run python -c "from taskflow.config import get_config; print(get_config())"`.

Ask the user which LLM provider they want to configure as their default before generating the config files.
