"""The seeded-referee harness's Lean error reader (research/next-paper/seeded-referee/harness/leanrun.py) on Lean's
coded error lines: harness amendment of 2026-12-16, harness/CODED_ERRORS.md.

Lean v4.30.0-rc1 prints a named error as `file:L:C: error(lean.synthInstanceFailed): msg`. The pinned harness (tree
babfdda3) read only `: error:` lines, so a theorem that failed with coded errors alone (and no axiom report) made
leanrun raise BatchFailed ("Lean did not reach ..."): 6 base labels became HARNESS_ERROR. The fixture is a real batch:
the items harness/equiv.py builds for base k3 w14 alone, the sha256 of the Lean file check_batch wrote for them, and
Lean's raw output for that file trimmed to message first lines and axiom reports (tests/fixtures/
seeded_coded_errors/). No Lean: lean_backend._run is replaced by the recorded output, after checking the file it would
run is the recorded one byte for byte.

The harness modules have generic names (leanrun, normalize, structure, leanterm) that the frozen arm S harness shares,
so the fixture `H` loads this tree's copies and puts back whatever was in sys.modules afterwards."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HARNESS = ROOT / "research/next-paper/seeded-referee/harness"
FIX = Path(__file__).resolve().parent / "fixtures" / "seeded_coded_errors"
NAMES = ("leanrun", "normalize", "structure", "leanterm")
SYNTH = "error(lean.synthInstanceFailed): failed to synthesize instance of type class"


def old_own_errors(STOPPED: str, logtext: str, a: int, b: int) -> list[str]:
    """leanrun._own_errors as in the pinned tree babfdda3 (before the amendment), for comparison."""
    out = []
    for m in re.finditer(r":(\d+):(\d+): error: ?(.*)", logtext):
        if a <= int(m.group(1)) <= b and STOPPED not in m.group(3):
            out.append(f"line {int(m.group(1)) - a + 1}: {m.group(3)[:200]}")
    return out[:3]


@pytest.fixture
def H(monkeypatch):
    saved = {n: sys.modules.pop(n) for n in NAMES if n in sys.modules}
    monkeypatch.syspath_prepend(str(HARNESS))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    try:
        import leanrun
        assert Path(leanrun.__file__).resolve() == HARNESS / "leanrun.py"
        yield leanrun
    finally:
        for n in NAMES:
            sys.modules.pop(n, None)
        sys.modules.update(saved)


@pytest.fixture
def batch():
    meta = json.loads((FIX / "k3_w14_batch.json").read_text(encoding="utf-8"))
    items = [tuple(x) for x in meta["items"]]
    return meta, items, (FIX / "k3_w14_lean.log").read_text(encoding="utf-8")


def recorded_lean(monkeypatch, meta, log):
    """lean_backend._run answering with the recorded output, for the recorded file only (Lean exited non-zero)."""
    from physverify import lean_backend

    def fake(src, timeout):
        assert hashlib.sha256(src.encode()).hexdigest() == meta["lean_file_sha256"], "not the recorded Lean file"
        return False, log
    monkeypatch.setattr(lean_backend, "_run", fake)


def test_fixture_is_a_coded_error_batch(H, batch):
    meta, items, log = batch
    assert meta["heartbeats"] == H.HEARTBEATS
    spans = H._spans(items, H.HEARTBEATS)
    assert set(spans) == {n for n, _, _ in items}
    a, b = spans["elab_u000n"]
    inside = [ln for ln in log.splitlines() if (m := re.match(r"batch\.lean:(\d+):", ln)) and a <= int(m[1]) <= b]
    assert inside and all(": error(lean." in ln for ln in inside)       # coded errors only
    assert H._axioms("elab_u000n", log) is None                          # and no axiom report


def test_coded_error_lines_are_read_with_their_code(H, batch):
    _, items, log = batch
    spans = H._spans(items, H.HEARTBEATS)
    assert H._own_errors(log, *spans["elab_u000n"]) == [
        f"line 1: {SYNTH}", f"line 1: {SYNTH}", "line 5: error(lean.unknownIdentifier): Unknown constant `elab_u000n`"]
    # a theorem with both kinds: in file order, plain ones as before
    assert H._own_errors(log, *spans["n1_u000"]) == [
        f"line 1: {SYNTH}", "line 2: unsolved goals", "line 4: error(lean.unknownIdentifier): Unknown constant `n1_u000`"]
    # the old reader saw nothing of elab_u000n's own
    assert old_own_errors(H.STOPPED, log, *spans["elab_u000n"]) == []


def test_plain_error_lines_read_as_before(H, batch):
    _, items, log = batch
    plain = "\n".join(ln for ln in log.splitlines() if ": error(" not in ln) + "\n"
    spans = H._spans(items, H.HEARTBEATS)
    assert any(old_own_errors(H.STOPPED, plain, *s) for s in spans.values())
    for name, s in spans.items():
        assert H._own_errors(plain, *s) == old_own_errors(H.STOPPED, plain, *s), name
    synthetic = "f.lean:7:3: error: unsolved goals\nf.lean:8:1: error:no space\nf.lean:9:2: warning: w\n"
    assert H._own_errors(synthetic, 7, 9) == ["line 1: unsolved goals", "line 2: no space"]


def test_stop_line_still_recognised(H):
    """Lean's maxErrors line is plain even after coded errors (checked in Lean: CODED_ERRORS.md); the stop message is
    nobody's own error, coded or not."""
    items = [(f"t{i}", "True", "trivial") for i in range(4)]
    spans = H._spans(items, H.HEARTBEATS)
    line = spans["t2"][0]
    log = (f"f.lean:{spans['t1'][0]}:3: error(lean.synthInstanceFailed): failed\n"
           f"f.lean:{line}:5: error: {H.STOPPED} (100; from option `maxErrors`) reached, exiting\n")
    assert H._stop_index(items, spans, log) == 2
    assert H._own_errors(log, *spans["t2"]) == []
    assert H._own_errors(log, *spans["t1"]) == ["line 1: error(lean.synthInstanceFailed): failed"]
    coded_stop = f"f.lean:{line}:5: error(lean.x): {H.STOPPED} (100) reached, exiting\n"
    assert H._own_errors(coded_stop, *spans["t2"]) == []


def test_coded_only_theorem_is_rejected_not_batch_failed(H, batch, monkeypatch, tmp_path):
    meta, items, log = batch
    recorded_lean(monkeypatch, meta, log)
    errs = tmp_path / "errors.json"
    res = H.run(items, log=errs)
    assert set(res) == {n for n, _, _ in items}
    assert res["elab_u000"] is True and res["elab_u000n"] is False and res["n1_u000"] is False
    assert sum(res.values()) == 10
    e = json.loads(errs.read_text())
    assert e["elab_u000n"][0] == f"line 1: {SYNTH}"
    # the same batch through the pre-amendment reader: the whole run fails, as the base labelling saw
    monkeypatch.setattr(H, "_own_errors", lambda t, a, b: old_own_errors(H.STOPPED, t, a, b))
    with pytest.raises(H.BatchFailed, match="Lean did not reach elab_u000n"):
        H.run(items)
