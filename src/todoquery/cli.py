from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from .query import TodoQuery


def _parse_filter(value: str) -> tuple[str, str]:
    if "=" not in value:
        raise argparse.ArgumentTypeError("filters must be KEY=VALUE")
    key, filter_value = value.split("=", 1)
    if not key:
        raise argparse.ArgumentTypeError("filter key must not be empty")
    return key, filter_value


def _coerce_filter_value(key: str, value: str) -> object:
    if key == "completed" and value.lower() in {"true", "false"}:
        return value.lower() == "true"
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Parse todo.txt-like files as editable JSON")
    parser.add_argument("path", help="Path to todo text file")
    parser.add_argument("--filter", action="append", default=[], type=_parse_filter, metavar="KEY=VALUE")
    parser.add_argument("--sort", action="append", default=[], metavar="FIELD")
    parser.add_argument("--output", help="Write JSON to this file instead of stdout")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    query = TodoQuery.from_file(args.path)

    criteria = {key: _coerce_filter_value(key, value) for key, value in args.filter}
    if criteria:
        query = query.filter(**criteria)
    if args.sort:
        query = query.sort(*args.sort)

    output = query.to_json(indent=2) + "\n"
    if args.output:
        Path(args.output).write_text(output)
    else:
        print(output, end="")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
