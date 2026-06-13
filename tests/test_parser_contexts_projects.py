from todoquery.parser import parse_todo_line


def test_context_and_project_tokens_are_extracted_removed_and_ordered():
    todo = parse_todo_line("Call Bob @phone +Personal @urgent +Work now")

    assert todo.contexts == ["phone", "urgent"]
    assert todo.projects == ["Personal", "Work"]
    assert todo.text == "Call Bob now"


def test_context_project_extraction_combines_with_priority_and_created_date():
    todo = parse_todo_line("(A) 2026-06-13 Call Bob @phone +Personal")

    assert todo.priority == "A"
    assert todo.created_date == "2026-06-13"
    assert todo.contexts == ["phone"]
    assert todo.projects == ["Personal"]
    assert todo.text == "Call Bob"
