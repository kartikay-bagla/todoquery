import json

from todoquery.cli import main


def test_cli_prints_json_to_stdout(tmp_path, capsys):
    todo_file = tmp_path / "todos.txt"
    todo_file.write_text("(A) Call Bob @phone\n")

    exit_code = main([str(todo_file)])

    assert exit_code == 0
    output = json.loads(capsys.readouterr().out)
    assert output[0]["priority"] == "A"
    assert output[0]["contexts"] == ["phone"]


def test_cli_applies_repeatable_filters_and_sorts(tmp_path, capsys):
    todo_file = tmp_path / "todos.txt"
    todo_file.write_text("(B) Beta due:2026-06-20\n(A) Alpha due:2026-06-14\n(A) Later due:2026-06-30\n")

    exit_code = main([str(todo_file), "--filter", "priority=A", "--sort", "due_date"])

    assert exit_code == 0
    output = json.loads(capsys.readouterr().out)
    assert [item["text"] for item in output] == ["Alpha", "Later"]


def test_cli_writes_json_to_output_file(tmp_path, capsys):
    todo_file = tmp_path / "todos.txt"
    output_file = tmp_path / "todos.json"
    todo_file.write_text("Call Bob tag:errand\n")

    exit_code = main([str(todo_file), "--output", str(output_file)])

    assert exit_code == 0
    assert capsys.readouterr().out == ""
    assert json.loads(output_file.read_text())[0]["tags"] == {"tag": "errand"}


def test_cli_parses_filter_values_for_tag_keys_and_comparisons(tmp_path, capsys):
    todo_file = tmp_path / "todos.txt"
    todo_file.write_text("Call Bob tag:errand due:2026-06-14\nBuy milk tag:shop due:2026-06-20\n")

    exit_code = main([str(todo_file), "--filter", "tags__tag=errand", "--filter", "due_date__lte=2026-06-14"])

    assert exit_code == 0
    output = json.loads(capsys.readouterr().out)
    assert [item["text"] for item in output] == ["Call Bob"]


def test_cli_can_filter_completed_tasks(tmp_path, capsys):
    todo_file = tmp_path / "todos.txt"
    todo_file.write_text(
        "x 2026-06-13 2026-06-12 pri:A Return library books +Errands @town due:2026-06-13\n"
        "(A) 2026-06-13 Call Bob\n"
    )

    exit_code = main([str(todo_file), "--filter", "completed=true", "--sort", "completion_date"])

    assert exit_code == 0
    output = json.loads(capsys.readouterr().out)
    assert [item["text"] for item in output] == ["Return library books"]
    assert output[0]["completed"] is True
    assert output[0]["completion_date"] == "2026-06-13"
