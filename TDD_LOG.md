# TDD Log

Strict red/green log from implementation. Commands were run in `/home/raspi/todoquery`.

1. Parser line handling
   - RED: `uv run pytest tests/test_parser_lines.py -q` -> failed during collection with `ModuleNotFoundError: No module named 'todoquery.parser'`.
   - GREEN: implemented `models.py` and minimal `parser.py`; `uv run pytest tests/test_parser_lines.py -q && uv run pytest -q` -> `2 passed`, then `2 passed`.

2. Priority parsing
   - RED: `uv run pytest tests/test_parser_priority.py -q` -> `1 failed, 1 passed`; priority was `None` for `(A) Call Bob`.
   - GREEN: implemented start-of-line uppercase single-letter priority parsing; `uv run pytest tests/test_parser_priority.py -q && uv run pytest -q` -> `2 passed`, then `4 passed`.

3. Created date parsing
   - RED: `uv run pytest tests/test_parser_created_date.py -q` -> `2 failed, 1 passed`; valid leading dates were not extracted.
   - GREEN: implemented calendar-valid ISO created date extraction; `uv run pytest tests/test_parser_created_date.py -q && uv run pytest -q` -> `3 passed`, then `7 passed`.

4. Context/project parsing
   - RED: `uv run pytest tests/test_parser_contexts_projects.py -q` -> `2 failed`; context/project lists were empty.
   - GREEN: implemented `@context` and `+project` token extraction/removal; `uv run pytest tests/test_parser_contexts_projects.py -q && uv run pytest -q` -> `2 passed`, then `9 passed`.

5. Due date and tags
   - RED: `uv run pytest tests/test_parser_due_tags.py -q` -> `4 failed`; due dates and key/value tags were not extracted.
   - GREEN: implemented valid `due:` extraction, invalid due preservation as tag, generic tags, duplicate last-wins; `uv run pytest tests/test_parser_due_tags.py -q && uv run pytest -q` -> `4 passed`, then `13 passed`.

6. Query API
   - RED: `uv run pytest tests/test_query.py -q` -> failed during collection with `ModuleNotFoundError: No module named 'todoquery.query'`.
   - GREEN attempt: implemented `TodoQuery`; `uv run pytest tests/test_query.py -q && uv run pytest -q` -> `1 failed, 5 passed` because empty-list sort values were not treated as missing.
   - GREEN: fixed missing-value sort key; `uv run pytest tests/test_query.py -q && uv run pytest -q` -> `6 passed`, then `19 passed`.

7. CLI
   - RED: `uv run pytest tests/test_cli.py -q` -> failed during collection with `ModuleNotFoundError: No module named 'todoquery.cli'`.
   - GREEN: implemented argparse CLI and console entry point target; `uv run pytest tests/test_cli.py -q && uv run pytest -q` -> `4 passed`, then `23 passed`.

8. Completed todo.txt tasks
   - RED: `uv run pytest tests/test_parser_completed.py -q` -> `3 failed`; `Todo` had no `completed` or `completion_date` fields.
   - GREEN: added completed-task parsing for `x COMPLETION_DATE [CREATION_DATE] [pri:ORIGINAL_PRIORITY]`, model fields, query/CLI filtering support, and docs; `uv run pytest tests/test_parser_completed.py -q` -> `3 passed`.
   - Backwards-compat RED: added incomplete-task `pri:A` test; `uv run pytest tests/test_parser_completed.py -q` -> `1 failed, 3 passed` because `pri:A` was being promoted to priority on incomplete tasks.
   - Backwards-compat GREEN/final: restricted `pri:A` promotion to completed tasks only; `uv run pytest tests/test_parser_completed.py -q && uv run pytest -q && uv run todoquery "/home/raspi/obsidian-vaults/Obsidian Vault/00 - TODO.md" --filter completed=true --sort completion_date` -> `4 passed`, `29 passed`, then JSON containing the completed Obsidian example.
