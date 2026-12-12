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
