"""The map from the deleted hand-written Burgers rows to the generated rows that replaced them
(physverify/spec/replaced.py): every target is a generated file; every replaced path the measured Lean store names is
in the map; all eight generated files still have their hand file's sha256; the convergence report still cites the
Lean theorems it cited at main 7f063d97, when the hand files still existed; and a row whose bytes changed is not
matched by its old path, even when its parsed value is the row asked about."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from physverify import spec as S
from physverify.spec import convergence as V
from physverify.spec.replaced import HAND_FILES, REPLACED, same_bytes

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "specs" / "generated" / "burgers"
EIGHT = ["schemes/burgers-engquist-osher.json", "schemes/burgers-lax-friedrichs.json",
         "schemes/burgers-roe-harten-fix.json", "schemes/burgers-rusanov.json",
         "schemes/broken-burgers-nonconservative.json", "schemes/broken-burgers-roe-no-entropy-fix.json",
         "schemes/broken-burgers-rusanov-wide-cfl.json", "schemes/broken-burgers-scaled-flux.json"]
# (scheme, hypothesis, theorem, store theorem, store file) the report at main 7f063d97 cited, before the deletion
CITED_AT_7F063D97 = [
    ("engquist-osher", "H2", "s0_conservation_0", "s0_conservation_0", "schemes/burgers-engquist-osher.json"),
    ("engquist-osher", "H3", "s0_consistency_0", "s0_consistency_0", "schemes/burgers-engquist-osher.json"),
    ("lax-friedrichs", "H2", "s1_conservation_0", "s0_conservation_0", "schemes/burgers-lax-friedrichs.json"),
    ("lax-friedrichs", "H3", "s1_consistency_0", "s0_consistency_0", "schemes/burgers-lax-friedrichs.json"),
    ("roe-harten-fix", "H2", "s2_conservation_0", "s0_conservation_0", "schemes/burgers-roe-harten-fix.json"),
    ("roe-harten-fix", "H3", "s2_consistency_0", "s0_consistency_0", "schemes/burgers-roe-harten-fix.json"),
    ("rusanov", "H2", "s3_conservation_0", "s0_conservation_0", "schemes/burgers-rusanov.json"),
    ("rusanov", "H3", "s3_consistency_0", "s0_consistency_0", "schemes/burgers-rusanov.json"),
    ("broken-nonconservative", "H2", "s6_conservation_0", "s0_conservation_0",
     "schemes/broken-burgers-nonconservative.json"),
    ("broken-roe-no-entropy-fix", "H2", "s7_conservation_0", "s0_conservation_0",
     "schemes/broken-burgers-roe-no-entropy-fix.json"),
    ("broken-roe-no-entropy-fix", "H3", "s7_consistency_0", "s0_consistency_0",
     "schemes/broken-burgers-roe-no-entropy-fix.json"),
    ("broken-roe-no-entropy-fix", "H5", "s7_monotonicity_ref", "s0_monotonicity_ref",
     "schemes/broken-burgers-roe-no-entropy-fix.json"),
    ("broken-rusanov-wide-cfl", "H2", "s8_conservation_0", "s0_conservation_0",
     "schemes/broken-burgers-rusanov-wide-cfl.json"),
    ("broken-rusanov-wide-cfl", "H3", "s8_consistency_0", "s0_consistency_0",
     "schemes/broken-burgers-rusanov-wide-cfl.json"),
    ("broken-rusanov-wide-cfl", "H5", "s8_monotonicity_ref", "s0_monotonicity_ref",
     "schemes/broken-burgers-rusanov-wide-cfl.json"),
    ("broken-scaled-flux", "H2", "s9_conservation_0", "s0_conservation_0", "schemes/broken-burgers-scaled-flux.json"),
    ("broken-scaled-flux", "H3", "s9_consistency_0", "s0_consistency_0", "schemes/broken-burgers-scaled-flux.json"),
]


def test_the_map_is_the_eight_rows_and_every_target_is_a_generated_file():
    assert sorted(HAND_FILES) == sorted(EIGHT)
    assert REPLACED == {old: new for old, (new, _) in HAND_FILES.items()}
    for old, (new, sha) in HAND_FILES.items():
        assert new.startswith("specs/generated/burgers/") and (ROOT / new).is_file(), (old, new)
        assert not (ROOT / old).exists(), old
        assert len(sha) == 64 and int(sha, 16) >= 0, old


def test_every_replaced_path_in_the_measured_store_is_in_the_map():
    store = json.loads(V.store_path().read_text())
    named = [p for p in store["specs"] if p.startswith(("schemes/burgers-", "schemes/broken-burgers-"))]
    assert sorted(named) == sorted(EIGHT)


@pytest.mark.parametrize("old", EIGHT)
def test_the_generated_row_has_the_hand_files_bytes_today(old):
    assert same_bytes(old, ROOT), f"{REPLACED[old]} no longer has the sha256 of {old} at main 7f063d97"


def test_the_report_cites_the_theorems_it_cited_before_the_deletion():
    committed = json.loads((OUT / "convergence_report.json").read_text())
    got = [(s["slug"], r["id"], r["lean"]["theorem"], r["lean"]["store_theorem"], r["lean"]["file"])
           for s in committed["schemes"] for r in s["hypotheses"] if r.get("lean") and "record" not in r["lean"]]
    assert got == CITED_AT_7F063D97
    # the rows graded since by the recorded theorem about the spec's bytes cite no store file
    assert [(s["slug"], r["id"]) for s in committed["schemes"] for r in s["hypotheses"]
            if "record" in (r.get("lean") or {})] == [("godunov", h) for h in ("H2", "H3", "H4", "H5")]  # H6: per run
    for s in committed["schemes"]:
        for r in s["hypotheses"]:
            if r.get("lean") and "record" not in r["lean"]:
                assert r["lean"]["now"] == REPLACED[r["lean"]["file"]], (s["slug"], r["id"])


def _root(tmp_path: Path) -> Path:
    """A root holding what lean_evidence reads: paper_numbers.py (MAIN_STORE), the store and the generated rows."""
    store = V.store_path()
    for src in (ROOT / V.PAPER_NUMBERS, store, *[ROOT / new for new in REPLACED.values()]):
        dst = tmp_path / src.relative_to(ROOT)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    return tmp_path


def _ask(root: Path) -> tuple[list, list]:
    slugs = [Path(new).stem for new in REPLACED.values()]
    return slugs, [json.loads((root / new).read_text()) for new in REPLACED.values()]


def test_a_changed_value_in_a_generated_row_unmatches_its_entry(tmp_path):
    root = _root(tmp_path)
    slugs, rows = _ask(root)
    assert sorted(V.lean_evidence(slugs, rows, [], root=root)) == sorted(slugs)
    old = "schemes/burgers-rusanov.json"
    path = root / REPLACED[old]
    row = json.loads(path.read_text())
    row["name"] += " (changed)"
    path.write_bytes(S.dump(row, row=True))
    assert not same_bytes(old, root)
    slugs, rows = _ask(root)  # the changed row is the row asked about: equal parsed values, different bytes
    got = V.lean_evidence(slugs, rows, [], root=root)
    assert "rusanov" not in got
    assert sorted(got) == sorted(s for s in slugs if s != "rusanov")
    assert same_bytes(old, ROOT)
