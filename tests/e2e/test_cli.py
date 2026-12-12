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
    assert "unrecognized arguments: --unknown-option" in result.stderr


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
