"""The extraction pins of benchmark/ARTIFACT_PREREG.md section 12 (2026-12-03 PIN extraction): scope_rules.md
regenerated from the preregistration, the re-adjudication draw recomputed, and a PIN line for every pinned file."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HARVEST = ROOT / "benchmark" / "artifact_harvest"
DOC = ROOT / "benchmark" / "ARTIFACT_PREREG.md"
TEXT = DOC.read_text()
DATED = TEXT.split("## 12. Dated lines\n", 1)[1]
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


def test_every_extraction_file_has_a_pin_line():
    for path in PINNED:
        m = re.findall(r"^- 2026-12-03 PIN `" + re.escape(path) + r"` sha256 `([0-9a-f]{64})`: ", DATED, re.M)
        assert m, f"no PIN line for {path}"
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == m[-1], path


def test_design_line_present():
    assert re.search(r"^- 2026-12-03 PIN extraction \(written before any extraction; the design follows section "
                     r"2\.1\): .*random\.Random\(\"20261203:readj\"\) \(readj_chunks\.json\)", DATED, re.M)
