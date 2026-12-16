"""The seeded-referee base selection (research/next-paper/seeded-referee/bases/select_bases.py): no staging, no Lean.
The selection is deterministic, it picks one non-pilot unit in each uncovered cluster, its runs follow PREREG-S
section 4's split rule, and the committed files equal a fresh selection."""

from __future__ import annotations

import hashlib
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASES = ROOT / "research/next-paper/seeded-referee/bases"
FW = ROOT / "research/next-paper/fresh-writer"
_spec = importlib.util.spec_from_file_location("seeded_bases", BASES / "select_bases.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

SEL = B.select()


def _units(path: Path) -> list[str]:
    return [line.split(" | ")[0] for line in path.read_text().splitlines() if line.strip() and not line.startswith("#")]


def test_deterministic():
    again = B.select()
    assert again["runs"] == SEL["runs"] and again["left"] == SEL["left"]
    assert B.files(again) == B.files(SEL)


def test_counts_and_clusters():
    cl = SEL["cluster"]
    sel = [u for r in SEL["runs"] for u in r]
    assert len(SEL["uncovered"]) == 58 and len(SEL["usable"]) == 17 and len(SEL["usable_cl"]) == 15
    assert [c for c, _, _ in SEL["left"]] == ["cl65", "cl71"]
    assert len(sel) == 56 == len(SEL["uncovered"]) - len(SEL["left"])
    assert len({cl[u] for u in sel}) == 56
    assert {cl[u] for u in sel} | {c for c, _, _ in SEL["left"]} == set(SEL["uncovered"])
    assert not {cl[u] for u in sel} & SEL["usable_cl"]


def test_no_pilot_unit_and_smallest_hash():
    pilots = set(_units(FW / "pilot-units.txt")) | set(_units(FW / "pilot2-units.txt"))
    sel = [u for r in SEL["runs"] for u in r]
    assert not set(sel) & pilots
    cl = SEL["cluster"]
    for u in sel:
        rivals = [v for v in cl if cl[v] == cl[u] and v not in pilots]
        assert min(rivals, key=B.rank) == u
        assert B.rank(u) == hashlib.sha256(("seeded referee bases\n" + u).encode()).hexdigest()
    for c, _, members in SEL["left"]:          # the clusters left uncovered hold pilot units only
        assert members and set(members) <= pilots


def test_dropped_bases():
    dropped = {w: why for w, why in SEL["dropped"].values()}
    assert dropped == {"w01": "UNDECIDED", "w03": "STRUCTURE_DIFFERS", "w09": "POLE-ONLY"}
    assert {SEL["cluster"][u] for u in SEL["dropped"]} == {"cl71", "cl65", "cl07"}


def test_run_sizes():
    assert B.sizes(56) == [19, 19, 18]
    assert B.sizes(58) == [20, 19, 19]
    assert B.sizes(88) == [22, 22, 22, 22]    # PREREG-S section 4's examples
    assert B.sizes(98) == [25, 25, 24, 24]
    assert B.sizes(108) == [22, 22, 22, 21, 21]
    assert B.sizes(10) == [10] and B.sizes(25) == [25] and B.sizes(26) == [13, 13]
    assert [len(r) for r in SEL["runs"]] == [19, 19, 18]
    order = [u for r in SEL["runs"] for u in r]
    assert order == sorted(order, key=B.rank)


def test_committed_files_equal_fresh_selection():
    want = B.files(SEL)
    assert sorted(want) == ["k1.txt", "k2.txt", "k3.txt", "uncovered.txt", "units.txt"]
    for name, text in want.items():
        assert (BASES / name).read_text() == text, name
    assert sorted(p.name for p in BASES.glob("k*.txt")) == ["k1.txt", "k2.txt", "k3.txt"]
    rows = [r for r in (FW / "population.txt").read_text().splitlines() if r and not r.startswith("#")]
    for k in ("k1", "k2", "k3"):                # each run file holds verbatim population rows
        body = [r for r in (BASES / f"{k}.txt").read_text().splitlines() if not r.startswith("#")]
        assert body and set(body) <= set(rows)


def test_stratum_counts():
    pop = SEL["pop"]
    sel = [u for r in SEL["runs"] for u in r]
    strata = {}
    for u in sel:
        s = B.cols(pop[u])[1]
        strata[s] = strata.get(s, 0) + 1
    assert strata == {"conservation": 18, "consistency": 18, "positivity": 8, "refutation": 9, "lmp_claim": 2,
                      "tvd_harten": 1}
    assert sum("superbee" in u for u in sel) == 2
    assert sorted(B.cols(pop[u])[7] for u in sel if "entropy" in B.cols(pop[u])[7]) == ["entropy_stable_tadmor"] * 2
