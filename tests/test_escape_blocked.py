"""benchmark/artifact_harvest/escape_blocked.py on synthetic records, with a made-up word list ("zebra", "okapi")
given through a temporary file."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("escape_blocked",
                                              ROOT / "benchmark" / "artifact_harvest" / "escape_blocked.py")
eb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eb)

SOURCE = (
    "# Zebra method, our notes\n"     # 1
    "const ZEBRA_TAB = [\n"           # 2
    "  0.5 zebra_c\n"                 # 3
    "]\n"                             # 4
    "x = okapi(1)*2\n"                # 5
)


def record():
    return {
        "repository": "o/r", "commit": "0" * 40,
        "regions": [{
            "id": "T0001", "outcome": "artifacts", "reason": None, "note": "layout only",
            "artifacts": [{
                "artifact_id": "T0001.1", "form": "butcher", "type_T": True, "name_in_code": "ZEBRA_TAB",
                "file": "m.jl", "lines": [2, 4],
                "entries": [
                    {"pos": "b[1]", "text": "0.5 zebra_c", "file": "m.jl", "line": 3, "computed": True},
                    {"pos": "b[2]", "text": "okapi(1)*2", "file": "m.jl", "line": 5, "computed": True,
                     "factors": ["okapi(1)", "2"]},
                    {"pos": "c[1]", "text": "1", "file": "m.jl", "line": 3, "computed": False},
                ],
                "attached_text": [{"file": "m.jl", "lines": [1, 1], "text": "# Zebra method, our notes"}],
                "remarks": "rows are stages",
            }],
        }],
    }


@pytest.fixture
def words(tmp_path):
    p = tmp_path / "words.txt"
    p.write_text("# made-up list\nzebra\n\nOKAPI\n")
    return p


def write(tmp_path, rec, indent=1):
    p = tmp_path / "rec.json"
    p.write_text(json.dumps(rec, indent=indent) + "\n")
    return p


def test_escapes_parse_equal_and_no_word_stored(tmp_path, words):
    p = write(tmp_path, record())
    before = p.read_bytes()
    assert eb.main(["--words", str(words), str(p)]) == 0
    stored = p.read_text()
    assert json.loads(stored) == record()
    low = stored.lower()
    assert "zebra" not in low and "okapi" not in low
    assert "\\u" in stored
    # only the affected string tokens changed: unaffected lines are byte-identical
    assert [ln for ln in before.decode().splitlines() if "zebra" not in ln.lower() and "okapi" not in ln.lower()] == \
        [ln for ln in stored.splitlines() if "\\u" not in ln]
    m = json.loads((tmp_path / "rec.json.escapes.json").read_text())
    text = (tmp_path / "rec.json.escapes.json").read_text().lower()
    assert "zebra" not in text and "okapi" not in text
    assert m["original_sha256"] == eb.sha(before) and m["stored_sha256"] == eb.sha(p.read_bytes())
    got = {o["json_path"]: {k: v for k, v in o.items() if k != "json_path"} for o in m["occurrences"]}
    a = "$.regions[0].artifacts[0]"
    assert got == {
        f"{a}.name_in_code": {"file": "m.jl", "lines": [2, 4]},
        f"{a}.entries[0].text": {"file": "m.jl", "line": 3},
        f"{a}.entries[1].text": {"file": "m.jl", "line": 5},
        f"{a}.entries[1].factors[0]": {"file": "m.jl", "line": 5},
        f"{a}.attached_text[0].text": {"file": "m.jl", "lines": [1, 1]},
    }


def test_compact_json_and_out_option(tmp_path, words):
    p = tmp_path / "in.json"
    p.write_text(json.dumps(record(), separators=(",", ":")))
    out = tmp_path / "out.json"
    assert eb.main(["--words", str(words), str(p), "--out", str(out)]) == 0
    assert json.loads(out.read_text()) == record()
    assert p.read_text() == json.dumps(record(), separators=(",", ":"))  # input untouched
    assert (tmp_path / "out.json.escapes.json").exists()


@pytest.mark.parametrize("mutate", [
    lambda r: r["regions"][0].__setitem__("note", "near the zebra"),
    # (before the 2026-12-03 AMEND this case was "Zebra layout", which now ties to attached_text's "Zebra"; see
    # test_prose_rides_on_a_verbatim_field_of_its_own_scope) "ZEBRA" is not an identifier any verbatim field holds:
    lambda r: r["regions"][0]["artifacts"][0].__setitem__("remarks", "a ZEBRA layout"),
    lambda r: r["regions"][0]["artifacts"][0].__setitem__("file", "zebra/m.jl"),
    lambda r: r["regions"][0]["artifacts"][0].__setitem__("file", "ZEBRA_TAB.jl"),
    lambda r: r["regions"][0]["artifacts"][0].__setitem__("via_name", {"name": "ZEBRA_TAB", "file": "m.jl"}),
    lambda r: r["regions"][0].__setitem__("zebra_key", 1),
    lambda r: r.__setitem__("okapi", None),
])
def test_refuses_outside_the_verbatim_fields(tmp_path, words, mutate):
    rec = record()
    mutate(rec)
    p = write(tmp_path, rec)
    before = p.read_bytes()
    assert eb.main(["--words", str(words), str(p)]) == 1
    assert p.read_bytes() == before
    assert not (tmp_path / "rec.json.escapes.json").exists()


def test_escape_token_handles_overlaps_and_suffix_tricks():
    w = ["zebra", "bra"]
    tok = eb.escape_token("zebrabra", w)
    assert json.loads(tok) == "zebrabra" and not eb.hits(tok, w)


def _clone(tmp_path, source=SOURCE):
    d = tmp_path / "clone"
    d.mkdir()
    (d / "m.jl").write_text(source)
    return d


def test_verify_against_a_source_tree(tmp_path, words, capsys):
    p = write(tmp_path, record())
    assert eb.main(["--words", str(words), str(p)]) == 0
    clone = _clone(tmp_path)
    capsys.readouterr()
    assert eb.main(["--verify", "--clone", str(clone), "--words", str(words), str(p)]) == 0
    assert "m.jl: 5" in capsys.readouterr().out


def test_verify_fails_when_the_line_is_wrong(tmp_path, words):
    rec = record()
    rec["regions"][0]["artifacts"][0]["entries"][0]["line"] = 4
    p = write(tmp_path, rec)
    assert eb.main(["--words", str(words), str(p)]) == 0
    assert eb.main(["--verify", "--clone", str(_clone(tmp_path)), str(p)]) == 1


def test_verify_fails_on_a_changed_stored_file(tmp_path, words):
    p = write(tmp_path, record())
    assert eb.main(["--words", str(words), str(p)]) == 0
    p.write_text(p.read_text() + " ")
    assert eb.main(["--verify", "--clone", str(_clone(tmp_path)), str(p)]) == 1


def test_verify_fails_when_the_source_differs(tmp_path, words):
    p = write(tmp_path, record())
    assert eb.main(["--words", str(words), str(p)]) == 0
    clone = _clone(tmp_path, SOURCE.replace("zebra_c", "zebra_d"))
    assert eb.main(["--verify", "--clone", str(clone), str(p)]) == 1


# ------------------------------------------------------------ prose fields (2026-12-03 AMEND, section 12)

def _no_word(text: str) -> None:
    low = text.lower()
    assert "zebra" not in low and "okapi" not in low


def _second_artifact(rec, remarks):
    """A second artifact on another source line (m.jl:5) whose verbatim fields hold okapi (m.jl:5), not ZEBRA_TAB."""
    rec["regions"][0]["artifacts"].append({
        "artifact_id": "T0001.2", "form": "butcher", "type_T": True, "name_in_code": "okapi",
        "file": "m.jl", "lines": [5, 5],
        "entries": [{"pos": "b[1]", "text": "okapi(1)*2", "file": "m.jl", "line": 5, "computed": True}],
        "remarks": remarks,
    })
    return rec


def test_prose_rides_on_a_verbatim_field_of_its_own_scope(tmp_path, words, capsys):
    # (a) an artifact's remarks and the region's note quote identifiers escaped in that artifact's verbatim fields
    rec = record()
    rec["regions"][0]["note"] = "ZEBRA_TAB is the table"
    rec["regions"][0]["artifacts"][0]["remarks"] = "rows of ZEBRA_TAB are stages; see the Zebra comment"
    p = write(tmp_path, rec)
    assert eb.main(["--words", str(words), str(p)]) == 0
    stored = p.read_text()
    assert json.loads(stored) == rec
    _no_word(stored)
    mtext = (tmp_path / "rec.json.escapes.json").read_text()
    _no_word(mtext)
    m = json.loads(mtext)
    a = "$.regions[0].artifacts[0]"
    assert m["escaped_fields"] == 5 and m["escaped_prose_fields"] == 2
    assert m["prose_occurrences"] == [
        {"json_path": "$.regions[0].note", "rides_on": [f"{a}.name_in_code"]},
        {"json_path": f"{a}.remarks", "rides_on": [f"{a}.name_in_code", f"{a}.attached_text[0].text"]},
    ]
    capsys.readouterr()
    assert eb.main(["--verify", "--clone", str(_clone(tmp_path)), "--words", str(words), str(p)]) == 0
    out = capsys.readouterr().out
    assert "m.jl: 5" in out and "2 prose field(s)" in out


@pytest.mark.parametrize("note", ["near the zebra", "an okapi_x array", "Zebra_TAB"])
def test_prose_without_a_matching_verbatim_field_refuses(tmp_path, words, note):
    # (b) the guardrail: a blocked substring in prose with no verbatim field holding that identifier
    rec = record()
    rec["regions"][0]["note"] = note
    p = write(tmp_path, rec)
    before = p.read_bytes()
    assert eb.main(["--words", str(words), str(p)]) == 1
    assert p.read_bytes() == before
    assert not (tmp_path / "rec.json.escapes.json").exists()


def test_prose_without_any_verbatim_field_refuses(tmp_path, words):
    rec = {"repository": "o/r", "commit": "0" * 40,
           "regions": [{"id": "T0001", "outcome": "passover", "reason": "x", "note": "zebra here", "artifacts": []}]}
    assert eb.main(["--words", str(words), str(write(tmp_path, rec))]) == 1


def test_prose_tied_to_another_record_refuses(tmp_path, words):
    # (c) record A escapes ZEBRA_TAB in name_in_code; record B quotes it only in prose
    a = tmp_path / "a"
    a.mkdir()
    assert eb.main(["--words", str(words), str(write(a, record()))]) == 0
    rec = record()
    art = rec["regions"][0]["artifacts"][0]
    art.update(name_in_code=None, entries=[], attached_text=[], remarks="same layout as ZEBRA_TAB in record A")
    b = tmp_path / "b"
    b.mkdir()
    p = write(b, rec)
    assert eb.main(["--words", str(words), str(p)]) == 1
    assert not (b / "rec.json.escapes.json").exists()


def test_prose_tied_to_another_source_line_refuses(tmp_path, words):
    # (d) ZEBRA_TAB is escaped in artifact 0 (m.jl:2-4). Artifact 1 (m.jl:5) quotes it in its remarks: its own
    # verbatim fields do not hold it, so the remarks have no tie to the right line.
    p = write(tmp_path, _second_artifact(record(), "same layout as ZEBRA_TAB"))
    assert eb.main(["--words", str(words), str(p)]) == 1
    # with a tie inside its own artifact it lands, riding only on its own fields (none of artifact 0's)
    p = write(tmp_path, _second_artifact(record(), "okapi rows"))
    assert eb.main(["--words", str(words), str(p)]) == 0
    m = json.loads((tmp_path / "rec.json.escapes.json").read_text())
    a1 = "$.regions[0].artifacts[1]"
    assert m["prose_occurrences"] == [{"json_path": f"{a1}.remarks",
                                       "rides_on": [f"{a1}.name_in_code", f"{a1}.entries[0].text"]}]


def test_region_note_without_verbatim_fields_of_its_own_refuses(tmp_path, words):
    # (d) a passover region whose note quotes ZEBRA_TAB (e.g. its declaration on another line) has nothing to ride on
    rec = record()
    rec["regions"].append({"id": "T0002", "outcome": "passover", "reason": "x", "note": "declares ZEBRA_TAB",
                           "artifacts": []})
    assert eb.main(["--words", str(words), str(write(tmp_path, rec))]) == 1


def test_verify_rejects_a_prose_pointer_out_of_scope(tmp_path, words):
    rec = _second_artifact(record(), "okapi rows")
    p = write(tmp_path, rec)
    assert eb.main(["--words", str(words), str(p)]) == 0
    clone = str(_clone(tmp_path))
    assert eb.main(["--verify", "--clone", clone, "--words", str(words), str(p)]) == 0
    mp = tmp_path / "rec.json.escapes.json"
    m = json.loads(mp.read_text())
    a1 = "$.regions[0].artifacts[1]"
    assert m["prose_occurrences"][0]["rides_on"] == [f"{a1}.name_in_code", f"{a1}.entries[0].text"]
    # a pointer to a verbatim field of another artifact (another source line) is rejected
    m["prose_occurrences"][0]["rides_on"] = ["$.regions[0].artifacts[0].name_in_code"]
    mp.write_text(json.dumps(m))
    assert eb.main(["--verify", "--clone", clone, str(p)]) == 1
    # in scope and listed, so the structural check passes without --words; with --words the exact tie is recomputed
    m["prose_occurrences"][0]["rides_on"] = [f"{a1}.entries[0].text"]
    mp.write_text(json.dumps(m))
    assert eb.main(["--verify", "--clone", clone, str(p)]) == 0
    assert eb.main(["--verify", "--clone", clone, "--words", str(words), str(p)]) == 1
