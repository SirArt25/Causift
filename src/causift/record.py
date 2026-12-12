"""Run a trusted script and publish its observations once it exits normally."""

import os
import subprocess
import sys
from collections.abc import Sequence
from contextlib import ExitStack
from pathlib import Path
from tempfile import NamedTemporaryFile

from causift.evidence import Evidence, EvidenceError, validate_flags


def _run(script: Path, arguments: Sequence[str], flags: dict[str, bool], timeout: int) -> Evidence:
    if not script.is_file() or not os.access(script, os.R_OK):
        raise EvidenceError("expected a readable Python script")
    environment = os.environ.copy()
    for name, enabled in flags.items():
        environment[name] = "1" if enabled else "0"
    try:
        result = subprocess.run(
            [sys.executable, str(script.absolute()), *arguments],
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise EvidenceError(f"script timed out after {timeout} seconds") from exc
    except OSError as exc:
        raise EvidenceError("could not launch Python") from exc
    if result.returncode < 0:
        raise EvidenceError(f"script terminated by signal {-result.returncode}")
    if result.returncode > 255:
        raise EvidenceError("script exit status outside the supported range 0 to 255")
    version = ".".join(map(str, sys.version_info[:3]))
    return Evidence(result.returncode, version, flags)


def record(
    output: Path, script: Path, arguments: Sequence[str], flags: dict[str, bool], timeout: int
) -> Evidence:
    """Check the destination before running and refuse concurrent overwrites at publication."""
    if os.path.lexists(output):
        raise EvidenceError("output already exists, choose a new file")
    if not output.parent.is_dir() or not os.access(output.parent, os.W_OK):
        raise EvidenceError("cannot save evidence, choose a writable directory")
    try:
        # A script inspecting its working directory should not see our staging file.
        evidence = _run(script, arguments, validate_flags(flags), timeout)
        with ExitStack() as cleanup:
            with NamedTemporaryFile(
                dir=output.parent, suffix=".causift.json", mode="w", encoding="utf-8", delete=False
            ) as temporary:
                cleanup.callback(Path(temporary.name).unlink, missing_ok=True)
                temporary.write(evidence.to_json())
            # Link only a complete, closed file. A competing writer wins safely.
            os.link(temporary.name, output)
    except FileExistsError as exc:
        raise EvidenceError("output already exists, choose a new file") from exc
    except OSError as exc:
        raise EvidenceError(
            "cannot save evidence, check the directory and hard-link support"
        ) from exc
    return evidence
