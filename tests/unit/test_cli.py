import pytest

from causift.cli import main

pytestmark = pytest.mark.unit


def test_no_arguments_print_help(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == 0
    captured = capsys.readouterr()
    assert "usage: causift" in captured.out
    assert "Execution Difference Debugger" in captured.out
    assert captured.err == ""
