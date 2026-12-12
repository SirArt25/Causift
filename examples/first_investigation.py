"""Demonstrate an execution difference caused by one synthetic setting."""

import os
import sys


def main() -> int:
    """Validate the same sample record under either example setting."""
    require_label = os.environ.get("CAUSIFT_EXAMPLE_REQUIRE_LABEL", "0")
    if require_label not in {"0", "1"}:
        print("CAUSIFT_EXAMPLE_REQUIRE_LABEL must be 0 or 1", file=sys.stderr)
        return 2

    record = {"name": "sample"}
    if require_label == "1" and "label" not in record:
        print("record rejected because a label is required", file=sys.stderr)
        return 1

    print("record accepted")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
