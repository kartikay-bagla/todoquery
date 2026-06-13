import json

from todoquery.query import TodoQuery

TODO_TEXT = """
(A) 2026-06-13 Call Bob @phone +Personal due:2026-06-14 tag:errand
(B) 2026-06-12 Write report @work +Job due:2026-06-20 status:open
x 2026-06-13 2026-06-12 pri:A Return library books +Errands @town due:2026-06-13
Read book +Personal status:open
No metadata
"""


def test_from_text_to_list_and_to_json_return_editable_dicts():
    query = TodoQuery.from_text(TODO_TEXT)

    items = query.to_list()
    assert len(items) == 5
    assert items[0]["text"] == "Call Bob"
    assert json.loads(query.to_json(indent=2)) == items


def test_from_file_reads_todo_file(tmp_path):
    path = tmp_path / "todos.txt"
    path.write_text(TODO_TEXT)

    assert TodoQuery.from_file(path).to_list()[1]["text"] == "Write report"


def test_filter_supports_exact_fields_contains_and_tags():
    query = TodoQuery.from_text(TODO_TEXT)

    assert [t["text"] for t in query.filter(priority="A").to_list()] == [
        "Call Bob",
        "Return library books",
    ]
    assert [t["text"] for t in query.filter(contexts__contains="work").to_list()] == ["Write report"]
    assert [t["text"] for t in query.filter(projects__contains="Personal").to_list()] == [
        "Call Bob",
        "Read book",
    ]
    assert [t["text"] for t in query.filter(tags__contains="tag").to_list()] == ["Call Bob"]
    assert [t["text"] for t in query.filter(tags__status="open").to_list()] == ["Write report", "Read book"]
    assert [t["text"] for t in query.filter(text__contains="Read").to_list()] == ["Read book"]


def test_filter_supports_iso_date_comparisons_with_missing_values_not_matching():
    query = TodoQuery.from_text(TODO_TEXT)

    assert [t["text"] for t in query.filter(due_date__lt="2026-06-18").to_list()] == [
        "Call Bob",
        "Return library books",
    ]
    assert [t["text"] for t in query.filter(created_date__gte="2026-06-13").to_list()] == ["Call Bob"]


def test_filter_returns_new_query_without_mutating_original():
    query = TodoQuery.from_text(TODO_TEXT)

    filtered = query.filter(priority="A")

    assert len(filtered.to_list()) == 2
    assert len(query.to_list()) == 5


def test_filter_supports_completed_fields_and_completion_date_comparisons():
    query = TodoQuery.from_text(TODO_TEXT)

    assert [t["text"] for t in query.filter(completed=True).to_list()] == ["Return library books"]
    assert [t["text"] for t in query.filter(completion_date__gte="2026-06-13").to_list()] == [
        "Return library books"
    ]


def test_sort_supports_ascending_descending_and_multiple_fields_missing_last():
    query = TodoQuery.from_text(TODO_TEXT)

    assert [t["text"] for t in query.sort("due_date").to_list()] == [
        "Return library books",
        "Call Bob",
        "Write report",
        "Read book",
        "No metadata",
    ]
    assert [t["text"] for t in query.sort("-priority").to_list()] == [
        "Write report",
        "Call Bob",
        "Return library books",
        "Read book",
        "No metadata",
    ]
    assert [t["text"] for t in query.sort("projects", "priority").to_list()] == [
        "Return library books",
        "Write report",
        "Call Bob",
        "Read book",
        "No metadata",
    ]
