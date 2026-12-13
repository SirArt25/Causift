"""Command-line entry point for Causift."""

import argparse
from collections.abc import Sequence
from pathlib import Path
from typing import NoReturn

from causift import __version__
from causift.evidence import FLAG_NAME, Evidence, EvidenceError, differences, load
from causift.record import record


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        # argparse interpolates arbitrary rejected arguments into its diagnostics.
        if message.startswith("argument --flag:"):
            super().error("expected --flag NAME=0 or NAME=1")
        if message.startswith("argument --timeout:"):
            super().error("--timeout must be between 1 and 86400 seconds")
        super().error("invalid arguments, see --help")


def _flag(value: str) -> tuple[str, bool]:
    name, _, raw = value.partition("=")
    if not FLAG_NAME.fullmatch(name) or raw not in {"0", "1"}:
        raise argparse.ArgumentTypeError("expected an uppercase flag NAME=0 or NAME=1")
    return name, raw == "1"


def _read(path: Path, label: str) -> Evidence:
    try:
        return load(path)
    except EvidenceError as exc:
        raise EvidenceError(f"{label}: {exc}") from exc


def main(argv: Sequence[str] | None = None) -> int:
    """Parse CLI arguments and return the process exit status."""
    parser = _Parser(
        prog="causift",
        description="Execution Difference Debugger. Find what changed. Understand why.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command")
    capture = commands.add_parser(
        "record",
        help="run a Python script and save local evidence",
        description="Run a trusted Python script with Causift's interpreter and discard its output.",
        allow_abbrev=False,
    )
    capture.add_argument("-o", "--output", required=True, type=Path, help="new local JSON file")
    capture.add_argument(
        "--flag",
        action="append",
        type=_flag,
        metavar="NAME=0|1",
        default=[],
        help="set and record one non-sensitive boolean environment variable",
    )
    capture.add_argument(
        "--timeout",
        type=int,
        default=30,
        metavar="SECONDS",
        help="time limit for the script, 1–86400 seconds (default 30)",
    )
    capture.add_argument(
        "--fingerprint-script",
        action="store_true",
        help="record SHA-256 of matching entry-script reads before and after execution, outside the child timeout. This can identify known source. Place before SCRIPT.",
    )
    capture.add_argument("script", type=Path, help="Python script to run")
    capture.add_argument("arguments", nargs=argparse.REMAINDER, help="arguments for the script")

    compare = commands.add_parser(
        "diff",
        help="compare two local evidence files",
        description="Exit 0 for equal evidence, 1 for differences including availability, or 2 on error.",
    )
    compare.add_argument("before", type=Path)
    compare.add_argument("after", type=Path)

    args = parser.parse_args(argv)
    try:
        if args.command == "record":
            if len(args.flag) > 1:
                argparse.ArgumentParser.error(capture, "select at most one --flag")
            if not 1 <= args.timeout <= 86400:
                argparse.ArgumentParser.error(
                    capture, "--timeout must be between 1 and 86400 seconds"
                )
            result = record(
                args.output,
                args.script,
                args.arguments,
                dict(args.flag),
                args.timeout,
                fingerprint_script=args.fingerprint_script,
            )
            print(f"Recorded exit code {result.exit_code} with Python {result.python_version}.")
            return 0
        if args.command == "diff":
            changes = differences(_read(args.before, "before"), _read(args.after, "after"))
            if changes:
                print(*changes, sep="\n")
                return 1
            print("No differences in recorded evidence.")
            return 0
    except EvidenceError as exc:
        argparse.ArgumentParser.error(parser, str(exc))
    parser.print_help()
    return 0
