from todoquery.parser import parse_todo_line


def test_priority_at_start_uppercase_single_letter_followed_by_space_extracted():
    todo = parse_todo_line("(A) Call Bob")

    assert todo.priority == "A"
    assert todo.text == "Call Bob"


def test_malformed_priorities_remain_in_text():
    lines = ["(AA) Call Bob", "(a) Call Bob", "Call (A) Bob", "(A)Call Bob"]

    assert [(parse_todo_line(line).priority, parse_todo_line(line).text) for line in lines] == [
        (None, "(AA) Call Bob"),
        (None, "(a) Call Bob"),
        (None, "Call (A) Bob"),
        (None, "(A)Call Bob"),
    ]
