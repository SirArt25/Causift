import re
import tomllib
from importlib.metadata import version
from pathlib import Path

import pytest

import causift

pytestmark = pytest.mark.unit


def test_package_imports_with_declared_version() -> None:
    manifest = Path(__file__).resolve().parents[2] / "pyproject.toml"
    configured_version = tomllib.loads(manifest.read_text(encoding="utf-8"))["project"]["version"]

    assert causift.__version__ == version("causift") == configured_version
    assert re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", causift.__version__)
