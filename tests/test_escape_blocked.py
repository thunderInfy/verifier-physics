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

# (Before the second 2026-12-03 AMEND line 1 read "# Zebra method" and line 5 "okapi(1)": identifiers equal to a
# word of the list, which the tool now refuses everywhere; see test_identifier_equal_to_a_word_refuses.)
SOURCE = (
    "# Zebras method, our notes\n"    # 1
    "const ZEBRA_TAB = [\n"           # 2
    "  0.5 zebra_c\n"                 # 3
    "]\n"                             # 4
    "x = okapi_f(1)*2\n"              # 5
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
                    {"pos": "b[2]", "text": "okapi_f(1)*2", "file": "m.jl", "line": 5, "computed": True,
                     "factors": ["okapi_f(1)", "2"]},
                    {"pos": "c[1]", "text": "1", "file": "m.jl", "line": 3, "computed": False},
                ],
                # (before the third 2026-12-03 AMEND this covered line 1 only; name_in_code, now prose, ties to it)
                "attached_text": [{"file": "m.jl", "lines": [1, 2],
                                   "text": "# Zebras method, our notes\nconst ZEBRA_TAB = ["}],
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
        f"{a}.entries[0].text": {"file": "m.jl", "line": 3},
        f"{a}.entries[1].text": {"file": "m.jl", "line": 5},
        f"{a}.entries[1].factors[0]": {"file": "m.jl", "line": 5},
        f"{a}.attached_text[0].text": {"file": "m.jl", "lines": [1, 2]},
    }
    # name_in_code is prose (third AMEND): it rides on the attached text of its own artifact
    assert m["prose_occurrences"] == [{"json_path": f"{a}.name_in_code", "rides_on": [f"{a}.attached_text[0].text"]}]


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
    assert "m.jl: 4" in capsys.readouterr().out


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
        "artifact_id": "T0001.2", "form": "butcher", "type_T": True, "name_in_code": "okapi_f",
        "file": "m.jl", "lines": [5, 5],
        "entries": [{"pos": "b[1]", "text": "okapi_f(1)*2", "file": "m.jl", "line": 5, "computed": True,
                     "factors": ["okapi_f(1)", "2"]}],
        "remarks": remarks,
    })
    return rec


def test_prose_rides_on_a_verbatim_field_of_its_own_scope(tmp_path, words, capsys):
    # (a) an artifact's remarks and the region's note quote identifiers escaped in that artifact's verbatim fields
    rec = record()
    rec["regions"][0]["note"] = "ZEBRA_TAB is the table"
    rec["regions"][0]["artifacts"][0]["remarks"] = "rows of ZEBRA_TAB are stages; see the Zebras comment"
    p = write(tmp_path, rec)
    assert eb.main(["--words", str(words), str(p)]) == 0
    stored = p.read_text()
    assert json.loads(stored) == rec
    _no_word(stored)
    mtext = (tmp_path / "rec.json.escapes.json").read_text()
    _no_word(mtext)
    m = json.loads(mtext)
    a = "$.regions[0].artifacts[0]"
    assert m["escaped_fields"] == 4 and m["escaped_prose_fields"] == 3
    # (before the third AMEND the note and remarks also rode on name_in_code, then a verbatim field)
    assert m["prose_occurrences"] == [
        {"json_path": "$.regions[0].note", "rides_on": [f"{a}.attached_text[0].text"]},
        {"json_path": f"{a}.name_in_code", "rides_on": [f"{a}.attached_text[0].text"]},
        {"json_path": f"{a}.remarks", "rides_on": [f"{a}.attached_text[0].text"]},
    ]
    capsys.readouterr()
    assert eb.main(["--verify", "--clone", str(_clone(tmp_path)), "--words", str(words), str(p)]) == 0
    out = capsys.readouterr().out
    assert "m.jl: 4" in out and "3 prose field(s)" in out


@pytest.mark.parametrize("with_source", [False, True])
@pytest.mark.parametrize("note", ["near the zebra", "an okapi_x array", "Zebra_TAB"])
def test_prose_without_a_matching_verbatim_field_refuses(tmp_path, words, note, with_source):
    # (b) the guardrail: a blocked substring in prose with no verbatim field holding that identifier. With the
    # source tree (second AMEND) it still refuses: "zebra" is a word of the list, okapi_x and Zebra_TAB are in no
    # source line.
    rec = record()
    rec["regions"][0]["note"] = note
    p = write(tmp_path, rec)
    before = p.read_bytes()
    clone = ["--clone", str(_clone(tmp_path))] if with_source else []
    assert eb.main(["--words", str(words), *clone, str(p)]) == 1
    assert p.read_bytes() == before
    assert not (tmp_path / "rec.json.escapes.json").exists()


def test_prose_without_any_verbatim_field_refuses(tmp_path, words):
    rec = {"repository": "o/r", "commit": "0" * 40,
           "regions": [{"id": "T0001", "outcome": "passover", "reason": "x", "note": "zebra here", "artifacts": []}]}
    p = write(tmp_path, rec)
    assert eb.main(["--words", str(words), str(p)]) == 1
    assert eb.main(["--words", str(words), "--clone", str(_clone(tmp_path)), str(p)]) == 1


def test_prose_tied_to_another_record_refuses(tmp_path, words):
    # (c) record A escapes ZEBRA_TAB in name_in_code; record B quotes it only in prose (no tie; escaped without the
    # source tree, so no line can be cited either)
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
    # verbatim fields do not hold it, so the remarks have no tie to the right line (and, escaped without the source
    # tree, cite none).
    p = write(tmp_path, _second_artifact(record(), "same layout as ZEBRA_TAB"))
    assert eb.main(["--words", str(words), str(p)]) == 1
    # with a tie inside its own artifact it lands, riding only on its own fields (none of artifact 0's)
    p = write(tmp_path, _second_artifact(record(), "okapi_f rows"))
    assert eb.main(["--words", str(words), str(p)]) == 0
    m = json.loads((tmp_path / "rec.json.escapes.json").read_text())
    a1 = "$.regions[0].artifacts[1]"
    assert _prose(m, f"{a1}.remarks") == {"json_path": f"{a1}.remarks",
                                          "rides_on": [f"{a1}.entries[0].text", f"{a1}.entries[0].factors[0]"]}


def _prose(m, jp):
    """The escape-map entry of the prose field jp."""
    (entry,) = [o for o in m["prose_occurrences"] if o["json_path"] == jp]
    return entry


def test_region_note_without_verbatim_fields_of_its_own_refuses(tmp_path, words):
    # (d) a passover region whose note quotes ZEBRA_TAB (e.g. its declaration on another line) has nothing to ride on;
    # without the source tree no line can be cited, so it refuses (with it, see test_untied_prose_cites_a_source_line)
    rec = record()
    rec["regions"].append({"id": "T0002", "outcome": "passover", "reason": "x", "note": "declares ZEBRA_TAB",
                           "artifacts": []})
    assert eb.main(["--words", str(words), str(write(tmp_path, rec))]) == 1


def test_verify_rejects_a_prose_pointer_out_of_scope(tmp_path, words):
    rec = _second_artifact(record(), "okapi_f rows")
    p = write(tmp_path, rec)
    assert eb.main(["--words", str(words), str(p)]) == 0
    clone = str(_clone(tmp_path))
    assert eb.main(["--verify", "--clone", clone, "--words", str(words), str(p)]) == 0
    mp = tmp_path / "rec.json.escapes.json"
    m = json.loads(mp.read_text())
    a1 = "$.regions[0].artifacts[1]"
    po = _prose(m, f"{a1}.remarks")
    assert po["rides_on"] == [f"{a1}.entries[0].text", f"{a1}.entries[0].factors[0]"]
    # a pointer to a verbatim field of another artifact (another source line) is rejected
    po["rides_on"] = ["$.regions[0].artifacts[0].attached_text[0].text"]
    mp.write_text(json.dumps(m))
    assert eb.main(["--verify", "--clone", clone, str(p)]) == 1
    # a pointer to name_in_code is rejected too: since the third AMEND it is prose, not a verbatim field
    po["rides_on"] = [f"{a1}.name_in_code"]
    mp.write_text(json.dumps(m))
    assert eb.main(["--verify", "--clone", clone, str(p)]) == 1
    # in scope and listed, so the structural check passes without --words; with --words the exact tie is recomputed
    po["rides_on"] = [f"{a1}.entries[0].text"]
    mp.write_text(json.dumps(m))
    assert eb.main(["--verify", "--clone", clone, str(p)]) == 0
    assert eb.main(["--verify", "--clone", clone, "--words", str(words), str(p)]) == 1


# ------------------------------------------------------------ untied prose citing a source line (2026-12-03 AMEND,
# second, section 12)

def _passover(rec, note):
    rec["regions"].append({"id": "T0002", "outcome": "passover", "reason": "x", "note": note, "artifacts": []})
    return rec


def test_untied_prose_cites_a_source_line(tmp_path, words, capsys):
    # (a) a passover note quoting ZEBRA_TAB (declared at m.jl:2) cites that line; values unchanged; --verify passes
    rec = _passover(record(), "declares ZEBRA_TAB")
    p = write(tmp_path, rec)
    clone = str(_clone(tmp_path))
    assert eb.main(["--words", str(words), "--clone", clone, str(p)]) == 0
    stored = p.read_text()
    assert json.loads(stored) == rec
    _no_word(stored)
    mtext = (tmp_path / "rec.json.escapes.json").read_text()
    _no_word(mtext)
    m = json.loads(mtext)
    assert m["escaped_fields"] == 4 and m["escaped_prose_fields"] == 2
    a = "$.regions[0].artifacts[0]"
    assert m["prose_occurrences"] == [
        {"json_path": f"{a}.name_in_code", "rides_on": [f"{a}.attached_text[0].text"]},
        {"json_path": "$.regions[1].note", "cited_source": [{"file": "m.jl", "line": 2, "start": 9, "end": 18}]}]
    capsys.readouterr()
    assert eb.main(["--verify", "--clone", clone, "--words", str(words), str(p)]) == 0
    assert "1 prose field(s) tied to them, 1 citing a source line" in capsys.readouterr().out
    assert eb.main(["--verify", "--clone", clone, str(p)]) == 0


def test_prose_mixing_a_tie_and_a_citation(tmp_path, words):
    # artifact 1's remarks: okapi_f rides on its own fields, ZEBRA_TAB (artifact 0's line) is cited at m.jl:2
    rec = _second_artifact(record(), "okapi_f rows, like ZEBRA_TAB")
    p = write(tmp_path, rec)
    clone = str(_clone(tmp_path))
    assert eb.main(["--words", str(words), "--clone", clone, str(p)]) == 0
    m = json.loads((tmp_path / "rec.json.escapes.json").read_text())
    a1 = "$.regions[0].artifacts[1]"
    assert _prose(m, f"{a1}.remarks") == {
        "json_path": f"{a1}.remarks", "rides_on": [f"{a1}.entries[0].text", f"{a1}.entries[0].factors[0]"],
        "cited_source": [{"file": "m.jl", "line": 2, "start": 19, "end": 28}]}
    assert eb.main(["--verify", "--clone", clone, "--words", str(words), str(p)]) == 0


def test_citation_is_the_lowest_line_over_the_named_files(tmp_path, words):
    rec = _passover(record(), "declares ZEBRA_TAB")
    rec["regions"][0]["artifacts"].append({"artifact_id": "T0001.2", "form": "other", "type_T": False,
                                           "name_in_code": None, "file": "n.jl", "lines": [1, 1], "entries": []})
    clone = _clone(tmp_path)
    (clone / "n.jl").write_text("use ZEBRA_TAB\n")
    (clone / "a.jl").write_text("ZEBRA_TAB\n")  # line 1 too, but no field of the record names a.jl
    p = write(tmp_path, rec)
    assert eb.main(["--words", str(words), "--clone", str(clone), str(p)]) == 0
    m = json.loads((tmp_path / "rec.json.escapes.json").read_text())
    assert _prose(m, "$.regions[1].note")["cited_source"] == [{"file": "n.jl", "line": 1, "start": 9, "end": 18}]


def _tamper(tmp_path, **change):
    mp = tmp_path / "rec.json.escapes.json"
    m = json.loads(mp.read_text())
    (po,) = [o for o in m["prose_occurrences"] if "cited_source" in o]
    po["cited_source"][0].update(change)
    mp.write_text(json.dumps(m))


@pytest.mark.parametrize("change", [{"line": 3}, {"line": 99}, {"file": "a.jl"}, {"start": 10}, {"end": 17}])
def test_verify_fails_when_the_cited_line_does_not_hold_the_identifier(tmp_path, words, change):
    # (b)
    p = write(tmp_path, _passover(record(), "declares ZEBRA_TAB"))
    clone = _clone(tmp_path)
    (clone / "a.jl").write_text("ZEBRA_TAB\n")
    assert eb.main(["--words", str(words), "--clone", str(clone), str(p)]) == 0
    assert eb.main(["--verify", "--clone", str(clone), "--words", str(words), str(p)]) == 0
    _tamper(tmp_path, **change)
    assert eb.main(["--verify", "--clone", str(clone), str(p)]) == 1
    assert eb.main(["--verify", "--clone", str(clone), "--words", str(words), str(p)]) == 1


def test_verify_fails_when_the_cited_source_differs(tmp_path, words):
    p = write(tmp_path, _passover(record(), "declares ZEBRA_TAB"))
    assert eb.main(["--words", str(words), "--clone", str(_clone(tmp_path)), str(p)]) == 0
    other = tmp_path / "other"
    other.mkdir()
    (other / "m.jl").write_text(SOURCE.replace("const ZEBRA_TAB = [", "const ZEBRA_TAB2 = ["))
    assert eb.main(["--verify", "--clone", str(other), str(p)]) == 1


def test_verify_with_words_requires_the_mechanical_citation(tmp_path, words):
    # a line further down that also holds the identifier passes the plain source check but is not the first line
    source = SOURCE + "y = ZEBRA_TAB\n"   # 6
    rec = _passover(record(), "declares ZEBRA_TAB")
    p = write(tmp_path, rec)
    clone = str(_clone(tmp_path, source))
    assert eb.main(["--words", str(words), "--clone", clone, str(p)]) == 0
    _tamper(tmp_path, line=6)
    assert eb.main(["--verify", "--clone", clone, str(p)]) == 0
    assert eb.main(["--verify", "--clone", clone, "--words", str(words), str(p)]) == 1


ZEBRA_SOURCE = SOURCE.replace("# Zebras method", "# Zebra method")


@pytest.mark.parametrize("case", ["verbatim", "tied", "untied"])
def test_identifier_equal_to_a_word_refuses(tmp_path, words, case):
    # (c) an identifier that IS a word of the list (case-insensitive) is decided by hand: refused in a verbatim field,
    # in prose tied to it, and in untied prose even when the source holds it
    rec = record()
    art = rec["regions"][0]["artifacts"][0]
    if case in ("verbatim", "tied"):
        art["attached_text"][0]["text"] = "# Zebra method, our notes\nconst ZEBRA_TAB = ["
    if case == "tied":
        art["remarks"] = "see the Zebra comment"
    if case == "untied":
        _passover(rec, "the Zebra method")
    p = write(tmp_path, rec)
    before = p.read_bytes()
    clone = str(_clone(tmp_path, ZEBRA_SOURCE))
    assert eb.main(["--words", str(words), str(p)]) == 1
    assert eb.main(["--words", str(words), "--clone", clone, str(p)]) == 1
    assert p.read_bytes() == before
    assert not (tmp_path / "rec.json.escapes.json").exists()


@pytest.mark.parametrize("note", ["declares ZEBRA_TABS", "declares OKAPI_G"])
def test_untied_prose_found_in_no_named_file_refuses(tmp_path, words, note):
    # (d) not in any line of the files the record names (OKAPI_G is only in a file the record does not name)
    clone = _clone(tmp_path)
    (clone / "a.jl").write_text("OKAPI_G = 1\n")
    p = write(tmp_path, _passover(record(), note))
    before = p.read_bytes()
    assert eb.main(["--words", str(words), "--clone", str(clone), str(p)]) == 1
    assert p.read_bytes() == before
    assert not (tmp_path / "rec.json.escapes.json").exists()


def test_citation_matches_whole_identifiers_only(tmp_path, words):
    # ZEBRA_T occurs only inside ZEBRA_TAB: that is not an occurrence of the identifier ZEBRA_T
    p = write(tmp_path, _passover(record(), "declares ZEBRA_T"))
    assert eb.main(["--words", str(words), "--clone", str(_clone(tmp_path)), str(p)]) == 1


# ------------------------------------------------------------ name_in_code is prose (2026-12-03 AMEND, third,
# section 12): tied to a verbatim field of its own artifact, or citing a source line; never checked verbatim

def test_joined_name_in_code_rides_on_its_artifact(tmp_path, words, capsys):
    # two source names joined with " / " (a string the source does not hold): each identifier ties to a verbatim
    # field of the same artifact, so it escapes without the source tree and --verify passes
    rec = record()
    a = "$.regions[0].artifacts[0]"
    rec["regions"][0]["artifacts"][0]["name_in_code"] = "ZEBRA_TAB / okapi_f"
    p = write(tmp_path, rec)
    assert eb.main(["--words", str(words), str(p)]) == 0
    assert json.loads(p.read_text()) == rec
    m = json.loads((tmp_path / "rec.json.escapes.json").read_text())
    assert f"{a}.name_in_code" not in {o["json_path"] for o in m["occurrences"]}
    assert _prose(m, f"{a}.name_in_code") == {
        "json_path": f"{a}.name_in_code",
        "rides_on": [f"{a}.entries[1].text", f"{a}.entries[1].factors[0]", f"{a}.attached_text[0].text"]}
    capsys.readouterr()
    assert eb.main(["--verify", "--clone", str(_clone(tmp_path)), "--words", str(words), str(p)]) == 0
    assert "m.jl: 4" in capsys.readouterr().out


def test_untied_name_in_code_cites_a_source_line(tmp_path, words):
    # an artifact whose own verbatim fields do not hold its name: it cites the lowest source line holding it
    rec = record()
    rec["regions"][0]["artifacts"][0].update(attached_text=[], name_in_code="ZEBRA_TAB / okapi_f")
    a = "$.regions[0].artifacts[0]"
    p = write(tmp_path, rec)
    before = p.read_bytes()
    assert eb.main(["--words", str(words), str(p)]) == 1  # no tie for ZEBRA_TAB, and no source tree to cite
    assert p.read_bytes() == before
    clone = str(_clone(tmp_path))
    assert eb.main(["--words", str(words), "--clone", clone, str(p)]) == 0
    m = json.loads((tmp_path / "rec.json.escapes.json").read_text())
    assert _prose(m, f"{a}.name_in_code") == {
        "json_path": f"{a}.name_in_code", "rides_on": [f"{a}.entries[1].text", f"{a}.entries[1].factors[0]"],
        "cited_source": [{"file": "m.jl", "line": 2, "start": 0, "end": 9}]}
    assert eb.main(["--verify", "--clone", clone, "--words", str(words), str(p)]) == 0


@pytest.mark.parametrize("name", ["ZEBRA_TABX / okapi_f", "Zebra", "okapi_f / ZEBRA"])
def test_name_in_code_without_tie_or_source_line_refuses(tmp_path, words, name):
    # ZEBRA_TABX is on no source line; Zebra and ZEBRA are words of the list (decided by hand)
    rec = record()
    rec["regions"][0]["artifacts"][0]["name_in_code"] = name
    p = write(tmp_path, rec)
    before = p.read_bytes()
    assert eb.main(["--words", str(words), "--clone", str(_clone(tmp_path)), str(p)]) == 1
    assert p.read_bytes() == before
    assert not (tmp_path / "rec.json.escapes.json").exists()
