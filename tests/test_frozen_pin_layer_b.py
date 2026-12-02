"""A frozen pin is checked against the layer-B table and the key file of its pin (section 11 of
benchmark/READING_POLICY_PREREG.md, the line of 2026-12-02 on it; benchmark/run_later.py, `LAYER_B_AT_PIN`,
`table_at_pin`, `SPEC_KEYS_AT_PIN`).

Before that line `--check` of the v4 pin failed on main once rows B35 and B36 were added: the runner recomputed the
candidate kinds with the rows as they are now. Counts and pass/fail only: no item id, claim text or source is read
out or printed here.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmark"
LATER = BENCH / "later_readings"
V3, V4, DEV = LATER / "REREAD_PIN.md", LATER / "V4_PIN.md", LATER / "DEV_PIN.md"
READERS = ("r1", "r2")
# the commits each frozen layer-B copy was made at (section 11): reading_layer_b.py there is the table of the pin
MADE_AT = {"v3": "972865f", "v4": "357d1ed"}
TABLE_AT_PIN = {"v3": "dee73bdd", "v4": "52ebb6cf"}


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = _load("run_later_for_frozen_pins", BENCH / "run_later.py")


def have(commit: str) -> bool:
    return subprocess.run(["git", "cat-file", "-e", commit + "^{commit}"], cwd=ROOT, capture_output=True).returncode == 0


needs_history = pytest.mark.skipif(not all(have(c) for c in (*MADE_AT.values(), "49ecde2", "dbcf669", "2649aa8")),
                                   reason="the pin commits are not in this checkout (shallow clone)")
PINS = [(V3, None), (V4, None), (DEV, "v3"), (DEV, "v4")]


def check(path: Path, part: str | None) -> dict:
    return L.checks(ROOT, path, L.load_pin(path, part), "check")


@needs_history
@pytest.mark.parametrize("path, part", PINS, ids=["v3-pin", "v4-pin", "dev-v3", "dev-v4"])
def test_check_passes_for_every_pin_on_the_tree(path, part):
    got = check(path, part)
    assert set(got["readings"]) == set(READERS)
    pin = L.load_pin(path, part)
    if path == V4:
        assert set(got["bundles"]) == set(READERS)                 # both bundles pass against the table of the pin
    if path == V3:
        assert L.no_kind(ROOT, pin) is not None                     # set 3's record: no claim has a kind at its pin
    if path == DEV:
        assert L.no_kind(ROOT, pin) is None                         # the dev rerun: claims have kinds today
        # every dev bundle in the tree (none before the writers, all four after) passes the bundle check against
        # the table as it is now, the dev pin's own
        assert set(got["bundles"]) == {r for r in READERS if (ROOT / pin["specs"][r]).exists()}


@needs_history
def test_the_frozen_pins_render_their_committed_pages_byte_for_byte():
    pin = L.load_pin(V4)
    L.checks(ROOT, V4, pin, "render")
    assert L.render(ROOT, V4) == (ROOT / pin["results"]).read_text()
    pin3 = L.load_pin(V3)
    nothing = L.no_kind(ROOT, pin3)
    assert nothing and L.no_kind_page(ROOT, V3, pin3, nothing) == (ROOT / pin3["results"]).read_text()


@needs_history
def test_the_frozen_layer_b_files_are_the_table_of_the_pin(tmp_path):
    """Each file of LAYER_B_AT_PIN is at its recorded sha256 and equals reading_layer_b.apply of its readings file
    under reading_layer_b.py as committed when the copy was made; and the v4 verdict files name, per claim, the
    kind and the row of the copy."""
    rec = L.recorded_hashes(ROOT, L.load_pin(V4))
    for setn, path in (("v3", V3), ("v4", V4)):
        pin = L.load_pin(path)
        files = L.LAYER_B_AT_PIN[(setn, pin["checker_commit"])]
        src = subprocess.run(["git", "show", f"{MADE_AT[setn]}:benchmark/reading_layer_b.py"], cwd=ROOT,
                             capture_output=True, check=True).stdout
        assert hashlib.sha256(src).hexdigest().startswith(TABLE_AT_PIN[setn])
        old = tmp_path / f"reading_layer_b_{setn}.py"
        old.write_bytes(src)
        at_pin = _load(f"reading_layer_b_at_{setn}", old)
        for r in READERS:
            assert L.sha_of(ROOT, files[r]) == rec[files[r]]
            assert L.read_json(ROOT, files[r]) == at_pin.apply(L.read_json(ROOT, pin["readers"][r])), (setn, r)
    pin = L.load_pin(V4)
    lookup = L.table_at_pin(ROOT, pin)
    for r in READERS:
        v = L.read_json(ROOT, pin["verdicts"][r])
        readings = L.read_json(ROOT, pin["readers"][r])
        cand = L.candidates(readings, lookup)
        assert all((cand[x["id"], x["claim"]]["kind"], cand[x["id"], x["claim"]].get("rule")) == (x["kind"], x["rule"])
                   for x in v["claims"])
        assert v["inputs"]["spec_keys"] == L.sha_of(ROOT, L.spec_keys_file(pin))


@needs_history
def test_a_row_added_later_does_not_change_what_a_frozen_pin_expects(monkeypatch):
    """Extra rows before all others, one per property the readings of sets 3 and 4 use, each giving a kind to every
    non-existential claim of that property: the frozen pins' checks and pages do not move; the dev pin, whose bundle
    check uses the current table, sees them (its bundles no longer have the candidate kinds), so the rows did reach
    the lookup."""
    props = set()
    for p in (V3, V4):
        pin = L.load_pin(p)
        for r in READERS:
            props |= {c["property"] for it in L.read_json(ROOT, pin["readers"][r])["items"] for c in it.get("claims", [])}
    rows = [(f"BX{i}", "any", None, prop, {}, "tvd_incremental_form", {}) for i, prop in enumerate(sorted(props))]
    before = {p: {r: L.candidates(L.read_json(ROOT, L.load_pin(p)["readers"][r]), L.table_at_pin(ROOT, L.load_pin(p)))
                  for r in READERS} for p in (V3, V4)}
    monkeypatch.setattr(L.layer_b, "ROWS", [*rows, *L.layer_b.ROWS])
    for p in (V3, V4):
        pin = L.load_pin(p)
        for r in READERS:
            readings = L.read_json(ROOT, pin["readers"][r])
            assert L.candidates(readings, L.table_at_pin(ROOT, pin)) == before[p][r]
            assert any(e["kind"] not in L.MISSING for e in L.candidates(readings).values())   # today's table moved
    check(V4, None)
    check(V3, None)
    assert L.no_kind(ROOT, L.load_pin(V3)) is not None
    test_the_frozen_pins_render_their_committed_pages_byte_for_byte()
    # the dev pin checks its layer-B files against the table at its own checker commit (line of 2026-12-02 on the
    # files of the amendments), and its bundles against the table as it is now: the rows reach that lookup
    for part in ("v3", "v4"):
        with pytest.raises(L.Refusal, match="is not the candidate kind|has no entry"):
            check(DEV, part)


def test_a_frozen_copy_that_is_not_the_recorded_file_is_refused(tmp_path, monkeypatch):
    """table_at_pin refuses a layer-B file whose sha256 is not the recorded one, and a pin outside LAYER_B_AT_PIN
    (a synthetic pin, the dev pin) gets the table as it is now."""
    pin = L.load_pin(V4)
    files = L.LAYER_B_AT_PIN[("v4", pin["checker_commit"])]
    monkeypatch.setattr(L, "recorded_hashes", lambda root, p: {f: "0" * 64 for f in files.values()})
    with pytest.raises(L.Refusal, match="does not have the sha256 recorded"):
        L.table_at_pin(ROOT, pin)
    assert L.table_at_pin(ROOT, {**pin, "set": "setx"}) is L.layer_b.lookup
    assert L.table_at_pin(ROOT, L.load_pin(DEV, "v4")) is L.layer_b.lookup
    assert L.spec_keys_file(L.load_pin(DEV, "v4")) == L.load_pin(DEV, "v4")["spec_keys"]
    assert L.spec_keys_file(pin) == "benchmark/later_readings/spec_keys_49ecde2.json"
