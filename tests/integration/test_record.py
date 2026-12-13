import json
import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

from causift.cli import main
from causift.evidence import EvidenceError
from causift.record import record

pytestmark = pytest.mark.integration


def test_only_requested_observations_leave_the_child(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("UNRELATED", "synthetic_field")
    script = tmp_path / "private script.py"
    script.write_text(
        "import os, sys\n"
        "print(os.environ['UNRELATED'])\n"
        "print('synthetic_error', file=sys.stderr)\n"
        "if sys.argv[1:] == ['--version', 'two words', '$literal']:\n"
        "    raise SystemExit(17)\n",
        encoding="utf-8",
    )
    output = tmp_path / "private.json"
    assert (
        main(["record", "-o", str(output), str(script), "--version", "two words", "$literal"]) == 0
    )
    version = ".".join(map(str, sys.version_info[:3]))
    assert json.loads(output.read_bytes()) == {
        "schema_version": 1,
        "exit_code": 17,
        "python_version": version,
        "flags": {},
    }
    result = capfd.readouterr()
    assert result.out == f"Recorded exit code 17 with Python {version}.\n"
    assert result.err == ""
    if os.name == "posix":
        assert stat.S_IMODE(output.stat().st_mode) & 0o077 == 0


def test_refuse_existing_file_before_running_script(tmp_path: Path) -> None:
    script = tmp_path / "test.py"
    script.write_text("from pathlib import Path\nPath(__file__).with_suffix('.ran').touch()\n")
    output = tmp_path / "saved.json"
    output.write_bytes(b"original")
    with pytest.raises(EvidenceError, match="already exists"):
        record(output, script, [], {}, 10)
    assert output.read_bytes() == b"original"
    assert not script.with_suffix(".ran").exists()


def test_concurrent_file_creation_cannot_overwrite_evidence(tmp_path: Path) -> None:
    script = tmp_path / "writer.py"
    script.write_text("import pathlib, sys\npathlib.Path(sys.argv[1]).write_bytes(b'other')\n")
    output = tmp_path / "saved.json"
    with pytest.raises(EvidenceError, match="already exists"):
        record(output, script, [str(output)], {}, 10)
    assert output.read_bytes() == b"other"
    assert set(tmp_path.iterdir()) == {output, script}


def test_bad_paths_leave_no_evidence(tmp_path: Path) -> None:
    script = tmp_path / "missing.py"
    with pytest.raises(EvidenceError, match="readable Python script"):
        record(tmp_path / "saved.json", script, [], {}, 10)
    with pytest.raises(EvidenceError, match="cannot save"):
        record(tmp_path / "missing" / "saved.json", script, [], {}, 10)
    assert not list(tmp_path.iterdir())


def test_script_sees_no_staging_files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = tmp_path / "inventory.py"
    script.write_text("import os\nraise SystemExit(int(os.listdir() != ['inventory.py']))\n")
    monkeypatch.chdir(tmp_path)
    result = record(Path("inventory.json"), script, [], {}, 10)
    assert result.exit_code == 0


def test_failed_publication_cleans_up(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = tmp_path / "empty.py"
    script.touch()

    def unsupported_link(source: str, destination: Path) -> None:
        raise OSError("unsupported")

    monkeypatch.setattr(os, "link", unsupported_link)
    with pytest.raises(EvidenceError, match="hard-link"):
        record(tmp_path / "saved.json", script, [], {}, 10)
    assert list(tmp_path.iterdir()) == [script]


def test_launch_failure_leaves_no_evidence(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = tmp_path / "empty.py"
    script.touch()
    monkeypatch.setattr(sys, "executable", str(tmp_path / "missing-interpreter"))
    with pytest.raises(EvidenceError, match="could not launch"):
        record(tmp_path / "saved.json", script, [], {}, 10)
    assert list(tmp_path.iterdir()) == [script]


def test_timeout_cleans_up_and_sanitizes_diagnostics(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    script = tmp_path / "wait.py"
    script.write_text("import time\ntime.sleep(60)\n")
    with pytest.raises(SystemExit) as failure:
        main(
            ["record", "-o", str(tmp_path / "saved.json"), "--timeout", "1", str(script), "private"]
        )
    assert failure.value.code == 2
    errors = capsys.readouterr().err
    assert "timed out" in errors
    assert "private" not in errors
    assert list(tmp_path.iterdir()) == [script]


@pytest.mark.parametrize("status", [-15, 256])
def test_abnormal_status_leaves_no_evidence(
    status: int, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script = tmp_path / "test.py"
    script.touch()

    def abnormal_exit(*args: object, **kwargs: object) -> subprocess.CompletedProcess[bytes]:
        return subprocess.CompletedProcess([], status)

    monkeypatch.setattr(subprocess, "run", abnormal_exit)
    with pytest.raises(EvidenceError, match="signal|exit status"):
        record(tmp_path / "saved.json", script, [], {}, 10)
    assert list(tmp_path.iterdir()) == [script]


@pytest.mark.parametrize(
    ("operation", "message"),
    [
        ("p.unlink()", "after"),
        ("p.rename('other')", "after"),
        ("p.write_bytes(b'# changed')", "changed"),
        ("q.write_bytes(b''); q.replace(p)", "changed"),
        ("q.write_bytes(p.read_bytes()); q.replace(p)", None),
    ],
)
def test_observations(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, operation: str, message: str | None
) -> None:
    monkeypatch.chdir(tmp_path)
    script = Path("entry.py")
    script.write_text(
        "from pathlib import Path\np=Path(__file__)\nq=Path('new')\n" + operation + "\n"
    )
    output = Path("saved")
    if message:
        with pytest.raises(EvidenceError, match=message):
            record(output, script, [], {}, 10, fingerprint_script=True)
        assert not output.exists()
    else:
        assert record(output, script, [], {}, 10, fingerprint_script=True).exit_code == 0
    assert not list(tmp_path.glob("*.causift.json"))


def test_opt_in_only(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = tmp_path / "entry.py"
    script.write_text("raise SystemExit(17)")

    def forbidden(*args: object) -> None:
        pytest.fail("unexpected fingerprint")

    monkeypatch.setattr("causift.record._fingerprint_script", forbidden)
    assert record(tmp_path / "saved", script, [], {}, 10).exit_code == 17


def test_cleanup_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = tmp_path / "entry.py"
    script.touch()
    output = tmp_path / "saved"

    def denied(*args: object, **kwargs: object) -> None:
        raise PermissionError("private")

    monkeypatch.setattr(Path, "unlink", denied)
    with pytest.raises(EvidenceError, match="evidence saved"):
        record(output, script, [], {}, 10, fingerprint_script=True)
    assert json.loads(output.read_bytes())["schema_version"] == 2


@pytest.mark.parametrize("failed_read", [1, 2])
def test_permission_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, failed_read: int
) -> None:
    script = tmp_path / "private.py"
    marker = script.with_suffix(".ran")
    script.write_text("from pathlib import Path\nPath(__file__).with_suffix('.ran').touch()")
    original = os.open
    reads = 0

    def deny(path: Path, mode: int) -> int:
        nonlocal reads
        if path != script:
            return original(path, mode)
        reads += 1
        if reads == failed_read:
            raise PermissionError("private")
        return original(path, mode)

    with monkeypatch.context() as patch:
        patch.setattr(os, "open", deny)
        with pytest.raises(EvidenceError, match="before" if failed_read == 1 else "after") as exc:
            record(tmp_path / "output", script, [], {}, 10, fingerprint_script=True)
    assert "private" not in str(exc.value)
    assert marker.exists() == (failed_read == 2)
    assert not (tmp_path / "output").exists()


def test_same_bytes_different_paths(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PRIVATE", "synthetic_private")
    for name in ("a", "b"):
        script = tmp_path / f"{name}.py"
        script.write_bytes(b"import os\nprint(os.environ['PRIVATE'])\nraise SystemExit(17)")
        output = tmp_path / name
        result = record(
            output, script, ["synthetic_private"], {"DEBUG": True}, 10, fingerprint_script=True
        )
        assert result.exit_code == 17
        assert result.flags == {"DEBUG": True}
        assert b"synthetic_private" not in output.read_bytes()
        assert str(tmp_path) not in output.read_text()
    assert (tmp_path / "a").read_bytes() == (tmp_path / "b").read_bytes()
