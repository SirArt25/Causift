import json
import os
from pathlib import Path

import pytest

from causift.evidence import MAX_BYTES, Evidence, EvidenceError, differences, load

pytestmark = pytest.mark.unit


def test_changes_are_ordered_and_only_describe_observations() -> None:
    before = Evidence(255, "3.11.15", {"B": False})
    after = Evidence(0, "3.14.3", {"A": True})
    assert differences(before, after) == [
        "exit_code: 255 -> 0",
        "python_version: 3.11.15 -> 3.14.3",
        "flags.A: unrecorded -> true",
        "flags.B: false -> unrecorded",
    ]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("schema_version", True),
        ("schema_version", 2),
        ("schema_version", 1.0),
        ("exit_code", -1),
        ("exit_code", 256),
        ("exit_code", False),
        ("exit_code", 1.5),
        ("python_version", "3.11"),
        ("python_version", "3.12.1\n"),
        ("python_version", [3, 11, 1]),
        ("flags", None),
        ("flags", {"A": 1}),
        ("flags", {"A": "true"}),
        ("flags", {"A": True, "B": False}),
        ("flags", {"A" * 65: True}),
        ("flags", {"A\n": True}),
        ("command", "should never run"),
    ],
)
def test_reject_invalid_fields(field: str, value: object, tmp_path: Path) -> None:
    content = json.loads(Evidence(0, "3.11.15", {}).to_json())
    content[field] = value
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps(content), encoding="utf-8")
    with pytest.raises(EvidenceError):
        load(path)


@pytest.mark.parametrize(
    ("raw", "message"),
    [
        (b"[]", "schema_version and evidence fields"),
        (b"{}", "schema_version and evidence fields"),
        (b'{"flags":{"A":true,"A":false}}', "duplicate"),
        (b'{"exit_code":1,"exit_code":2}', "duplicate"),
        (b"\xff", "UTF-8 JSON"),
        (b"{", "UTF-8 JSON"),
        (b"[" * 1500 + b"!" + b"]" * 1500, "UTF-8 JSON"),
    ],
)
def test_reject_malformed_evidence(raw: bytes, message: str, tmp_path: Path) -> None:
    path = tmp_path / "invalid.json"
    path.write_bytes(raw)
    with pytest.raises(EvidenceError, match=message):
        load(path)


def test_byte_limit_applies_even_to_valid_json(tmp_path: Path) -> None:
    original = Evidence(255, "3.14.3", {})
    content = original.to_json().encode().ljust(MAX_BYTES)
    path = tmp_path / "record.json"
    path.write_bytes(content)
    assert load(path) == original
    path.write_bytes(content + b" ")
    with pytest.raises(EvidenceError, match="exceeds"):
        load(path)


def test_missing_evidence(tmp_path: Path) -> None:
    with pytest.raises(EvidenceError, match="cannot read"):
        load(tmp_path / "missing.json")


@pytest.mark.skipif(os.name != "posix", reason="uses a POSIX FIFO")
def test_reject_pipe_without_waiting_for_writer(tmp_path: Path) -> None:
    path = tmp_path / "pipe"
    os.mkfifo(path)
    with pytest.raises(EvidenceError, match="regular"):
        load(path)


@pytest.mark.parametrize(
    "script",
    [
        None,
        [],
        {},
        {"extra": 1, "sha256": "a" * 64},
        *(
            {"sha256": v}
            for v in [
                None,
                True,
                0,
                {},
                [],
                "",
                "a" * 63,
                "a" * 65,
                "A" * 64,
                "g" * 64,
                "a" * 64 + "\n",
            ]
        ),
    ],
)
def test_invalid_script(script: object, tmp_path: Path) -> None:
    data = json.loads(Evidence(0, "3.11.0", {}, "a" * 64).to_json())
    data["script"] = script
    path = tmp_path / "invalid"
    path.write_text(json.dumps(data))
    with pytest.raises(EvidenceError, match="script"):
        load(path)


def test_versions(tmp_path: Path) -> None:
    path = tmp_path / "record"
    path.write_bytes(b'{"schema_version":1,"exit_code":0,"python_version":"3.11.0","flags":{}}')
    assert load(path) == Evidence(0, "3.11.0", {})
    item = Evidence(255, "123.123.123", {"A" * 64: False}, "f" * 64)
    path.write_bytes(item.to_json().encode().ljust(MAX_BYTES))
    assert load(path) == item
    for raw in [
        item.to_json().replace('"schema_version": 2', '"schema_version": 1'),
        item.to_json().replace('"sha256":', '"sha256":0,"sha256":'),
        item.to_json().replace('"schema_version": 2', '"schema_version": 3'),
    ]:
        path.write_text(raw)
        with pytest.raises(EvidenceError):
            load(path)
    assert differences(
        Evidence(0, "3.11.1", {"A": False}, "a" * 64), Evidence(1, "3.14.1", {"A": True}, "b" * 64)
    ) == [
        "exit_code: 0 -> 1",
        "python_version: 3.11.1 -> 3.14.1",
        "flags.A: false -> true",
        "script.sha256: changed",
    ]
