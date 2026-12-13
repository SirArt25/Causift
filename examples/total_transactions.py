"""Sum a synthetic batch, deliberately counting every delivery of a transaction."""

import json
import sys
from pathlib import Path


def main() -> None:
    """Write the batch total for the demo to check independently."""
    transactions = json.loads(Path(sys.argv[1]).read_bytes())
    total = sum(row["amount"] for row in transactions)
    with Path(sys.argv[2]).open("x", encoding="utf-8") as report:
        report.write(str(total))


if __name__ == "__main__":
    main()
