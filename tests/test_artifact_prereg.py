"""The pins of benchmark/ARTIFACT_PREREG.md (section 9), with the re-pins of its dated lines (section 12 on) and of
the later dated entries in benchmark/prereg/ (read in order through benchmark/prereg/index.py's entries()).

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

from conftest import prereg_index

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "benchmark" / "ARTIFACT_PREREG.md"
DATED_HEADING = "## 12. Dated lines\n"
# sha256 of the document up to and including the heading of section 12 (the frozen text).
FROZEN_BODY_SHA256 = "fd639bcd4c72fa96e3d856ca4f7edcf3bac9056d85aeac1a11ef50935c53aa46"

PIN_ROW = re.compile(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$")
VALUE_ROW = re.compile(r"^\| `([^`]+)` \| `([^`]+)` \| .* \|$")
PIN_LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) PIN `([^`]+)` sha256 `([0-9a-f]{64})`: \S")
VALUE_LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) VALUE `([^`]+)` = `([^`]+)`: \S")
# A RETIRE line takes a value name out of the live set (the code no longer has it); the row of section 9 and the
# earlier VALUE lines stay in the documents as history. A later VALUE line may add the name again. Retiring a name
# that is not live fails; a line that does not match the form is ignored, like a malformed PIN or VALUE line.
RETIRE_LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) RETIRE `([^`]+)`: \S")
# An AMEND line re-pins one already pinned file, named by its file name: "... Re-pinned: <name> sha256 <hex>."
# It supersedes the earlier pins of that file; the earlier PIN line stays in the document. A later AMEND of the same
# file may follow the name with ", <ordinal>" ("AMEND f.py, second (...)"); the latest one in document order counts.
AMEND_LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) AMEND ([^\s,]+)(?:, [a-z]+)? \(.*\. Re-pinned: (\S+) sha256 "
                        r"([0-9a-f]{64})\.$")


def amended_path(name: str, pinned) -> str:
    """The one pinned path whose file name is name (an AMEND line names a file already pinned)."""
    hits = [p for p in pinned if Path(p).name == name]
    assert len(hits) == 1, f"AMEND names {name!r}, which matches {len(hits)} pinned paths"
    return hits[0]


def split(text: str) -> tuple[str, str]:
    i = text.index(DATED_HEADING) + len(DATED_HEADING)
    return text[:i], text[i:]


def section(body: str, n: int) -> str:
    start = body.index(f"\n## {n}. ")
    end = body.find("\n## ", start + 1)
    return body[start:end if end >= 0 else len(body)]


def pins(text: str, directory: Path | None = None) -> tuple[dict, dict, dict]:
    """(table pins, latest file pins, latest values) of a document text, its dated lines followed by the entries of
    benchmark/prereg/ (or of `directory`)."""
    body, dated = split(text)
    s9 = section(body, 9)
    table = {m[1]: m[2] for m in map(PIN_ROW.match, s9.splitlines()) if m}
    values = {m[1]: m[2] for m in map(VALUE_ROW.match, s9.splitlines()) if m and m[1] != "name"}
    latest = dict(table)
    dates = []
    for line in prereg_index().lines(legacy_text=dated, directory=directory):
        if (m := PIN_LINE.match(line)):
            latest[m[2]] = m[3]
            dates.append(m[1])
        elif (m := VALUE_LINE.match(line)):
            values[m[2]] = m[3]
            dates.append(m[1])
        elif (m := RETIRE_LINE.match(line)):
            assert m[2] in values, f"RETIRE names {m[2]!r}, which is not a live value"
            del values[m[2]]
            dates.append(m[1])
        elif (m := AMEND_LINE.match(line)):
            assert m[2] == m[3], f"AMEND line re-pins {m[3]} but amends {m[2]}"
            latest[amended_path(m[3], latest)] = m[4]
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
    "rk_box.MAX_STEPS": lambda: _rk_box("MAX_STEPS"),     # rk_box.MAX_SECONDS retired 2026-12-14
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
            "benchmark/artifact_harvest/source_list.json", "benchmark/artifact_harvest/source_list_v1.json",
            "benchmark/artifact_harvest/excluded_by_v2.py", "benchmark/artifact_harvest/excluded_by_v2.json",
            "benchmark/crosscheck_rk/items.jsonl"}
    assert must <= set(TABLE)
    assert set(VALUES) == set(GETTERS)


@pytest.mark.parametrize("path", sorted(LATEST))
def test_file_pin(path):
    assert _sha(ROOT / path) == LATEST[path], f"{path} differs from its latest pin; a fix needs a dated PIN line"


@pytest.mark.parametrize("name", sorted(VALUES))
def test_value_pin(name):
    assert str(GETTERS[name]()) == VALUES[name]


def test_repin_lines_override_the_table(tmp_path):
    a, b = "0" * 64, "1" * 64
    doc = ("x\n\n## 9. Pins\n\n| path | sha256 |\n|---|---|\n| `f.py` | `" + a + "` |\n\n"
           "| name | value | read from |\n|---|---|---|\n| `typed_entry.S` | `6` | here |\n\n" + DATED_HEADING +
           "\n- 2026-12-10 PIN `f.py` sha256 `" + b + "`: a fix\n"
           "- 2026-12-11 VALUE `typed_entry.S` = `7`: a change\n"
           "- 2026-12-12 PIN `f.py` sha256 nothing: malformed, ignored\n")
    none = tmp_path / "none"          # no entry directory: the document's lines only
    table, latest, values = pins(doc, none)
    assert table == {"f.py": a} and latest == {"f.py": b} and values == {"typed_entry.S": "7"}
    c = "2" * 64
    amended = doc + "- 2026-12-13 AMEND f.py (why): what changed. Re-pinned: f.py sha256 " + c + ".\n"
    assert pins(amended, none)[1] == {"f.py": c}
    d = "3" * 64
    second = amended + "- 2026-12-14 AMEND f.py, second (why): more. Re-pinned: f.py sha256 " + d + ".\n"
    assert pins(second, none)[1] == {"f.py": d}
    e = "4" * 64
    assert pins(second + "- 2026-12-15 AMEND f.py, third (why): again. Re-pinned: f.py sha256 " + e + ".\n",
                none)[1] == {"f.py": e}
    with pytest.raises(AssertionError):
        pins(doc + "- 2026-12-13 AMEND g.py (why): what. Re-pinned: g.py sha256 " + c + ".\n", none)
    # an entry file of the prereg directory re-pins after the document's lines, in file-name order
    entries = tmp_path / "prereg"
    entries.mkdir()
    (entries / "20261216T120000Z-amend-f.md").write_text(
        "- 2026-12-16 AMEND f.py, fourth (why): again. Re-pinned: f.py sha256 " + "6" * 64 + ".\n")
    (entries / "20261216T090000Z-pin-f.md").write_text("- 2026-12-16 PIN `f.py` sha256 `" + "5" * 64 + "`: a fix\n")
    (entries / "20261216T100000Z-value.md").write_text("- 2026-12-16 VALUE `typed_entry.S` = `8`: a change\n")
    _, latest, values = pins(second, entries)
    assert latest == {"f.py": "6" * 64} and values == {"typed_entry.S": "8"}
    (entries / "20261217T000000Z-pin-f.md").write_text("- 2026-12-17 PIN `f.py` sha256 `" + "7" * 64 + "`: later\n")
    assert pins(second, entries)[1] == {"f.py": "7" * 64}


def _values_doc(dated):
    return ("x\n\n## 9. Pins\n\n| path | sha256 |\n|---|---|\n| `f.py` | `" + "0" * 64 + "` |\n\n"
            "| name | value | read from |\n|---|---|---|\n| `typed_entry.S` | `6` | here |\n"
            "| `m.SECONDS` | `120.0` | here |\n\n" + DATED_HEADING + "\n" + dated)


def test_retire_line_removes_a_value_and_keeps_the_table(tmp_path):
    none = tmp_path / "none"
    doc = _values_doc("- 2026-12-14 RETIRE `m.SECONDS`: now a step budget\n"
                      "- 2026-12-14 VALUE `m.STEPS` = `2500`: the new limit\n")
    assert pins(doc, none)[2] == {"typed_entry.S": "6", "m.STEPS": "2500"}
    assert "| `m.SECONDS` | `120.0` | here |" in split(doc)[0]          # the frozen row stays as history
    # retire then add again: the later VALUE line counts
    again = doc + "- 2026-12-15 VALUE `m.SECONDS` = `60.0`: back\n"
    assert pins(again, none)[2] == {"typed_entry.S": "6", "m.STEPS": "2500", "m.SECONDS": "60.0"}
    # a value set after the table and then retired is gone too
    assert pins(doc + "- 2026-12-15 RETIRE `m.STEPS`: gone\n", none)[2] == {"typed_entry.S": "6"}


def test_retire_line_of_an_unknown_or_retired_name_fails(tmp_path):
    none = tmp_path / "none"
    with pytest.raises(AssertionError):
        pins(_values_doc("- 2026-12-14 RETIRE `no.SUCH`: never pinned\n"), none)
    with pytest.raises(AssertionError):
        pins(_values_doc("- 2026-12-14 RETIRE `m.SECONDS`: once\n- 2026-12-14 RETIRE `m.SECONDS`: twice\n"), none)


def test_malformed_retire_line_is_ignored(tmp_path):
    none = tmp_path / "none"
    for bad in ("- 2026-12-14 RETIRE m.SECONDS: no backticks\n", "- 2026-12-14 RETIRE `m.SECONDS`\n",
                "- 2026-12-14 RETIRE `m.SECONDS`:\n", "  - 2026-12-14 RETIRE `m.SECONDS`: indented\n"):
        assert pins(_values_doc(bad), none)[2] == {"typed_entry.S": "6", "m.SECONDS": "120.0"}, bad


def test_retire_line_in_an_entry_file(tmp_path):
    entries = tmp_path / "prereg"
    entries.mkdir()
    (entries / "20261214T120000Z-step-budget.md").write_text(
        "- 2026-12-14 RETIRE `m.SECONDS`: now a step budget\n- 2026-12-14 VALUE `m.STEPS` = `2500`: new\n")
    assert pins(_values_doc(""), entries)[2] == {"typed_entry.S": "6", "m.STEPS": "2500"}
    # dated lines stay in date order across RETIRE lines too
    (entries / "20261214T130000Z-late.md").write_text("- 2026-12-14 RETIRE `m.STEPS`: gone\n")
    assert pins(_values_doc("- 2026-12-13 VALUE `typed_entry.S` = `7`: c\n"), entries)[2] == {"typed_entry.S": "7"}
    with pytest.raises(AssertionError):
        pins(_values_doc("- 2026-12-20 VALUE `typed_entry.S` = `7`: after the entries' date\n"), entries)


HARVEST = ROOT / "benchmark" / "artifact_harvest"
# sha256 of source_list.py version 1 (commit 87cf0a0), the script that wrote source_list_v1.json
SOURCE_LIST_V1_SCRIPT_SHA256 = "c24db64c09cf8cbece5584219688eee72dde4c41891c3aa34839905160a73ad9"
V2_PHRASES = ('"hyperbolic pde"', '"conservation law"', '"conservation laws"', '"time integration"')


def _load(name):
    return json.loads((HARVEST / name).read_text())


def _shape(d):
    assert d["authenticated"] is False
    assert [p["pool"] for p in d["pools"]] == ["Python", "Julia", "C/C++/Fortran"]
    names = set()
    for p in d["pools"]:
        assert len(p["repos"]) == 10 or p["fewer_than_10"]
        for r in p["repos"]:
            assert re.fullmatch(r"[0-9a-f]{40}", r["commit_sha"])
            assert r["query"] in [q["query"] for q in p["queries"]]
            names.add(r["full_name"])
    assert len(names) == sum(len(p["repos"]) for p in d["pools"])


def test_source_list_shape():
    d = _load("source_list.json")
    _shape(d)
    assert d["script_sha256"] == TABLE["benchmark/artifact_harvest/source_list.py"]
    assert d["query_version"] == 2
    for p in d["pools"]:
        for q in p["queries"]:
            assert all(ph in q["query"] for ph in V2_PHRASES)
            assert "hyperbolic in:" not in q["query"] and "hyperbolic OR" not in q["query"]


def test_source_list_v1_kept():
    d = _load("source_list_v1.json")
    _shape(d)
    assert d["script_sha256"] == SOURCE_LIST_V1_SCRIPT_SHA256
    for p in d["pools"]:
        for q in p["queries"]:
            assert q["query"].startswith("runge-kutta OR finite-volume OR hyperbolic in:")


def test_excluded_by_v2_matches_the_two_lists():
    v1, v2, ex = _load("source_list_v1.json"), _load("source_list.json"), _load("excluded_by_v2.json")
    assert ex["grep_rule_sha256"] == LATEST["benchmark/artifact_harvest/grep_rule.json"]
    assert ex["source_list_v1_sha256"] == LATEST["benchmark/artifact_harvest/source_list_v1.json"]
    assert ex["source_list_v2_sha256"] == LATEST["benchmark/artifact_harvest/source_list.json"]
    assert ex["script_sha256"] == LATEST["benchmark/artifact_harvest/excluded_by_v2.py"]
    v1_repos = {r["full_name"]: r["commit_sha"] for p in v1["pools"] for r in p["repos"]}
    v2_names = {r["full_name"] for p in v2["pools"] for r in p["repos"]}
    assert {e["full_name"]: e["commit_sha"] for e in ex["excluded"]} == {
        n: sha for n, sha in v1_repos.items() if n not in v2_names}
    for a, b, p in zip(v1["pools"], v2["pools"], ex["pools"], strict=True):
        n1, n2 = [r["full_name"] for r in a["repos"]], [r["full_name"] for r in b["repos"]]
        assert p["dropped_by_v2"] == [x for x in n1 if x not in n2]
        assert p["added_by_v2"] == [x for x in n2 if x not in n1]
    for t in ("T", "L", "S"):
        assert ex["total_hit_lines"][t] == sum(e["hit_lines"][t] for e in ex["excluded"])


def test_the_document_states_the_v1_v2_difference():
    ex = _load("excluded_by_v2.json")
    s1 = section(split(TEXT)[0], 1)
    for p in ex["pools"]:
        for name in p["dropped_by_v2"] + p["added_by_v2"]:
            assert name in s1, name
    for e in ex["excluded"]:
        h, r = e["hit_lines"], e["hit_regions"]
        if any(h.values()):
            assert f"{e['full_name']} has {h['T']} T hit lines in {r['T']} T regions" in s1


# The operators of section 5.2 by family. A family is exercised iff the development cross-check ran one of its
# operators (OPERATORS of benchmark/crosscheck_rk/make_items.py); the table of section 1.5 must say the same.
FAMILIES = {"scale": ("scale_1", "scale_3", "scale_6"), "typo": ("typo_3", "typo_8", "typo_12"),
            "transpose": ("transpose",), "sign": ("sign",), "swap": ("swap",), "drop_stage": ("drop_stage",)}
CROSSCHECK_FAMILY = {"typo3": "typo", "typo8": "typo", "typo12": "typo", "transpose": "transpose", "scale": "scale"}
FAMILY_ROW = re.compile(r"^\s*\| (\w+) \| ([\w, ]+) \| (yes|no) \|")


def test_exercised_families_follow_the_crosscheck():
    tree = ast.parse((ROOT / "benchmark" / "crosscheck_rk" / "make_items.py").read_text())
    ops = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
               and any(getattr(t, "id", None) == "OPERATORS" for t in n.targets))
    exercised = {CROSSCHECK_FAMILY[o] for o in ops}
    body = split(TEXT)[0]
    rows = {}
    for line in section(body, 1).splitlines():
        m = FAMILY_ROW.match(line)
        if m and m[1] in FAMILIES:
            rows[m[1]] = (tuple(x.strip() for x in m[2].split(",")), m[3] == "yes")
    assert set(rows) == set(FAMILIES)
    for fam, (members, yes) in rows.items():
        assert members == FAMILIES[fam]
        assert yes == (fam in exercised), fam
    assert "operators sign, swap, drop_stage" in section(body, 7)


def test_grep_rule_compiles():
    d = json.loads((ROOT / "benchmark" / "artifact_harvest" / "grep_rule.json").read_text())
    assert set(d["match"]["patterns"]) == {"T", "L", "S"}
    for pat in d["match"]["patterns"].values():
        re.compile(pat, re.IGNORECASE)
