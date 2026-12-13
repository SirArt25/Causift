import hashlib
import json
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path

import pytest

from causift import __version__

pytestmark = pytest.mark.e2e


@pytest.fixture(params=["console", "module"])
def command(request: pytest.FixtureRequest) -> list[str]:
    if request.param == "module":
        return [sys.executable, "-m", "causift"]

    executable = shutil.which("causift", path=sysconfig.get_path("scripts"))
    assert executable is not None, "Install the project before running the CLI tests"
    return [str(Path(executable).resolve())]


def test_help(command: list[str], tmp_path: Path) -> None:
    result = subprocess.run(
        [*command, "--help"], cwd=tmp_path, capture_output=True, text=True, timeout=10, check=True
    )

    assert "usage: causift" in result.stdout
    assert "Execution Difference Debugger" in result.stdout
    assert "--version" in result.stdout
    assert result.stderr == ""


def test_version(command: list[str], tmp_path: Path) -> None:
    result = subprocess.run(
        [*command, "--version"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=10,
        check=True,
    )

    assert result.stdout == f"causift {__version__}\n"
    assert result.stderr == ""


def test_invalid_argument(command: list[str], tmp_path: Path) -> None:
    result = subprocess.run(
        [*command, "--unknown-option"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )

    assert result.returncode == 2
    assert result.stdout == ""
    assert "invalid arguments" in result.stderr
    assert "--unknown-option" not in result.stderr


def test_first_investigation(command: list[str], tmp_path: Path) -> None:
    script = Path(__file__).resolve().parents[2] / "examples" / "first_investigation.py"
    version = ".".join(map(str, sys.version_info[:3]))
    setting = "CAUSIFT_EXAMPLE_REQUIRE_LABEL"

    def run(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [*command, *args], cwd=tmp_path, text=True, capture_output=True, timeout=10, check=False
        )

    for filename, value in (("before.json", 0), ("after.json", 1), ("control.json", 0)):
        result = run("record", "-o", filename, "--flag", f"{setting}={value}", str(script))
        assert result.returncode == 0, result.stderr
        assert result.stdout == f"Recorded exit code {value} with Python {version}.\n"
        assert result.stderr == ""
        assert json.loads((tmp_path / filename).read_bytes()) == {
            "schema_version": 1,
            "exit_code": value,
            "python_version": version,
            "flags": {setting: bool(value)},
        }

    changed = run("diff", "before.json", "after.json")
    assert changed.returncode == 1
    assert changed.stdout == f"exit_code: 0 -> 1\nflags.{setting}: false -> true\n"
    assert changed.stderr == ""

    unchanged = run("diff", "before.json", "control.json")
    assert unchanged.returncode == 0
    assert unchanged.stdout == "No differences in recorded evidence.\n"
    assert unchanged.stderr == ""

    (tmp_path / "after.json").write_bytes(b'{"synthetic_private_text":1}')
    invalid = run("diff", "before.json", "after.json")
    assert invalid.returncode == 2
    assert invalid.stdout == ""
    assert "after:" in invalid.stderr
    assert "synthetic_private_text" not in invalid.stderr
    assert "Traceback" not in invalid.stderr


def test_second_investigation(command: list[str], tmp_path: Path) -> None:
    source = (Path(__file__).resolve().parents[2] / "examples/second_investigation.py").read_bytes()
    assert source.count(b"minimum_score = 60") == 1

    def run(*args: str, status: int = 0) -> str:
        result = subprocess.run(
            [*command, *args], cwd=tmp_path, capture_output=True, text=True, timeout=10
        )
        assert result.returncode == status
        assert "synthetic_private" not in result.stdout + result.stderr
        if status == 2:
            assert not result.stdout and "Traceback" not in result.stderr
            return result.stderr
        assert not result.stderr
        return result.stdout

    option = "--fingerprint-script"
    assert option in run("record", "--help")
    for arg in [option + "=synthetic_private", "--timeout=synthetic_private"]:
        run("record", "-o", "bad", arg, "entry.py", status=2)
    assert "before execution" in run("record", "-o", "bad", option, "synthetic_private", status=2)
    assert not (tmp_path / "bad").exists()
    script = tmp_path / "entry.py"
    for name, raw in [
        ("before", source),
        ("after", source.replace(b"= 60", b"= 80")),
        ("control", source),
        ("comment", source + b"# synthetic_private"),
    ]:
        script.write_bytes(raw)
        run("record", "-o", name, option, script.name, "synthetic_private")
        data = json.loads((tmp_path / name).read_bytes())
        assert data["script"] == {"sha256": hashlib.sha256(raw).hexdigest()}
        assert data["schema_version"] == 2
        assert "synthetic_private" not in json.dumps(data)
    run("record", "-o", "old", script.name, option)
    script.unlink()
    assert run("diff", "before", "after", status=1) == "exit_code: 0 -> 1\nscript.sha256: changed\n"
    assert run("diff", "before", "control") == "No differences in recorded evidence.\n"
    assert run("diff", "before", "comment", status=1) == "script.sha256: changed\n"
    assert run("diff", "old", "before", status=1) == "script.sha256: unrecorded -> recorded\n"
    assert run("diff", "before", "old", status=1) == "script.sha256: recorded -> unrecorded\n"
    (tmp_path / "bad").write_text('{"schema_version":3}')
    assert "before: unsupported" in run("diff", "bad", "old", status=2)
