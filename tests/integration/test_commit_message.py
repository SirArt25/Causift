import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration
VALIDATOR = Path(__file__).resolve().parents[2] / "scripts" / "check_commit_message.py"


@pytest.mark.parametrize(
    "message",
    [
        "docs: describe architecture principles",
        "fix(storage): handle corrupted snapshots",
        "feat(cli)!: redesign invocation\n\nBREAKING CHANGE: The CLI contract changed.",
        "feat!: remove old flag",
        "fix: clarify flag error\n\nExplain the previous behavior.\n\nRefs: #24",
        "revert: restore the previous CLI behavior",
        "build(deps): bump pytest from 9.0.1 to 9.0.2",
        "build(deps-dev): bump the development group with 2 updates",
        "chore(deps): bump the github-actions group with 2 updates",
        "# Git template comment\nfeat(cli): report `$HOME` literally",
    ],
)
def test_accepts_conventional_messages(message: str, tmp_path: Path) -> None:
    message_file = tmp_path / "message"
    message_file.write_text(message + "\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(VALIDATOR), str(message_file)],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )

    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    "message",
    [
        "",
        "update",
        "feature(cli): add a command",
        "Fix: correct version output",
        "fix(): correct version output",
        "fix:correct version output",
        "fix:  ",
        "fix: correct version output\nmissing blank line",
        "Merge branch 'main'",
        "fixup! fix: correct version output",
    ],
)
def test_rejects_invalid_messages(message: str, tmp_path: Path) -> None:
    message_file = tmp_path / "message"
    message_file.write_text(message + "\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(VALIDATOR), str(message_file)],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )

    assert result.returncode == 1
    assert "Use a Conventional Commit subject" in result.stderr
