"""Command-line entry point for Causift."""

import argparse
from collections.abc import Sequence

from causift import __version__


def main(argv: Sequence[str] | None = None) -> int:
    """Parse CLI arguments and return the process exit status."""
    parser = argparse.ArgumentParser(
        prog="causift",
        description="Execution Difference Debugger. Find what changed. Understand why.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.parse_args(argv)
    parser.print_help()
    return 0
