"""Local, versioned observations from one Python script invocation."""

import json
import os
import re
import stat
from dataclasses import dataclass, field
from pathlib import Path

MAX_BYTES = 4096
FLAG_NAME = re.compile(r"[A-Z_][A-Z0-9_]{0,63}")


class EvidenceError(Exception):
    """An investigation failed with a message safe to show on the command line."""


@dataclass(frozen=True)
class Evidence:
    exit_code: int
    python_version: str
    flags: dict[str, bool]

    script_sha256: str | None = field(default=None, repr=False)

    def to_json(self) -> str:
        """Serialize the schema selected by fingerprint availability."""
        data: dict[str, object] = {
            "schema_version": 1,
            "exit_code": self.exit_code,
            "python_version": self.python_version,
            "flags": self.flags,
        }
        if self.script_sha256 is not None:
            data["schema_version"] = 2
            data["script"] = {"sha256": _digest(self.script_sha256)}
        return json.dumps(data, indent=2) + "\n"


def _unique_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise EvidenceError("duplicate field in evidence")
    return fields


def validate_flags(flags: object) -> dict[str, bool]:
    """Apply the same limits to new recordings and imported files."""
    if not isinstance(flags, dict) or len(flags) > 1:
        raise EvidenceError("flags must be an object with at most one setting")
    for name, value in flags.items():
        if (
            not isinstance(name, str)
            or not FLAG_NAME.fullmatch(name)
            or not isinstance(value, bool)
        ):
            raise EvidenceError("invalid flag name or non-boolean value")
    return flags.copy()


def _digest(value: object) -> str:
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value):
        raise EvidenceError("invalid script.sha256")
    return value


def _validate(data: object) -> Evidence:
    if not isinstance(data, dict) or "schema_version" not in data:
        raise EvidenceError("expected schema_version and evidence fields")
    schema = data["schema_version"]
    if type(schema) is not int or schema not in (1, 2):
        raise EvidenceError("unsupported schema_version (expected 1 or 2)")
    fields = {"schema_version", "exit_code", "python_version", "flags"}
    digest = None
    if schema == 2:
        if set(data) != fields | {"script"}:
            raise EvidenceError("expected exactly the five v2 evidence fields")
        script = data["script"]
        if not isinstance(script, dict) or set(script) != {"sha256"}:
            raise EvidenceError("expected script object with only sha256")
        digest = _digest(script["sha256"])
    elif set(data) != fields:
        raise EvidenceError("expected exactly the four evidence fields")
    code = data["exit_code"]
    if type(code) is not int or not 0 <= code <= 255:
        raise EvidenceError("exit_code must be an integer from 0 to 255")
    version = data["python_version"]
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]{1,3}(\.[0-9]{1,3}){2}", version):
        raise EvidenceError("expected a three-part numeric python_version")
    return Evidence(code, version, validate_flags(data["flags"]), digest)


def load(path: Path) -> Evidence:
    """Read bounded UTF-8 JSON without interpreting any program or file references."""
    try:
        # Avoid blocking on named pipes, including a path swapped during a read.
        mode = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
        with os.fdopen(os.open(path, mode), "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise EvidenceError("expected a regular evidence file")
            raw = stream.read(MAX_BYTES + 1)
    except OSError as exc:
        raise EvidenceError("cannot read evidence file") from exc
    if len(raw) > MAX_BYTES:
        raise EvidenceError(f"evidence exceeds {MAX_BYTES} bytes")
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_keys)
    except (ValueError, RecursionError) as exc:
        raise EvidenceError("invalid UTF-8 JSON evidence") from exc
    return _validate(data)


def differences(before: Evidence, after: Evidence) -> list[str]:
    """Return observations in display order, distinguishing missing evidence from false."""
    changes = []
    if before.exit_code != after.exit_code:
        changes.append(f"exit_code: {before.exit_code} -> {after.exit_code}")
    if before.python_version != after.python_version:
        changes.append(f"python_version: {before.python_version} -> {after.python_version}")
    for name in sorted(before.flags.keys() | after.flags.keys()):
        old, new = before.flags.get(name), after.flags.get(name)
        if old != new:
            left = "unrecorded" if old is None else json.dumps(old)
            right = "unrecorded" if new is None else json.dumps(new)
            changes.append(f"flags.{name}: {left} -> {right}")
    if before.script_sha256 != after.script_sha256:
        if before.script_sha256 is None:
            changes.append("script.sha256: unrecorded -> recorded")
        elif after.script_sha256 is None:
            changes.append("script.sha256: recorded -> unrecorded")
        else:
            changes.append("script.sha256: changed")
    return changes
