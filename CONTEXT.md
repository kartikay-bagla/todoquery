# todoquery Context

This context file is optimized for future agents. Read it before editing the repository.

## Project summary

todoquery is a small Python 3.11+ library and CLI that parses todo.txt-like files into editable JSON, then lets callers filter and sort the parsed todos with a chainable API.

The original user request was to build it with uv and strict test-driven development, in this implementation order:

1. Get the correct line items.
2. Extract priority.
3. Extract created date.
4. Extract `@context` and `+projects`.
5. Extract due date.
6. Extract any other tags.
7. Add filters and sorting, ORM-style.
8. Output editable JSON.

The implementation is complete and tested.

## Location

Repository root:

```text
/home/raspi/todoquery
```

Primary files:

```text
pyproject.toml
README.md
AGENTS.md
CONTEXT.md
TDD_LOG.md
sample.txt
src/todoquery/__init__.py
src/todoquery/models.py
src/todoquery/parser.py
src/todoquery/query.py
src/todoquery/cli.py
tests/test_parser_lines.py
tests/test_parser_priority.py
tests/test_parser_created_date.py
tests/test_parser_contexts_projects.py
tests/test_parser_due_tags.py
tests/test_parser_completed.py
tests/test_query.py
tests/test_cli.py
```

## Environment

- Managed with `uv`.
- Runtime dependencies: none.
- Dev dependency: `pytest`.
- Python: `>=3.11`.
- Package uses a `src/` layout.
- Console script: `todoquery`.

## Validation status at creation of this file

The test suite passed with:

```sh
cd /home/raspi/todoquery
uv run pytest -q
```

Observed output:

```text
23 passed in 0.13s
```

CLI smoke test passed with:

```sh
uv run todoquery sample.txt --filter priority=A --sort due_date
```

The output was valid editable JSON containing the expected `Call Bob` item.

## Public API

Imports exposed by `src/todoquery/__init__.py`:

```python
from todoquery import Todo
from todoquery import TodoQuery
from todoquery import parse_lines
from todoquery import parse_text
from todoquery import parse_todo_line
```

Common use:

```python
from todoquery import TodoQuery

json_text = (
    TodoQuery.from_file("todos.txt")
    .filter(priority="A")
    .filter(projects__contains="Office")
    .sort("due_date")
    .to_json(indent=2)
)
```

## Data model

`Todo` is a dataclass with these fields:

```python
raw: str
text: str
priority: str | None
created_date: str | None
contexts: list[str]
projects: list[str]
due_date: str | None
tags: dict[str, str]
completed: bool
completion_date: str | None
```

`Todo.to_dict()` returns this JSON-compatible shape:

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

## Parser behavior

Implemented in `src/todoquery/parser.py`.

### Line filtering

`parse_lines(text)`:

- Splits input with `splitlines()`.
- Strips each line.
- Ignores empty/whitespace-only lines.
- Ignores comment lines where the stripped line starts with `#`.
- Returns stripped valid lines in original order.

### Todo-line parsing

`parse_todo_line(line)`:

1. Stores `raw = line.strip()`.
2. Extracts completed status and `completion_date` from a leading `x YYYY-MM-DD` when the date is calendar-valid ISO.
3. Extracts leading priority only if it matches `^\(([A-Z])\)\s+`.
4. Extracts leading created date only after completed/priority removal and only if it is calendar-valid ISO `YYYY-MM-DD`.
5. Splits remaining text on whitespace.
6. Extracts `@name` tokens into `contexts`.
7. Extracts `+name` tokens into `projects`.
8. Extracts valid `due:YYYY-MM-DD` into `due_date`.
9. Extracts valid `pri:A` original-priority tokens into `priority` only for completed tasks.
10. Extracts other `key:value` tokens into `tags`.
11. For incomplete tasks, preserves `pri:A` as `tags["pri"] = "A"`.
12. For invalid due dates, preserves them as `tags["due"] = value`.
13. Duplicate generic tags are last-wins.
14. Remaining tokens become `text`, joined by single spaces.

Observed completed-task example from `/home/raspi/obsidian-vaults/Obsidian Vault/00 - TODO.md`:

```text
x 2026-06-13 2026-06-12 pri:A Return library books +Errands @town due:2026-06-13
```

This parses as completed with `completion_date="2026-06-13"`, `created_date="2026-06-12"`, `priority="A"`, project `Errands`, context `town`, and due date `2026-06-13`.

## Query behavior

Implemented in `src/todoquery/query.py`.

`TodoQuery` wraps a list of `Todo` objects and returns new query objects for filters/sorts. It should not mutate the original query.

Constructors:

```python
TodoQuery.from_text(text)
TodoQuery.from_file(path)
```

Outputs:

```python
query.to_list()        # list[dict]
query.to_json(indent=2) # str
```

Filters:

```python
query.filter(priority="A")
query.filter(contexts__contains="phone")
query.filter(projects__contains="Personal")
query.filter(tags__contains="status")
query.filter(tags__status="open")
query.filter(text__contains="Bob")
query.filter(completed=True)
query.filter(due_date__lt="2026-06-20")
query.filter(created_date__gte="2026-06-13")
query.filter(completion_date__gte="2026-06-13")
```

Comparisons are lexicographic on validated ISO date strings. Missing values fail comparisons.

Sorting:

```python
query.sort("due_date")
query.sort("completion_date")
query.sort("-priority")
query.sort("projects", "priority")
```

Missing values sort last.

## CLI behavior

Implemented in `src/todoquery/cli.py` with argparse.

Examples:

```sh
uv run todoquery path/to/todos.txt
uv run todoquery path/to/todos.txt --filter priority=A
uv run todoquery path/to/todos.txt --filter completed=true --sort completion_date
uv run todoquery path/to/todos.txt --filter projects__contains=Office --sort due_date
uv run todoquery path/to/todos.txt --output todos.json
uv run todoquery path/to/todos.txt --sort=-priority
```

Filters are supplied as repeated `--filter KEY=VALUE` flags. Multiple filters are combined into one dict before applying. CLI `completed=true` and `completed=false` are coerced to booleans; other filter values remain strings.

## Tests as executable spec

Tests are divided by development sequence:

- `test_parser_lines.py`: blank/comment line ignoring and valid line preservation.
- `test_parser_priority.py`: leading priority extraction only.
- `test_parser_created_date.py`: calendar-valid leading created date extraction.
- `test_parser_contexts_projects.py`: `@context` and `+project` extraction.
- `test_parser_due_tags.py`: due date and generic tag extraction.
- `test_parser_completed.py`: completed-task status, completion date, completed-task `pri:A` priority promotion, and incomplete-task `pri:A` tag preservation.
- `test_query.py`: query API, filters, sorting, JSON output.
- `test_cli.py`: argparse CLI behavior and file/stdout output.

If behavior is unclear, read the tests first. They are the most precise contract.

## Installation into another project

Standard local install:

```sh
cd /path/to/other/project
uv add /home/raspi/todoquery
```

Editable install:

```sh
cd /path/to/other/project
uv add --editable /home/raspi/todoquery
```

After install:

```sh
uv run todoquery todos.txt --filter priority=A --sort due_date
```

## Project constraints

- Keep the library simple.
- Keep JSON editable and stable.
- Avoid runtime dependencies unless the user explicitly approves.
- Keep parsing deterministic and easy to test.
- Prefer tests over clever code.
- Preserve the TDD workflow for future changes.

## Known limitations / future work

Potential future enhancements, not currently implemented:

- JSON-to-todo.txt writer.
- Quoted multi-word tag values.
- More expressive query predicates.
- Case-insensitive text search.
- Structured error reporting for unsupported filters/sorts.
- PyPI packaging/release automation.

Do not implement these unless requested.
