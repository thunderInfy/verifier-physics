"""The extraction pins of benchmark/ARTIFACT_PREREG.md section 12 (2026-12-03 PIN extraction): scope_rules.md
regenerated from the preregistration, the re-adjudication draw recomputed, and a PIN line for every pinned file."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import re
from pathlib import Path

from conftest import prereg_index

ROOT = Path(__file__).resolve().parent.parent
HARVEST = ROOT / "benchmark" / "artifact_harvest"
DOC = ROOT / "benchmark" / "ARTIFACT_PREREG.md"
TEXT = DOC.read_text()
# every dated entry in order: ARTIFACT_PREREG.md's dated lines, then benchmark/prereg/ (a later re-pin is found)
DATED = prereg_index().text()
PINNED = ["benchmark/artifact_harvest/briefs/extractor_T.md", "benchmark/artifact_harvest/briefs/adjudicator_T.md",
          "benchmark/artifact_harvest/briefs/scope_rules.md", "benchmark/artifact_harvest/extraction_agreement.py",
          "benchmark/artifact_harvest/escape_blocked.py"]


def _mod(name):
    spec = importlib.util.spec_from_file_location(name, HARVEST / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_scope_rules_match_a_fresh_build():
    assert _mod("make_scope_rules").render(TEXT) == (HARVEST / "briefs" / "scope_rules.md").read_text()


def test_scope_rules_are_verbatim_copies():
    out = (HARVEST / "briefs" / "scope_rules.md").read_text()
    s13 = TEXT[TEXT.index("### 1.3 "):TEXT.index("### 1.4 ")].rstrip("\n")
    assert s13 in out
    for prefix in ("- 2026-12-03 Scope cases", "- 2026-12-03 Step code"):
        lines = [ln for ln in DATED.splitlines() if ln.startswith(prefix)]
        assert len(lines) == 1 and lines[0] + "\n" in out
    assert out.splitlines()[0].startswith("# Scope rules (copied verbatim from the preregistration")


def test_readj_draw_recomputed():
    chunks = json.loads((HARVEST / "collector_chunks.json").read_text())["chunks"]
    names = sorted(f"{c['repository'].replace('/', '__')}__c{c['chunk']}of{c['k']}" for c in chunks)
    assert len(names) == 31
    want = sorted(random.Random("20261203:readj").sample(names, 4))
    got = json.loads((HARVEST / "readj_chunks.json").read_text())
    assert got["chunks"] == want
    assert got["collector_chunks_sha256"] == hashlib.sha256((HARVEST / "collector_chunks.json").read_bytes()).hexdigest()
    mod = _mod("readj_draw")
    raw = (HARVEST / "collector_chunks.json").read_bytes()
    assert mod.render(mod.build(json.loads(raw), hashlib.sha256(raw).hexdigest())) == \
        (HARVEST / "readj_chunks.json").read_text()


def _latest_pin(path: str) -> str:
    """The sha256 of the last PIN line of path, or of a later AMEND line re-pinning it (by file name), in document
    order. The PIN line itself must still be present."""
    name = re.escape(Path(path).name)
    pin = r"^- \d{4}-\d{2}-\d{2} PIN `" + re.escape(path) + r"` sha256 `([0-9a-f]{64})`: "
    amend = (r"^- \d{4}-\d{2}-\d{2} AMEND " + name + r"(?:, [a-z]+)? \(.*\. Re-pinned: " + name
             + r" sha256 ([0-9a-f]{64})\.$")
    shas = [m[1] or m[2] for m in re.finditer(f"(?:{pin})|(?:{amend})", DATED, re.M)]
    assert re.search(pin, DATED, re.M), f"no PIN line for {path}"
    return shas[-1]


def test_every_extraction_file_has_a_pin_line():
    for path in PINNED:
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == _latest_pin(path), path


ESCAPE_PIN_V1 = "edcee63921b738cf23943a1352e7fe64e50135428d3459bcfe0f48efc81a44b3"
ESCAPE_PIN_V2 = "5494bfc87dcd43542434d8f042eb1d8a18bddff1d2484f7a9e27e77254ae5509"
ESCAPE_PIN_V3 = "6e63d0f5864b48a3e5ba8ba63e3b60c04dd6561088d657f4baaef88c15607d25"


def test_escape_tool_amend_supersedes_its_pin():
    # the original PIN line stays, unedited; the 2026-12-03 AMEND line after the FREEZE line re-pins the tool (v2),
    # and stays too; the second AMEND line re-pins it (v3) and stays; the third AMEND line after it re-pins it again
    # and is the current pin
    assert re.search(r"^- 2026-12-03 PIN `benchmark/artifact_harvest/escape_blocked\.py` sha256 `" + ESCAPE_PIN_V1
                     + "`: ", DATED, re.M)
    lines = DATED.rstrip("\n").splitlines()
    freeze = next(i for i, ln in enumerate(lines) if ln.startswith("- 2026-12-03 FREEZE scope"))
    amends = [i for i, ln in enumerate(lines) if ln.startswith("- 2026-12-03 AMEND escape_blocked.py (")]
    assert len(amends) == 1 and amends[0] > freeze
    assert lines[amends[0]].endswith(f"Re-pinned: escape_blocked.py sha256 {ESCAPE_PIN_V2}.")
    seconds = [i for i, ln in enumerate(lines) if ln.startswith("- 2026-12-03 AMEND escape_blocked.py, second (")]
    assert len(seconds) == 1 and seconds[0] > amends[0]
    assert lines[seconds[0]].endswith(f"Re-pinned: escape_blocked.py sha256 {ESCAPE_PIN_V3}.")
    thirds = [i for i, ln in enumerate(lines) if ln.startswith("- 2026-12-03 AMEND escape_blocked.py, third (")]
    assert len(thirds) == 1 and thirds[0] > seconds[0]
    latest = _latest_pin("benchmark/artifact_harvest/escape_blocked.py")
    assert latest not in (ESCAPE_PIN_V1, ESCAPE_PIN_V2, ESCAPE_PIN_V3)
    assert lines[thirds[0]].endswith(f"Re-pinned: escape_blocked.py sha256 {latest}.")


ROUND1_PIN_PREFIX = "- 2026-12-03 PIN round-1 loader and runner ("
ROUND1_PINNED = {
    "benchmark/artifact_harvest/loader.py": "46367d2fd98144a0d14613d019958ae3e6256c3240dfdb9c977d0288b60b6fce",
    "benchmark/artifact_harvest/run_round1.py": "14af52d1ea8b8d0aec1bb8f8537f1befc68677e94bc931d40fe97af72739df06",
    "benchmark/artifact_harvest/agreement_exploratory.py":
        "5b85f5f57eda9a70a2a4ae37754372ab169aedddde3876845cc26d13901033f5",
}


def test_round1_loader_pin_line():
    # one PIN line pins the loader, the runner and the exploratory agreement script; each file matches its hash
    lines = [ln for ln in DATED.splitlines() if ln.startswith(ROUND1_PIN_PREFIX)]
    assert len(lines) == 1
    for path, sha in ROUND1_PINNED.items():
        assert f"{path} sha256 {sha}" in lines[0], path
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == sha, path


def test_design_line_present():
    assert re.search(r"^- 2026-12-03 PIN extraction \(written before any extraction; the design follows section "
                     r"2\.1\): .*random\.Random\(\"20261203:readj\"\) \(readj_chunks\.json\)", DATED, re.M)
