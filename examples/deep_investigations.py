"""Run three controlled investigations with the local Causift CLI."""

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NoReturn, TypedDict

from causift.evidence import EvidenceError, load

EXAMPLES = Path(__file__).resolve().parent
CASES = ("misleading", "interaction", "silent")
FLAG = "CAUSIFT_EXAMPLE_STRICT"


class InvestigationError(Exception):
    """A check failed, so the example cannot support its diagnosis."""


@dataclass
class Investigation:
    """Keep the script path, input path and working directory fixed across runs."""

    directory: Path
    command: list[str]

    def cli(self, *args: str, status: int = 0) -> str:
        result = subprocess.run(
            [*self.command, *args], cwd=self.directory, capture_output=True, text=True, timeout=40
        )
        if result.returncode != status or result.stderr:
            raise InvestigationError(f"Unexpected result from causift {args[0]}.")
        return result.stdout

    def record(
        self, name: str, source: str, rows: object, strict: bool | None = None
    ) -> tuple[int, str]:
        """Return the recorded exit code and the sample program's separate report."""
        (self.directory / "app.py").write_text(source, encoding="utf-8")
        (self.directory / "input.json").write_text(json.dumps(rows), encoding="utf-8")
        output = f"{name}.causift.json"
        flag = [] if strict is None else ["--flag", f"{FLAG}={int(strict)}"]
        self.cli(
            "record",
            "-o",
            output,
            "--fingerprint-script",
            *flag,
            "app.py",
            "input.json",
            "result.txt",
        )
        evidence = load(self.directory / output)
        expected_flags = {} if strict is None else {FLAG: strict}
        if evidence.script_sha256 is None or evidence.flags != expected_flags:
            raise InvestigationError(f"Unexpected evidence for {name}.")
        report = self.directory / "result.txt"
        if not report.is_file():
            raise InvestigationError(f"The {name} run produced no report.")
        result = report.read_text(encoding="utf-8")
        report.unlink()
        return evidence.exit_code, result

    def show_diff(self, *, changed: bool) -> None:
        diff = self.cli("diff", "before.causift.json", "after.causift.json", status=int(changed))
        expected = (
            f"exit_code: 0 -> 1\nflags.{FLAG}: false -> true\nscript.sha256: changed\n"
            if changed
            else "No differences in recorded evidence.\n"
        )
        if diff != expected:
            raise InvestigationError("Unexpected Causift comparison.")
        print("Causift diff (before -> after)")
        print(diff)


def investigate_import(demo: Investigation, case: str) -> None:
    """Cross two script versions with both flag values, then repair the input."""
    original = (EXAMPLES / "import_customers.py").read_text(encoding="utf-8")
    if case == "misleading":
        second = {"name": "Bob"}
        old, new = "set(ids)", "frozenset(ids)"
        rejection = "missing ID"
    else:
        second = {"name": "Bob", "id": "abc123"}
        old, new = 'row.get("id", "")', 'row.get("id", "").lower()'
        rejection = "duplicate ID"
    if original.count(old) != 1:
        raise InvestigationError("Could not isolate the example edit.")
    edited = original.replace(old, new)
    batch = [{"name": "Alice", "id": "ABC123"}, second]
    repaired = [batch[0], {**second, "id": "DEF456"}]

    print(f"[{case}] Why did the customer import start failing?")
    print(f"Input IDs   Alice = ABC123, Bob = {second.get('id', '<missing>')}")
    print(f"Edit        {old} -> {new}\n")
    runs = [
        ("before", original, False, batch),
        ("after", edited, True, batch),
        ("edit only", edited, False, batch),
        ("strict only", original, True, batch),
        ("repaired", edited, True, repaired),
    ]
    results = []
    rejected = set()
    for name, source, strict, rows in runs:
        code, report = demo.record(name, source, rows, strict)
        if (code, report) == (1, rejection):
            rejected.add(name)
        elif (code, report) != (0, "accepted"):
            raise InvestigationError(f"Unexpected import result for {name}.")
        version = "original" if source == original else "edited"
        setting = "on" if strict else "off"
        results.append(f"{name:<14}{version:<11}{setting:<9}{code:<7}{report}")

    demo.show_diff(changed=True)
    print("Run           Script     Strict   Exit   Importer report")
    print(*results, sep="\n")
    print("\nFor the repair check, we kept both changes and set Bob's ID to DEF456.")
    if rejected == {"after", "strict only"} and rejection == "missing ID":
        print("Strict validation rejects the missing ID with either script.")
        print("Supply the missing ID. The set refactor can stay.")
    elif rejected == {"after"} and rejection == "duplicate ID":
        print("Neither change alone fails. Lowercasing turns both IDs into abc123,")
        print("and strict validation rejects the collision.")
        print("Resolve conflicting IDs before normalizing them, or preserve case.")
    else:
        raise InvestigationError("The control runs do not support the expected explanation.")


class Transaction(TypedDict):
    id: str
    amount: int


def investigate_total(demo: Investigation) -> None:
    """Compare the sample's totals with one amount per unique transaction ID."""
    source = (EXAMPLES / "total_transactions.py").read_text(encoding="utf-8")
    batch: list[Transaction] = [
        {"id": "T1", "amount": 100},
        {"id": "T2", "amount": 200},
        {"id": "T3", "amount": 300},
    ]
    retry = batch[1]
    retried = [*batch, retry]
    expected = sum({row["id"]: row["amount"] for row in retried}.values())
    print("[silent] Why did the total increase after a retry?\n")
    before = demo.record("before", source, batch)
    after = demo.record("after", source, retried)
    control = demo.record("control", source, batch)
    if (
        before != (0, str(expected))
        or after != (0, str(expected + retry["amount"]))
        or control != before
    ):
        raise InvestigationError("Unexpected transaction result.")

    demo.show_diff(changed=False)
    print(f"Independent check against one amount per transaction ID (expected {expected})")
    print("Run           Exit   Reported total   Deliveries")
    for name, (code, total), rows in [
        ("before", before, batch),
        ("after", after, retried),
        ("control", control, batch),
    ]:
        deliveries = ", ".join(f"{row['id']} ({row['amount']})" for row in rows)
        print(f"{name:<14}{code:<7}{total:<17}{deliveries}")
    print(f"\nThe script counts {retry['id']} twice. Removing the retry restores the total.")
    print("Count each transaction ID once. Causift does not record inputs or totals.")


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        # Keep rejected arguments out of diagnostics, as the Causift CLI does.
        super().error("invalid arguments, see --help")


def main() -> int:
    parser = _Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--case", choices=CASES, help="run one investigation (default: all)")
    args = parser.parse_args()
    for index, case in enumerate([args.case] if args.case else CASES):
        if index:
            print()
        try:
            with TemporaryDirectory(prefix="causift-demo-") as directory:
                demo = Investigation(Path(directory), [sys.executable, "-m", "causift"])
                if case == "silent":
                    investigate_total(demo)
                else:
                    investigate_import(demo, case)
        except InvestigationError as exc:
            print(f"[{case}] {exc}", file=sys.stderr)
            return 1
        except (OSError, ValueError, EvidenceError, subprocess.SubprocessError):
            print(f"[{case}] Could not run the example or read its results.", file=sys.stderr)
            return 1
    if not args.case:
        print("\nWhat separates the three failures?")
        print("The two import diffs match. Reverting only the edit clears the ID collision")
        print("but leaves the missing ID failure. The retry needs a separate check of the total.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
