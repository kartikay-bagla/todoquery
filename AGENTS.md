# Agent Operating Guide for todoquery

This file is for AI agents and human maintainers entering this repository cold.

## Prime directive

Keep this project small, dependency-light, and test-driven. It is a simple Python library and CLI for parsing todo.txt-like files into editable JSON, then filtering and sorting the parsed items.

## Quick orientation

- Project root: `/home/raspi/todoquery`
- Package source: `src/todoquery/`
- Tests: `tests/`
- Main user docs: `README.md`
- Implementation/TDD history: `TDD_LOG.md`
- Static project context: `CONTEXT.md`
- Package manager / runner: `uv`
- Python requirement: `>=3.11`
- Runtime dependencies: none
- Dev dependency: `pytest`

## Required commands

Run the full test suite before claiming success:

```sh
cd /home/raspi/todoquery
uv run pytest -q
```

Run the CLI manually:

```sh
cd /home/raspi/todoquery
uv run todoquery sample.txt --filter priority=A --sort due_date
```

Install into another uv project:

```sh
cd /path/to/other/project
uv add /home/raspi/todoquery
```

Editable install into another uv project:

```sh
cd /path/to/other/project
uv add --editable /home/raspi/todoquery
```

## Development doctrine

Use strict TDD for behavior changes:

1. Write or update the failing test first.
2. Run the specific test and confirm it fails for the expected reason.
3. Implement the smallest code change that makes it pass.
4. Run the specific test and then `uv run pytest -q`.
5. Refactor only while green.
6. Update `TDD_LOG.md` when adding notable behavior.

Do not add production code without a failing test unless the user explicitly waives TDD.

## Important files

- `src/todoquery/models.py`
  - Defines the `Todo` dataclass and `Todo.to_dict()` JSON shape.
- `src/todoquery/parser.py`
  - Parses raw text into `Todo` objects.
  - Owns line ignoring, completed status, completion date, priority extraction, created date extraction, contexts, projects, due dates, completed-task `pri:A`, and generic tags.
- `src/todoquery/query.py`
  - Defines `TodoQuery`, chainable filtering, sorting, list output, and JSON output.
- `src/todoquery/cli.py`
  - Argparse CLI entry point used by the `todoquery` console script.
- `src/todoquery/__init__.py`
  - Public API exports.
- `tests/`
  - Behavior documentation. Read tests before changing code.

## Parsing contract

The parser intentionally follows this order:

1. Ignore blank lines and comment lines where the first non-whitespace character is `#`.
2. Extract completed status and `completion_date` from leading `x YYYY-MM-DD` when present.
3. Extract priority only from a leading token like `(A)` followed by whitespace.
4. Extract a leading calendar-valid ISO created date (`YYYY-MM-DD`) after completed/priority removal.
5. Extract whitespace tokens beginning with `@` into `contexts`.
6. Extract whitespace tokens beginning with `+` into `projects`.
7. Extract valid `due:YYYY-MM-DD` into `due_date`.
8. Extract valid completed-task `pri:A` original-priority tokens into `priority`; leave incomplete-task `pri:A` as a generic tag.
9. Extract other `key:value` tokens into `tags`.
10. Join remaining tokens with single spaces into `text`.
11. Preserve the stripped original line in `raw`.

Invalid due dates are preserved as ordinary tags, e.g. `due:not-a-date` becomes `tags["due"] = "not-a-date"`.

## JSON shape

Each item must remain editable plain JSON:

```json
{
  "raw": "(A) 2026-06-13 Call Bob @phone +Personal due:2026-06-14 tag:errand",
  "text": "Call Bob",
  "priority": "A",
  "created_date": "2026-06-13",
  "contexts": ["phone"],
  "projects": ["Personal"],
  "due_date": "2026-06-14",
  "tags": {"tag": "errand"},
  "completed": false,
  "completion_date": null
}
```

Keep field names stable unless the user approves a breaking change.

## Query API contract

Public API:

```python
from todoquery import TodoQuery, parse_lines, parse_text, parse_todo_line, Todo
```

Supported query flow:

```python
items = (
    TodoQuery.from_file("todos.txt")
    .filter(priority="A")
    .filter(projects__contains="Office")
    .sort("due_date", "priority")
    .to_list()
)
```

Filter support:

- Exact fields: `priority`, `created_date`, `due_date`, etc.
- Contains fields: `contexts__contains`, `projects__contains`, `tags__contains`, `text__contains`.
- Exact tag values: `tags__status="open"`.
- ISO string comparisons: `due_date__lt`, `due_date__lte`, `due_date__gt`, `due_date__gte`, same for `created_date` and `completion_date`.
- Missing values do not match comparisons.

Sort support:

- Ascending: `.sort("due_date")`
- Descending: `.sort("-priority")`
- Multi-field: `.sort("projects", "priority")`
- Missing values sort last.

## CLI contract

Console script comes from `pyproject.toml`:

```toml
[project.scripts]
todoquery = "todoquery.cli:main"
```

Examples:

```sh
uv run todoquery path/to/todos.txt
uv run todoquery path/to/todos.txt --filter priority=A --sort due_date
uv run todoquery path/to/todos.txt --filter completed=true --sort completion_date
uv run todoquery path/to/todos.txt --output todos.json
uv run todoquery path/to/todos.txt --sort=-priority
```

The CLI coerces `--filter completed=true` and `--filter completed=false` to booleans before applying exact-field filters.

For descending sort fields beginning with `-`, use `--sort=-field` so argparse does not interpret the field as an option.

## Change guidelines

- Prefer small functions and direct code over abstractions.
- Keep runtime dependencies at zero unless the user approves adding one.
- Preserve backward compatibility in JSON field names and public imports.
- When changing parser behavior, add tests in the most specific parser test file.
- When changing filtering/sorting, add tests in `tests/test_query.py`.
- When changing CLI behavior, add tests in `tests/test_cli.py`.
- Do not silently change parsing semantics; document them in `README.md` and `CONTEXT.md`.

## Known limitations

- The parser is token-based and whitespace-oriented. It does not currently support quoted multi-word tag values.
- Date comparison relies on ISO date strings after calendar validation.
- Duplicate generic tag keys use last-wins behavior.
- Editable JSON is an output format; there is no JSON-to-todo.txt writer yet.

## Before finishing any task

1. Run `uv run pytest -q`.
2. If CLI behavior changed, run a manual `uv run todoquery ...` smoke test.
3. Update README/CONTEXT/AGENTS if behavior or workflow changed.
4. Report exact commands and outputs.
