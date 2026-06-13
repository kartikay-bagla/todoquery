from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

from .models import Todo
from .parser import parse_text


class TodoQuery:
    def __init__(self, todos: Iterable[Todo]):
        self._todos = list(todos)

    @classmethod
    def from_text(cls, text: str) -> "TodoQuery":
        return cls(parse_text(text))

    @classmethod
    def from_file(cls, path: str | Path) -> "TodoQuery":
        return cls.from_text(Path(path).read_text())

    def filter(self, **criteria: Any) -> "TodoQuery":
        return TodoQuery(todo for todo in self._todos if _matches(todo, criteria))

    def sort(self, *fields: str) -> "TodoQuery":
        todos = list(self._todos)
        for field in reversed(fields):
            descending = field.startswith("-")
            name = field[1:] if descending else field
            todos.sort(key=lambda todo: _sort_key(todo, name, descending))
        return TodoQuery(todos)

    def to_list(self) -> list[dict[str, object]]:
        return [todo.to_dict() for todo in self._todos]

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_list(), indent=indent)


def _field_value(todo: Todo, field: str) -> Any:
    return getattr(todo, field)


def _matches(todo: Todo, criteria: dict[str, Any]) -> bool:
    for key, expected in criteria.items():
        if key == "contexts__contains":
            if expected not in todo.contexts:
                return False
        elif key == "projects__contains":
            if expected not in todo.projects:
                return False
        elif key == "tags__contains":
            if expected not in todo.tags:
                return False
        elif key.startswith("tags__"):
            tag_key = key.split("__", 1)[1]
            if todo.tags.get(tag_key) != expected:
                return False
        elif key == "text__contains":
            if expected not in todo.text:
                return False
        elif "__" in key:
            field, op = key.split("__", 1)
            value = _field_value(todo, field)
            if value is None:
                return False
            if op == "lt" and not (value < expected):
                return False
            if op == "lte" and not (value <= expected):
                return False
            if op == "gt" and not (value > expected):
                return False
            if op == "gte" and not (value >= expected):
                return False
        else:
            if _field_value(todo, key) != expected:
                return False
    return True


def _sort_key(todo: Todo, field: str, descending: bool) -> tuple[int, Any]:
    value = _field_value(todo, field)
    missing = value is None or value == [] or value == {}
    if missing:
        return (1, None)
    if isinstance(value, list):
        value = tuple(value)
    if descending and isinstance(value, str):
        value = "".join(chr(0x10FFFF - ord(ch)) for ch in value)
    elif descending and isinstance(value, tuple):
        value = tuple("".join(chr(0x10FFFF - ord(ch)) for ch in item) for item in value)
    return (0, value)
