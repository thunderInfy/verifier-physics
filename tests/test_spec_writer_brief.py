"""The brief of the spec writer of the later readings, and the files a spec writer is given.

benchmark/READING_POLICY_PREREG.md, section 11, records in its follow-up lines the sha256 of the brief
(benchmark/later_readings/spec_writer_brief.md), of every file a spec writer is given, of the scorer and of the
key file. This file holds those hashes to the tree, the list to the list of tests/test_writer_files.py, and the
brief to the files it speaks for: the rule file (which relations can be recorded), the policy (the table it
quotes), the runner (the shape of the bundle, the reason codes, the notes). No item of an outside set is opened
or printed here; the names of the sets are read by the functions of tests/test_writer_files.py and never shown.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "benchmark"
LATER = BENCH / "later_readings"
PREREG = BENCH / "READING_POLICY_PREREG.md"
BRIEF = "benchmark/later_readings/spec_writer_brief.md"
SCORER = "benchmark/run_later.py"
KEY_FILE = "benchmark/later_readings/spec_keys.json"
GONE = [f"schemes/{n}.json" for n in (                                          # off the list since 2026-12-17
    "burgers-engquist-osher", "burgers-lax-friedrichs", "burgers-roe-harten-fix", "burgers-rusanov",
    "broken-burgers-nonconservative", "broken-burgers-roe-no-entropy-fix", "broken-burgers-rusanov-wide-cfl",
    "broken-burgers-scaled-flux")]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


W = _load("writer_files_for_the_brief", ROOT / "tests" / "test_writer_files.py")
L = _load("run_later_for_the_brief", BENCH / "run_later.py")
RULE = json.loads((LATER / "carry_rule.json").read_text())
TEXT = (ROOT / BRIEF).read_text()


def sha(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def recorded() -> dict:
    """{path: sha256} as the runner reads the protocol section: the marked block and the follow-up lines."""
    return L.recorded_hashes(ROOT, {"hashes_in": "benchmark/READING_POLICY_PREREG.md"})


def writer_files() -> list[str]:
    return [str(p.relative_to(ROOT)) for p in W.files_of(W.WRITER_FILES)]


def json_blocks() -> list:
    return [json.loads(b) for b in re.findall(r"```json\n(.*?)```", TEXT, flags=re.S)]


# ---------------------------------------------------------------- the hashes of section 11

def test_the_brief_and_every_file_a_spec_writer_is_given_have_the_hash_of_section_11():
    rec, files = recorded(), writer_files()
    assert len(files) == 47 and len([f for f in files if f.startswith("schemes/")]) == 43   # 55/51 before 2026-12-17
    for rel in (BRIEF, *files):
        assert rel in rec, f"section 11 records no sha256 for {rel}"
        assert rec[rel] == sha(rel), f"{rel} changed: a change needs a new dated follow-up line in section 11"


def test_the_scorer_and_the_key_file_have_the_hash_of_section_11():
    rec = recorded()
    for rel in (SCORER, KEY_FILE):
        assert rec.get(rel) == sha(rel), f"{rel} changed: a change needs a new dated follow-up line in section 11"


def test_the_line_of_section_11_lists_the_writers_files_and_no_other():
    block = PREREG.read_text().split("<!-- later-readings-followup:begin -->", 1)[1]
    block = " ".join(block.split("<!-- later-readings-followup:end -->", 1)[0].split())
    line = block.split("**The brief of the spec writer and the files a spec writer is given.**", 1)[1]
    line = line.split(" - 2026-11-30", 1)[0]                                     # that line, not the later ones
    listed = [path for path, _ in L.FOLLOW_UP.findall(line)]
    assert len(listed) == len(set(listed))
    # the two format documents have their hash in the line on the documents, above this one; the line of
    # 2026-12-17 takes the eight Burgers examples off the list (they are generated from specs/burgers.json now)
    assert set(listed) == ({BRIEF, *writer_files()} - set(W.FORMAT_DOCS)) | set(GONE)
    assert all(doc in recorded() for doc in W.FORMAT_DOCS)
    later = block.split("2026-12-17, a change of bookkeeping only", 1)[1]
    assert all(f"`{Path(p).name}`" in later and not (ROOT / p).exists() for p in GONE)


def test_the_writers_list_holds_no_path_under_an_outside_set_and_no_code_of_the_checker():
    files = writer_files()
    assert not [f for f in files if f.startswith("benchmark/") or "outside" in f]
    assert not [f for f in files if f.startswith("physverify/") or f.endswith((".py", ".lean"))]
    assert {Path(f).suffix for f in files} == {".md", ".json"}
    assert {f.split("/")[0] for f in files} == {"docs", "schemes"}
    # what the brief says is in the folder is the list, and it names nothing else under docs/
    for entry in W.WRITER_FILES:
        assert f"`{entry}`" in TEXT, entry
    assert set(re.findall(r"`(docs/[^`]+)`", TEXT)) == {e for e in W.WRITER_FILES if e.startswith("docs/")}
    for path, _ in W.EXCLUDED:
        assert path not in TEXT
    assert "docs/schemes.md" not in TEXT and "physverify" not in TEXT


# ---------------------------------------------------------------- what the brief may not say

def test_the_brief_names_no_item_no_source_and_no_spec_file_of_an_outside_set():
    names, _ = W.matched_names()
    found = [number for number, line in enumerate(TEXT.splitlines(), 1)
             if any(re.search(r"(?<![A-Za-z0-9_])" + re.escape(n) + r"(?![A-Za-z0-9_])", line) for n in names)]
    assert not found, found                                                      # line numbers; never the name
    assert not re.search(r"outside_v?\d|outside/", TEXT)


def test_the_brief_has_the_rules_of_the_sandbox_and_does_not_ask_for_hesitations():
    low = TEXT.lower()
    for sentence in ("Do not use the network in any way", "Do not look for the source of a sentence.",
                     "Do not try to read, list or search anything outside your working folder.",
                     "Do not start another session or hand items to a helper session."):
        assert sentence in TEXT, sentence
    reader = (LATER / "reader_brief_v3.md").read_text()
    for sentence in ("Do not use the network in any way: no URL, no web search, no download, no package installation,"
                     " no command that opens a connection.",
                     "Do not try to read, list or search anything outside your working folder."):
        assert " ".join(sentence.split()) in " ".join(reader.split())            # the reader brief's own words
        assert " ".join(sentence.split()) in " ".join(TEXT.split())
    # the output field for defects of the documents: its name and its wording
    assert "`document_gaps`" in TEXT and "defects of the DOCUMENT" in TEXT
    for word in ("hesitat", "guess", "unsure", "uncertain", "expected value", "git", "repository", "prereg"):
        assert word not in low, word
    # numbers: the rule, and the brief itself writes none with an exponent
    assert "Write numbers as fractions or short decimals; no exponent notation" in TEXT
    assert not re.search(r"\d[eE][-+]?\d", TEXT)
    assert "You cannot run the checker" in TEXT
    assert "specs.json" in TEXT


# ---------------------------------------------------------------- the brief against the files it speaks for

def test_the_table_of_cfl_values_is_quoted_from_the_policy():
    policy = (BENCH / "READING_POLICY.md").read_text()
    table = TEXT.split("By this table, first match", 1)[1].split("If no row matches", 1)[0]
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in table.splitlines()
            if ln.strip().startswith("|") and "---" not in ln and "wording" not in ln]
    assert len(rows) == 5
    for wording, value in rows:
        assert f"| {wording} | {value} |" in policy, value
    flat = " ".join(TEXT.split())
    rule_14 = " ".join(policy.split("\n1.4 If no row of 1.3 matches: ", 1)[1].split("The reader does", 1)[0].split())
    assert rule_14 in flat
    values = set(re.findall(r"`([a-z_]+)`", table)) | {"not_applicable", "unstated"}
    assert values == set(L.schema.QUANTIFIER["cfl"])


def test_the_vocabulary_of_the_brief_is_the_rule_files_and_the_runners():
    for word in (*RULE["relations"], *(w for w in RULE["spec_cfl"] if w != "any")):
        assert f"- `{word}`: " in TEXT, word
    reasons = re.findall(r"^- `([a-z-]+)`: ", TEXT.split("## Reason codes", 1)[1].split("## ", 1)[0], flags=re.M)
    assert reasons == list(L.REASONS[:3]) and L.REASONS[3] == "spec-invalid" and "spec-invalid" not in TEXT
    for note in L.WRITER_NOTES:
        assert f'"{note}"' in TEXT, note
    assert L.CFL_WITH == "cfl_with_hypotheses" and f"`{L.CFL_WITH}`" in TEXT
    # the classes of the slot values, as the brief lists them, are the file's
    listed = TEXT.split("The class of a slot value:", 1)[1].split("A universal or existential set", 1)[0]
    for slot, classes in RULE["classes"].items():
        line = " ".join(next(part for part in listed.split("\n- ") if part.startswith(slot + ":")).split())
        got = {}
        for group in line.split(": ", 1)[1].split(";"):
            values, cls = group.rsplit("=", 1)
            got.update({v: cls.strip() for v in re.findall(r"`([a-z_]+)`", values)})
        assert got == classes, slot


def test_the_table_of_relations_that_can_be_recorded_is_the_error_rows_of_the_rule_file():
    table = TEXT.split("<!-- admissible:begin -->", 1)[1].split("<!-- admissible:end -->", 1)[0]
    can = {}
    for ln in table.splitlines():
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) == 3 and "---" not in ln and cells[0] != "class":
            for spec_cfl in cells[1].split(","):
                assert (cells[0], spec_cfl.strip()) not in can
                can[cells[0], spec_cfl.strip()] = set(re.findall(r"`([a-z]+)`", cells[2]))
    # every row of the file: (class, spec_cfl, relation) is an input error exactly where the brief leaves it out,
    # under both polarities, for both verdicts and in every slot that has the class
    seen = set()
    for row in RULE["rows"]:
        key = (row["class"], row["spec_cfl"])
        assert key in can, key
        assert (row["relation"] in can[key]) == (not row.get("error", False)), (row["polarity"], row["slot"], *key,
                                                                               row["relation"], row["verdict"])
        seen.add(key)
    # every pair of the brief is a pair of the file: `neither` is a class of the cfl slot only, so it has no `any`
    assert seen == set(can)
    assert len(RULE["rows"]) == 528


def test_the_worked_entry_of_the_brief_is_a_bundle_the_runner_takes():
    shape, worked = json_blocks()
    assert set(shape) == set(worked) == {"reader", "readings_sha256", "entries", "specs", "document_gaps"}
    assert set(shape["entries"][0]) == {"id", "claim", "kind", "spec", "relations", L.CFL_WITH}
    assert set(shape["entries"][1]) == {"id", "claim", "kind", "reason"} and shape["entries"][1]["reason"] in L.REASONS
    entry, = worked["entries"]
    # the reading the brief describes for its invented sentence, and the kind layer B gives it
    claim = {"scope": "instance", "class_family": "linear_scheme", "instance_name": "upwind",
             "class_params": {"time": "explicit", "problem": "linear_advection", "dimension": 1},
             "property": "stability", "property_params": {"sense": "unspecified"},
             "quantifier": {"scheme": "single", "cfl": "universal_range", "params": "none", "data": "universal"},
             "polarity": "positive", "direction": "sufficient", "hypotheses": ["cfl_bound"], "alternative": [],
             "sub_checks": []}
    for slot, value in claim["quantifier"].items():
        assert f"{slot} `{value}`" in " ".join(TEXT.split()), slot
    readings = {"items": [{"id": entry["id"], "claims": [claim]}]}
    assert L.layer_b.lookup(claim)["kind"] == entry["kind"] == "von_neumann_stable_under_cfl"
    worked["readings_sha256"] = "0" * 64
    assert L.bundle_errors(worked, readings, "r1", "0" * 64) == []               # `document_gaps` is not refused
    assert L.rule_errors(RULE) == [] and L.rule_input_errors(RULE, worked, readings) == []
    # the spec carries only keys of its kind, and no undeclared symbol
    keys = json.loads((ROOT / KEY_FILE).read_text())
    body = worked["specs"][entry["spec"]]
    assert L.key_errors(keys, body, [entry["kind"]]) == []
    assert "named_claims" not in body and set(body["params"]) == {"a"}
    assert set(re.findall(r"[A-Za-z_]\w*", body["pde"]["flux"] + " " + body["scheme"]["numerical_flux"])) == {"a", "u", "uL"}
    # the same entry with a relation the brief's table leaves out is an input error of the rule file
    bad = json.loads(json.dumps(worked))
    bad["entries"][0]["relations"]["alone"]["scheme"] = "narrowed"
    assert L.rule_input_errors(RULE, bad, readings)


# ---------------------------------------------------------------- the brief of the repair session

REPAIR_BRIEF = "benchmark/later_readings/repair_brief.md"


def test_the_repair_brief_has_the_hash_of_section_11_and_the_rules_of_the_sandbox():
    assert recorded().get(REPAIR_BRIEF) == sha(REPAIR_BRIEF), \
        f"{REPAIR_BRIEF} changed: a change needs a new dated follow-up line in section 11"
    text = (ROOT / REPAIR_BRIEF).read_text()
    flat, low = " ".join(text.split()), text.lower()
    for sentence in ("Do not use the network in any way: no URL, no web search, no download, no package installation,"
                     " no command that opens a connection.",
                     "Do not try to read, list or search anything outside your working folder.",
                     "Do not start another session or hand items to a helper session.",
                     "Do not look for the source of a sentence."):
        assert sentence in flat, sentence
    # the shape is the runner's repair bundle: the two hashes and `specs`, no entries
    shape, = [json.loads(b) for b in re.findall(r"```json\n(.*?)```", text, flags=re.S)]
    assert set(shape) == {"reader", "repairs_sha256", "validation_sha256", "specs"}
    bundle = {"specs": {"a": {}, "b": {}}}
    validation = {"specs": {"a": L.OK, "b": ["an error"]}}
    good = {**shape, "repairs_sha256": "1", "validation_sha256": "2", "specs": {"b": {}}}
    assert L.repair_errors(good, bundle, "1", validation, "2") == []
    assert L.repair_errors({**good, "specs": {"a": {}}}, bundle, "1", validation, "2")    # a valid first draft
    # nothing about items, sets or verdicts beyond the two files; no exponent notation
    names, _ = W.matched_names()
    assert not [n for n in names if re.search(r"(?<![A-Za-z0-9_])" + re.escape(n) + r"(?![A-Za-z0-9_])", text)]
    assert not re.search(r"outside_v?\d|outside/", text)
    assert not re.search(r"\d[eE][-+]?\d", text)
    for word in ("expected value", "git", "repository", "prereg", "docs/", "view_", "readings_"):
        assert word not in low, word
