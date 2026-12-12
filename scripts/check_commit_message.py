"""Apply Causift's commit subject rules on top of conventional-pre-commit."""

import argparse
from pathlib import Path

from conventional_pre_commit.format import ConventionalCommit


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("message_file", type=Path, help="UTF-8 file containing the message")
    args = parser.parse_args()

    message = args.message_file.read_text(encoding="utf-8")
    commit = ConventionalCommit(message)
    match = commit.match()

    if match and commit.is_valid() and match["type"].islower() and match["subject"].strip():
        return 0

    parser.exit(
        1,
        "Use a Conventional Commit subject with a lowercase type and a description.\n"
        "Example: fix(cli): report invalid options\n",
    )


if __name__ == "__main__":
    raise SystemExit(main())
