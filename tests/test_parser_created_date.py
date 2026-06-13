from todoquery.parser import parse_todo_line


def test_calendar_valid_created_date_after_priority_extracted_and_removed():
    todo = parse_todo_line("(B) 2026-06-13 Call Bob")

    assert todo.priority == "B"
    assert todo.created_date == "2026-06-13"
    assert todo.text == "Call Bob"


def test_created_date_without_priority_is_extracted():
    todo = parse_todo_line("2026-06-13 Call Bob")

    assert todo.created_date == "2026-06-13"
    assert todo.text == "Call Bob"


def test_malformed_or_impossible_created_dates_remain_text():
    for line in ["2026-99-13 Call Bob", "2026-02-30 Call Bob", "20260613 Call Bob"]:
        todo = parse_todo_line(line)
        assert todo.created_date is None
        assert todo.text == line
