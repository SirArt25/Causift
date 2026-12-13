"""Demonstrate changed validation behavior after an entry-script edit."""


def main() -> int:
    """Validate a synthetic record against a minimum score."""
    record = {"score": 70}
    minimum_score = 60
    return int(record["score"] < minimum_score)


if __name__ == "__main__":
    raise SystemExit(main())
