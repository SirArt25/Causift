import hashlib
import os
from pathlib import Path

import pytest

from causift.evidence import EvidenceError
from causift.record import HASH_CHUNK_BYTES, _fingerprint_script

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    "raw",
    [
        b"",
        b"abc",
        b"abc ",
        b"abc\n",
        b"abc\r\n",
        "é".encode(),
        b"\xef\xbb\xbfabc",
        *(
            b"x" * n
            for n in (
                HASH_CHUNK_BYTES - 1,
                HASH_CHUNK_BYTES,
                HASH_CHUNK_BYTES + 1,
                65 * HASH_CHUNK_BYTES + 7,
            )
        ),
    ],
)
def test_exact_bytes(raw: bytes, tmp_path: Path) -> None:
    script = tmp_path / "entry.py"
    script.write_bytes(raw)
    assert _fingerprint_script(script, "before") == hashlib.sha256(raw).hexdigest()


@pytest.mark.parametrize("delta", [-1, 1])
def test_changed_size(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, delta: int) -> None:
    script = tmp_path / "entry.py"
    script.write_bytes(b"abc")
    real = os.fstat

    def changed(fd: int) -> os.stat_result:
        fields = list(real(fd))
        fields[6] += delta
        return os.stat_result(fields)

    monkeypatch.setattr(os, "fstat", changed)
    with pytest.raises(EvidenceError, match="before"):
        _fingerprint_script(script, "before")


@pytest.mark.skipif(os.name != "posix", reason="requires POSIX FIFO")
def test_fifo(tmp_path: Path) -> None:
    path = tmp_path / "pipe"
    os.mkfifo(path)
    with pytest.raises(EvidenceError, match="before"):
        _fingerprint_script(path, "before")


def test_symlink(tmp_path: Path) -> None:
    path = tmp_path / "link"
    target = tmp_path / "target"
    target.touch()
    try:
        path.symlink_to(target)
    except OSError:
        pytest.skip("symlink creation unavailable")
    assert _fingerprint_script(path, "before") == hashlib.sha256(b"").hexdigest()
    target.unlink()
    with pytest.raises(EvidenceError, match="after"):
        _fingerprint_script(path, "after")
