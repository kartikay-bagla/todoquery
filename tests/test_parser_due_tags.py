from todoquery.parser import parse_todo_line


def test_valid_due_date_extracted_as_due_date_and_removed():
    todo = parse_todo_line("Call Bob due:2026-06-14")

    assert todo.due_date == "2026-06-14"
    assert todo.tags == {}
    assert todo.text == "Call Bob"


def test_invalid_due_date_is_preserved_as_due_tag():
    todo = parse_todo_line("Call Bob due:bad")

    assert todo.due_date is None
    assert todo.tags == {"due": "bad"}
    assert todo.text == "Call Bob"


def test_key_value_tags_are_extracted_removed_and_duplicate_key_last_wins():
    todo = parse_todo_line("Call Bob tag:first location:town tag:errand")

    assert todo.tags == {"tag": "errand", "location": "town"}
    assert todo.text == "Call Bob"


def test_full_expected_json_shape_from_prompt():
    todo = parse_todo_line("(A) 2026-06-13 Call Bob @phone +Personal due:2026-06-14 tag:errand")

    assert todo.to_dict() == {
        "raw": "(A) 2026-06-13 Call Bob @phone +Personal due:2026-06-14 tag:errand",
        "text": "Call Bob",
        "priority": "A",
        "created_date": "2026-06-13",
        "contexts": ["phone"],
        "projects": ["Personal"],
        "due_date": "2026-06-14",
        "tags": {"tag": "errand"},
        "completed": False,
        "completion_date": None,
    }
