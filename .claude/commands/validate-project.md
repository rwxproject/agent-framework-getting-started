---
name: validate-project
description: Validate project structure, imports, config, and schemas
---

# /validate-project

Validate the Agent Framework Getting Started project for correctness and completeness.

## Checks to Perform

1. **Directory structure** — Verify all expected directories exist under `src/taskflow/` and each has an `__init__.py`.

2. **Config files** — Verify:
   - `taskflow.config.yaml` exists and is valid YAML
   - `.env` exists (or `.env.example` as fallback)
   - `pyproject.toml` has correct dependencies

3. **Imports** — Run a basic import check:
   ```
   uv run python -c "from taskflow.config import create_client, get_config; print('Config OK')"
   uv run python -c "from taskflow.models import Task, Project; print('Models OK')"
   ```

4. **Code quality** — Run linter and formatter:
   ```
   uv run ruff check src/ tests/
   uv run ruff format --check src/ tests/
   ```

5. **Tests** — Run the test suite:
   ```
   uv run pytest tests/ -v --tb=short
   ```

6. **Phase completeness** — For each phase the user has reached, verify:
   - Phase 1: At least one agent definition exists
   - Phase 2: At least one `@tool` function exists
   - Phase 3: At least one middleware class exists
   - Phase 4: Session usage or context provider exists
   - Phase 5: MCP tool or skill registration exists
   - Phase 6: At least one orchestration exists
   - Phase 7: At least one workflow with WorkflowBuilder exists
   - Phase 8: Declarative agent YAML or discovery setup exists
   - Phase 9: A2A endpoint exists
   - Phase 10: OpenTelemetry instrumentation exists

7. **Report** — Produce a summary:
   ```
   Project Validation Report
   ========================
   Structure:    [PASS/FAIL]
   Config:       [PASS/FAIL]
   Imports:      [PASS/FAIL]
   Lint:         [PASS/FAIL]
   Tests:        [X passed, Y failed]
   Phase:        [N of 10 complete]
   ```

8. If any checks fail, provide specific instructions to fix each issue.
