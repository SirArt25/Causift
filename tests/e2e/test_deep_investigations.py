import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

pytestmark = pytest.mark.e2e
EXAMPLES = Path(__file__).resolve().parents[2] / "examples"
RUNNER = EXAMPLES / "deep_investigations.py"
IMPORT_DIFF = (
    "exit_code: 0 -> 1\nflags.CAUSIFT_EXAMPLE_STRICT: false -> true\nscript.sha256: changed\n"
)


@pytest.fixture
def demo(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    monkeypatch.syspath_prepend(str(EXAMPLES))
    import deep_investigations

    return deep_investigations


def check_recording(
    directory: Path, name: str, code: int, digest: str, strict: bool | None = None
) -> None:
    data = json.loads((directory / f"{name}.causift.json").read_bytes())
    assert data == {
        "schema_version": 2,
        "python_version": ".".join(map(str, sys.version_info[:3])),
        "exit_code": code,
        "flags": {} if strict is None else {"CAUSIFT_EXAMPLE_STRICT": strict},
        "script": {"sha256": digest},
    }


@pytest.mark.parametrize(
    ("case", "rejection", "strict_code"),
    [("misleading", "missing ID", 1), ("interaction", "duplicate ID", 0)],
)
def test_same_diff_different_controls(
    demo: ModuleType,
    command: list[str],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    case: str,
    rejection: str,
    strict_code: int,
) -> None:
    demo.investigate_import(demo.Investigation(tmp_path, command), case)
    output = capsys.readouterr()
    assert output.err == ""
    assert f"Causift diff (before -> after)\n{IMPORT_DIFF}\n" in output.out
    assert f"after         edited     on       1      {rejection}\n" in output.out
    assert "edit only     edited     off      0      accepted\n" in output.out
    assert "repaired      edited     on       0      accepted\n" in output.out
    if strict_code:
        assert "strict only   original   on       1      missing ID\n" in output.out
        assert "Strict validation rejects the missing ID with either script." in output.out
    else:
        assert "strict only   original   on       0      accepted\n" in output.out
        assert "Neither change alone fails." in output.out

    source = (EXAMPLES / "import_customers.py").read_text(encoding="utf-8")
    original = hashlib.sha256(source.replace("\n", os.linesep).encode()).hexdigest()
    edited = hashlib.sha256((tmp_path / "app.py").read_bytes()).hexdigest()
    assert original != edited
    check_recording(tmp_path, "before", 0, original, False)
    check_recording(tmp_path, "after", 1, edited, True)
    check_recording(tmp_path, "edit only", 0, edited, False)
    check_recording(tmp_path, "strict only", strict_code, original, True)
    check_recording(tmp_path, "repaired", 0, edited, True)


def test_equal_evidence_with_wrong_total(
    demo: ModuleType, command: list[str], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    demo.investigate_total(demo.Investigation(tmp_path, command))
    output = capsys.readouterr()
    assert output.err == ""
    assert "Causift diff (before -> after)\nNo differences in recorded evidence.\n" in output.out
    assert "before        0      600" in output.out
    assert "after         0      800" in output.out
    assert "control       0      600" in output.out
    assert "The script counts T2 twice." in output.out
    digest = hashlib.sha256((tmp_path / "app.py").read_bytes()).hexdigest()
    for name in ("before", "after", "control"):
        check_recording(tmp_path, name, 0, digest)


def run_demo(tmp_path: Path, runner: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env.update(
        TMPDIR=str(tmp_path), TEMP=str(tmp_path), TMP=str(tmp_path), EXTRA="synthetic_private"
    )
    result = subprocess.run(
        [sys.executable, str(runner), *args],
        cwd=tmp_path,
        env=env,
        text=True,
        capture_output=True,
        timeout=60,
    )
    assert not list(tmp_path.glob("causift-demo-*"))
    diagnostics = result.stdout + result.stderr
    assert str(tmp_path) not in diagnostics
    assert "synthetic_private" not in diagnostics
    assert "Traceback" not in diagnostics
    assert not re.search(r"[a-f0-9]{64}", diagnostics)
    return result


def test_demo_repeats_individual_investigations(tmp_path: Path) -> None:
    individual = []
    for case in ("misleading", "interaction", "silent"):
        result = run_demo(tmp_path, RUNNER, "--case", case)
        assert result.returncode == 0, result.stderr
        assert result.stderr == ""
        assert result.stdout.startswith(f"[{case}]")
        individual.append(result.stdout)
    all_cases = run_demo(tmp_path, RUNNER)
    assert all_cases.returncode == 0, all_cases.stderr
    assert all_cases.stderr == ""
    reports, summary = all_cases.stdout.split("\nWhat separates the three failures?\n")
    assert reports == "\n".join(individual)
    assert "The two import diffs match." in summary
    assert all_cases.stdout.count(IMPORT_DIFF) == 2


def test_invalid_selection_does_not_echo_arguments(tmp_path: Path) -> None:
    result = run_demo(tmp_path, RUNNER, "--case", "synthetic_private")
    assert result.returncode == 2
    assert not result.stdout
    assert "invalid arguments" in result.stderr


def test_unexpected_control_withholds_diagnosis(tmp_path: Path) -> None:
    # Normalize in both versions so the original now also rejects the strict batch.
    runner = tmp_path / RUNNER.name
    shutil.copyfile(RUNNER, runner)
    source = (EXAMPLES / "import_customers.py").read_text(encoding="utf-8")
    (tmp_path / "import_customers.py").write_text(
        source.replace("len(set(ids))", "len(set(map(str.lower, ids)))"), encoding="utf-8"
    )
    result = run_demo(tmp_path, runner, "--case", "interaction")
    assert result.returncode == 1
    assert "strict only   original   on       1      duplicate ID" in result.stdout
    assert "Neither change alone fails." not in result.stdout
    assert "control runs do not support" in result.stderr


@pytest.mark.parametrize(
    ("script", "error"),
    [
        ("raise RuntimeError('synthetic_private')", "produced no report"),
        ("import pathlib; pathlib.Path('result.txt').write_text('600')", "Unexpected transaction"),
    ],
)
def test_unexpected_total_or_crash_withholds_diagnosis(
    tmp_path: Path, script: str, error: str
) -> None:
    runner = tmp_path / RUNNER.name
    shutil.copyfile(RUNNER, runner)
    (tmp_path / "total_transactions.py").write_text(script, encoding="utf-8")
    result = run_demo(tmp_path, runner, "--case", "silent")
    assert result.returncode == 1
    assert "counts T2 twice" not in result.stdout
    assert error in result.stderr
