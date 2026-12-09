"""IMEX stage 2 frozen keys: freeze_keys.py reproduces frozen_keys.json byte for byte, its sha256 is the one in the
PREREG IMEX S2 entry, and the counts are the entry's."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S2 = ROOT / "benchmark" / "imex_s2"
ENTRY = ROOT / "benchmark" / "prereg" / "20261209T105719Z-imex-stage2.md"


def _freeze():
    spec = importlib.util.spec_from_file_location("freeze_keys_s2", S2 / "freeze_keys.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _doc():
    return json.loads((S2 / "frozen_keys.json").read_text(encoding="utf-8"))


def test_script_reproduces_the_file_byte_for_byte():
    assert _freeze().build().encode("utf-8") == (S2 / "frozen_keys.json").read_bytes()


def test_sha256_in_the_entry():
    text = ENTRY.read_text(encoding="utf-8")
    m = re.search(r"benchmark/imex_s2/frozen_keys\.json sha256 ([0-9a-f]{64})", text)
    assert m, "entry names no sha256 for frozen_keys.json"
    assert hashlib.sha256((S2 / "frozen_keys.json").read_bytes()).hexdigest() == m.group(1)
    m = re.search(r"benchmark/adapters_r5/QUEUE\.json sha256 ([0-9a-f]{64})", text)
    assert m and m.group(1) == _doc()["source"]["sha256"]
    assert hashlib.sha256((ROOT / "benchmark" / "adapters_r5" / "QUEUE.json").read_bytes()).hexdigest() == m.group(1)


def test_counts_as_in_the_entry():
    keys = _doc()["keys"]
    assert len(keys) == len({k["key"] for k in keys}) == 89
    assert Counter(k["tag"] for k in keys) == {"implicit": 23, "imex_implicit": 66}
    assert Counter(k["language"] for k in keys) == {"julia": 72, "python": 2, "compiled": 14, "mixed": 1}
    assert sum(k["in_stage2"] for k in keys) == 74
    out = {k["key"] for k in keys if not k["in_stage2"]}
    assert out == {
        "idaholab/moose#0", "idaholab/moose#3", "idaholab/moose#8", "idaholab/moose#9", "idaholab/moose#15",
        "idaholab/moose#26", "code-saturne/code_saturne#0", "code-saturne/code_saturne#2",
        "code-saturne/code_saturne#4", "mdolab/adflow#3", "mdolab/adflow#5", "mdolab/adflow#6", "cselab/aphros#0",
        "flexi-framework/flexi#7", "GeoscienceAustralia/anuga_core#0",
    }
    assert all(("out_reason" in k) == (not k["in_stage2"]) for k in keys)
    per_repo = Counter(k["repo"] for k in keys)
    assert per_repo["CliMA/ClimaTimeSteppers.jl"] == 66
    # the per-repository table of the entry matches the file
    text = ENTRY.read_text(encoding="utf-8")
    rows = re.findall(r"^  \| (\S+/\S+) \| (\d+) \| (\d+) \| (\d+) \| (\w+) \| (\d+) \|$", text, re.M)
    assert {r[0] for r in rows} == set(per_repo)
    for repo, n, imp, imex, lang, ins in rows:
        mine = [k for k in keys if k["repo"] == repo]
        assert (int(n), int(imp), int(imex), int(ins)) == (
            len(mine), sum(k["tag"] == "implicit" for k in mine), sum(k["tag"] == "imex_implicit" for k in mine),
            sum(k["in_stage2"] for k in mine))
        assert {k["language"] for k in mine} == {lang}
    for phrase in ("89 frozen keys", "Stage 2 candidates: 74", "compiled C/C++/Fortran, 14 keys"):
        assert phrase in text
