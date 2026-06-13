from __future__ import annotations

from datetime import date
import re

from .models import Todo


def parse_lines(text: str) -> list[str]:
    lines: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        lines.append(stripped)
    return lines


def _is_valid_iso_date(value: str) -> bool:
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", value))


def parse_todo_line(line: str) -> Todo:
    raw = line.strip()
    text = raw
    priority = None
    created_date = None
    completed = False
    completion_date = None

    match = re.match(r"^x\s+(\d{4}-\d{2}-\d{2})\s+(.+)$", text)
    if match and _is_valid_iso_date(match.group(1)):
        completed = True
        completion_date = match.group(1)
        text = match.group(2)

    match = re.match(r"^\(([A-Z])\)\s+(.+)$", text)
    if match:
        priority = match.group(1)
        text = match.group(2)

    match = re.match(r"^(\d{4}-\d{2}-\d{2})\s+(.+)$", text)
    if match and _is_valid_iso_date(match.group(1)):
        created_date = match.group(1)
        text = match.group(2)

    due_date = None
    tags: dict[str, str] = {}
    contexts: list[str] = []
    projects: list[str] = []
    kept_tokens: list[str] = []
    for token in text.split():
        if token.startswith("@") and len(token) > 1:
            contexts.append(token[1:])
        elif token.startswith("+") and len(token) > 1:
            projects.append(token[1:])
        elif ":" in token and not token.startswith(":"):
            key, value = token.split(":", 1)
            if key == "due" and _is_valid_iso_date(value):
                due_date = value
            elif completed and key == "pri" and re.fullmatch(r"[A-Z]", value):
                priority = value
            else:
                tags[key] = value
        else:
            kept_tokens.append(token)
    text = " ".join(kept_tokens)

    return Todo(
        raw=raw,
        text=text,
        priority=priority,
        created_date=created_date,
        contexts=contexts,
        projects=projects,
        due_date=due_date,
        tags=tags,
        completed=completed,
        completion_date=completion_date,
    )


def parse_text(text: str) -> list[Todo]:
    return [parse_todo_line(line) for line in parse_lines(text)]
