import shutil
import sys
import sysconfig
from pathlib import Path

import pytest


@pytest.fixture(params=["console", "module"])
def command(request: pytest.FixtureRequest) -> list[str]:
    if request.param == "module":
        return [sys.executable, "-m", "causift"]

    executable = shutil.which("causift", path=sysconfig.get_path("scripts"))
    assert executable is not None, "Install the project before running the CLI tests"
    return [str(Path(executable).resolve())]
