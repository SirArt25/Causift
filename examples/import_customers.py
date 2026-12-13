"""Validate synthetic customers and write a separate report for the demo."""

import json
import os
import sys
from pathlib import Path


def validate(rows: list[dict[str, str]], strict: bool) -> str:
    """Check for missing and duplicate IDs when strict validation is enabled."""
    ids = [row.get("id", "") for row in rows]
    if strict and "" in ids:
        return "missing ID"
    if strict and len(set(ids)) != len(ids):
        return "duplicate ID"
    return "accepted"


def main() -> int:
    """Read the input batch and report why the importer accepted or rejected it."""
    rows = json.loads(Path(sys.argv[1]).read_bytes())
    result = validate(rows, os.environ["CAUSIFT_EXAMPLE_STRICT"] == "1")
    with Path(sys.argv[2]).open("x", encoding="utf-8") as report:
        report.write(result)
    return int(result != "accepted")


if __name__ == "__main__":
    raise SystemExit(main())
