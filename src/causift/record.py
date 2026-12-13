"""Run a trusted script and publish its observations once it exits normally."""

import hashlib
import os
import stat
import subprocess
import sys
from collections.abc import Sequence
from contextlib import ExitStack
from pathlib import Path
from tempfile import NamedTemporaryFile

from causift.evidence import Evidence, EvidenceError, validate_flags

HASH_CHUNK_BYTES = 64 * 1024


def _fingerprint_script(script: Path, phase: str) -> str:
    """Observe a regular file without following an indefinitely growing stream."""
    mode = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        with os.fdopen(os.open(script, mode), "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode):
                raise OSError
            remaining = info.st_size
            digest = hashlib.sha256()
            while remaining:
                chunk = stream.read(min(remaining, HASH_CHUNK_BYTES))
                if not chunk:
                    raise OSError
                digest.update(chunk)
                remaining -= len(chunk)
            if stream.read(1) or os.fstat(stream.fileno()).st_size != info.st_size:
                raise OSError
            return digest.hexdigest()
    except OSError as exc:
        raise EvidenceError(f"cannot fingerprint script {phase} execution") from exc


def _run(script: Path, arguments: Sequence[str], flags: dict[str, bool], timeout: int) -> int:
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
    return result.returncode


def record(
    output: Path,
    script: Path,
    arguments: Sequence[str],
    flags: dict[str, bool],
    timeout: int,
    *,
    fingerprint_script: bool = False,
) -> Evidence:
    """Check the destination before running and refuse concurrent overwrites at publication."""
    if os.path.lexists(output):
        raise EvidenceError("output already exists, choose a new file")
    if not output.parent.is_dir() or not os.access(output.parent, os.W_OK):
        raise EvidenceError("cannot save evidence, choose a writable directory")
    flags = validate_flags(flags)
    digest = None
    if fingerprint_script:
        digest = _fingerprint_script(script, "before")
    elif not script.is_file() or not os.access(script, os.R_OK):
        raise EvidenceError("expected a readable Python script")
    code = _run(script, arguments, flags, timeout)
    if digest is not None and digest != _fingerprint_script(script, "after"):
        raise EvidenceError("script content changed between fingerprint observations")
    evidence = Evidence(code, ".".join(map(str, sys.version_info[:3])), flags, digest)
    published = False
    try:
        # A script inspecting its working directory should not see our staging file.
        with ExitStack() as cleanup:
            with NamedTemporaryFile(
                dir=output.parent, suffix=".causift.json", mode="w", encoding="utf-8", delete=False
            ) as temporary:
                cleanup.callback(Path(temporary.name).unlink, missing_ok=True)
                temporary.write(evidence.to_json())
            # Link only a complete, closed file. A competing writer wins safely.
            os.link(temporary.name, output)
            published = True
    except FileExistsError as exc:
        raise EvidenceError("output already exists, choose a new file") from exc
    except OSError as exc:
        if published:
            raise EvidenceError("evidence saved, but temporary file cleanup failed") from exc
        raise EvidenceError(
            "cannot save evidence, check the directory and hard-link support"
        ) from exc
    return evidence
