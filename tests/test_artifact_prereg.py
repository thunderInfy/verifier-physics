"""The pins of benchmark/ARTIFACT_PREREG.md (section 9), with the re-pins of its dated lines (section 12).

A pinned file edited without a dated PIN line fails here, and so does any edit above section 12 of the document.
"""

from __future__ import annotations

import ast
import hashlib
import inspect
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "benchmark" / "ARTIFACT_PREREG.md"
DATED_HEADING = "## 12. Dated lines\n"
# sha256 of the document up to and including the heading of section 12 (the frozen text).
FROZEN_BODY_SHA256 = "5ef260b10edece1f2756ce74d01ee01972e5aa4c0d75fafb5e3b4f22635fd955"

PIN_ROW = re.compile(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$")
VALUE_ROW = re.compile(r"^\| `([^`]+)` \| `([^`]+)` \| .* \|$")
PIN_LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) PIN `([^`]+)` sha256 `([0-9a-f]{64})`: \S")
VALUE_LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) VALUE `([^`]+)` = `([^`]+)`: \S")


def split(text: str) -> tuple[str, str]:
    i = text.index(DATED_HEADING) + len(DATED_HEADING)
    return text[:i], text[i:]


def section(body: str, n: int) -> str:
    start = body.index(f"\n## {n}. ")
    end = body.find("\n## ", start + 1)
    return body[start:end if end >= 0 else len(body)]


def pins(text: str) -> tuple[dict, dict, dict]:
    """(table pins, latest file pins, latest values) of a document text."""
    body, dated = split(text)
    s9 = section(body, 9)
    table = {m[1]: m[2] for m in map(PIN_ROW.match, s9.splitlines()) if m}
    values = {m[1]: m[2] for m in map(VALUE_ROW.match, s9.splitlines()) if m and m[1] != "name"}
    latest = dict(table)
    dates = []
    for line in dated.splitlines():
        if (m := PIN_LINE.match(line)):
            latest[m[2]] = m[3]
            dates.append(m[1])
        elif (m := VALUE_LINE.match(line)):
            values[m[2]] = m[3]
            dates.append(m[1])
    assert dates == sorted(dates), "dated lines must be in date order"
    return table, latest, values


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _second_timeout():
    tree = ast.parse((ROOT / "benchmark" / "crosscheck_rk" / "run.py").read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "SECOND_TIMEOUT" for t in node.targets):
            return ast.literal_eval(node.value)
    raise AssertionError("SECOND_TIMEOUT not found in benchmark/crosscheck_rk/run.py")


def _typed_entry_s():
    from physverify.typed_entry import typed_entry
    return inspect.signature(typed_entry).parameters["S"].default


def _rk_box(name):
    from physverify import rk_box
    return getattr(rk_box, name)


GETTERS = {
    "typed_entry.S": _typed_entry_s,
    "rk_box.MAX_WITNESS_POINTS": lambda: _rk_box("MAX_WITNESS_POINTS"),
    "rk_box.MAX_SECONDS": lambda: _rk_box("MAX_SECONDS"),
    "second_method.TIMEOUT_SECONDS": _second_timeout,
}

TEXT = DOC.read_text()
TABLE, LATEST, VALUES = pins(TEXT)


def test_frozen_text_unchanged():
    body, _ = split(TEXT)
    assert hashlib.sha256(body.encode()).hexdigest() == FROZEN_BODY_SHA256, (
        "benchmark/ARTIFACT_PREREG.md changed above section 12; after the freeze only dated lines may be appended")


def test_table_is_complete():
    must = {"physverify/rk_box.py", "physverify/rk_box_recheck.py", "physverify/typed_entry.py",
            "secondmethod/secondmethod_rk.py", "benchmark/artifacts/SEEN.jsonl",
            "benchmark/artifact_harvest/grep_rule.json", "benchmark/artifact_harvest/source_list.py",
            "benchmark/artifact_harvest/source_list.json"}
    assert must <= set(TABLE)
    assert set(VALUES) == set(GETTERS)


@pytest.mark.parametrize("path", sorted(LATEST))
def test_file_pin(path):
    assert _sha(ROOT / path) == LATEST[path], f"{path} differs from its latest pin; a fix needs a dated PIN line"


@pytest.mark.parametrize("name", sorted(VALUES))
def test_value_pin(name):
    assert str(GETTERS[name]()) == VALUES[name]


def test_repin_lines_override_the_table():
    a, b = "0" * 64, "1" * 64
    doc = ("x\n\n## 9. Pins\n\n| path | sha256 |\n|---|---|\n| `f.py` | `" + a + "` |\n\n"
           "| name | value | read from |\n|---|---|---|\n| `typed_entry.S` | `6` | here |\n\n" + DATED_HEADING +
           "\n- 2026-12-10 PIN `f.py` sha256 `" + b + "`: a fix\n"
           "- 2026-12-11 VALUE `typed_entry.S` = `7`: a change\n"
           "- 2026-12-12 PIN `f.py` sha256 nothing: malformed, ignored\n")
    table, latest, values = pins(doc)
    assert table == {"f.py": a} and latest == {"f.py": b} and values == {"typed_entry.S": "7"}


def test_source_list_shape():
    d = json.loads((ROOT / "benchmark" / "artifact_harvest" / "source_list.json").read_text())
    assert d["authenticated"] is False
    assert d["script_sha256"] == TABLE["benchmark/artifact_harvest/source_list.py"]
    assert [p["pool"] for p in d["pools"]] == ["Python", "Julia", "C/C++/Fortran"]
    names = set()
    for p in d["pools"]:
        assert len(p["repos"]) == 10 or p["fewer_than_10"]
        for r in p["repos"]:
            assert re.fullmatch(r"[0-9a-f]{40}", r["commit_sha"])
            assert r["query"] in [q["query"] for q in p["queries"]]
            names.add(r["full_name"])
    assert len(names) == sum(len(p["repos"]) for p in d["pools"])


def test_grep_rule_compiles():
    d = json.loads((ROOT / "benchmark" / "artifact_harvest" / "grep_rule.json").read_text())
    assert set(d["match"]["patterns"]) == {"T", "L", "S"}
    for pat in d["match"]["patterns"].values():
        re.compile(pat, re.IGNORECASE)
