from pathlib import Path

import pytest

from causift.cli import main

pytestmark = pytest.mark.unit


def test_no_arguments_print_help(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == 0
    captured = capsys.readouterr()
    assert "usage: causift" in captured.out
    assert "Execution Difference Debugger" in captured.out
    assert captured.err == ""


@pytest.mark.parametrize(
    "options",
    [
        ["--flag", "DEBUG=synthetic_private_value"],
        ["--flag", "DEBUG"],
        ["--flag", "BAD-NAME=1"],
        ["--flag", "DEBUG=0", "--flag", "DEBUG=1"],
        ["--timeout", "0"],
        ["--timeout", "86401"],
    ],
)
def test_bad_record_options_fail_before_launch(
    options: list[str], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    output = tmp_path / "result.json"
    with pytest.raises(SystemExit) as failure:
        main(["record", "-o", str(output), *options, "missing.py"])
    assert failure.value.code == 2
    errors = capsys.readouterr().err
    assert options[0] in errors
    assert "synthetic_private_value" not in errors
    assert "readable Python script" not in errors
    assert not output.exists()
