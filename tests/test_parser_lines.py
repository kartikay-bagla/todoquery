from todoquery.parser import parse_lines, parse_text


def test_parse_lines_ignores_blank_whitespace_and_comments_preserving_order():
    text = "\n  \n# comment\n  # indented comment\n first task \nsecond task\n"

    assert parse_lines(text) == ["first task", "second task"]


def test_parse_text_returns_todos_for_valid_lines_only():
    todos = parse_text("# no\nBuy milk\n\nCall Bob\n")

    assert [todo.raw for todo in todos] == ["Buy milk", "Call Bob"]
