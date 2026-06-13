from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Todo:
    raw: str
    text: str
    priority: str | None = None
    created_date: str | None = None
    contexts: list[str] = field(default_factory=list)
    projects: list[str] = field(default_factory=list)
    due_date: str | None = None
    tags: dict[str, str] = field(default_factory=dict)
    completed: bool = False
    completion_date: str | None = None

    def to_dict(self) -> dict[str, object]:
        return {
            "raw": self.raw,
            "text": self.text,
            "priority": self.priority,
            "created_date": self.created_date,
            "contexts": self.contexts,
            "projects": self.projects,
            "due_date": self.due_date,
            "tags": self.tags,
            "completed": self.completed,
            "completion_date": self.completion_date,
        }
