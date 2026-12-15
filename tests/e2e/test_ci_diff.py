import os
import subprocess
import sysconfig
from pathlib import Path

import pytest


@pytest.mark.e2e
@pytest.mark.skipif(os.name != "posix", reason="The CI example uses a POSIX shell")
@pytest.mark.parametrize(("args", "expected"), [([], 0), (["--invalid"], 2)])
def test_ci_diff(tmp_path: Path, args: list[str], expected: int) -> None:
    env = os.environ.copy()
    env["TMPDIR"] = str(tmp_path)
    env["PATH"] = os.pathsep.join([sysconfig.get_path("scripts"), env["PATH"]])
    result = subprocess.run(
        ["sh", "examples/ci_diff.sh", *args],
        cwd=Path(__file__).resolve().parents[2],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == expected, result.stderr
    assert "Recorded evidence matches." in result.stdout
    assert "Recorded evidence differs." in result.stdout
    if expected == 2:
        assert "after:" in result.stderr
    else:
        assert result.stderr == ""
    assert not list(tmp_path.iterdir())
