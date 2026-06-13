from todoquery.parser import parse_todo_line


COMPLETED_EXAMPLE = "x 2026-06-13 2026-06-12 pri:A Return library books +Errands @town due:2026-06-13"


def test_completed_task_extracts_completion_created_original_priority_and_metadata():
    todo = parse_todo_line(COMPLETED_EXAMPLE)

    assert todo.completed is True
    assert todo.completion_date == "2026-06-13"
    assert todo.created_date == "2026-06-12"
    assert todo.priority == "A"
    assert todo.text == "Return library books"
    assert todo.projects == ["Errands"]
    assert todo.contexts == ["town"]
    assert todo.due_date == "2026-06-13"
    assert todo.tags == {}


def test_incomplete_task_keeps_completed_fields_false_and_none():
    todo = parse_todo_line("(A) 2026-06-13 Call Bob")

    assert todo.completed is False
    assert todo.completion_date is None


def test_malformed_completed_prefix_remains_text():
    todo = parse_todo_line("x 2026-02-30 Call Bob")

    assert todo.completed is False
    assert todo.completion_date is None
    assert todo.text == "x 2026-02-30 Call Bob"


def test_pri_tag_on_incomplete_task_remains_generic_tag_for_backwards_compatibility():
    todo = parse_todo_line("Call Bob pri:A")

    assert todo.completed is False
    assert todo.priority is None
    assert todo.tags == {"pri": "A"}
    assert todo.text == "Call Bob"
