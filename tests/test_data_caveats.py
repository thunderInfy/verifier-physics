"""A data file's "caveats" reach every verdict that uses it (obligations.build appends them to the assumptions),
generically: no data file is named in the code. The DE440-derived files (the JPL ephemeris, fitted with a
general-relativistic N-body model) carry that caveat; a file without caveats adds nothing. Fast: no Lean."""

import json
from pathlib import Path

from physverify import obligations
from physverify.theory import load_evidence, load_theory

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "data"
DE440_GM = "132712439908566978958.720581"     # lower bound of every GM box taken from DE440's GM_sun


def _files():
    return sorted(D.glob("*.json")) + sorted((D / "synthetic").glob("*.json"))


def test_every_de440_file_carries_the_caveat():
    de440 = [p for p in _files() if "DE440" in p.read_text() or DE440_GM in p.read_text()]
    assert {p.name for p in de440} >= {"trajectory-mercury-10d.json", "kepler-mercury.json", "orbit-halley.json"}
    assert len(de440) == 18
    for p in de440:
        cav = json.loads(p.read_text()).get("caveats", [])
        assert any("general-relativistic N-body" in c and "not independent of gravitational theory" in c for c in cav), p.name


def _obligations():
    """Every obligation the three evidence kinds build, over every theory and data file (the ones that apply)."""
    evs = {e.id: e for e in map(load_evidence, _files())}
    for tp in sorted((ROOT / "theories").glob("*.json")):
        th = load_theory(tp)
        for law in th.laws:
            for e in evs:
                yield _try("law_vs_evidence", {"law": law.name, "evidence": e}, th, evs)
        for kind in ("orbit_excluded", "trajectory_vs_evidence"):
            for e in evs:
                yield _try(kind, {"evidence": e}, th, evs)


def _try(kind, args, th, evs):
    try:
        return obligations.build(kind, args, th, evs), evs
    except (KeyError, StopIteration, TypeError, AttributeError):
        return None, evs


def test_every_verdict_lists_the_caveats_of_its_data_files():
    seen = {"with": 0, "without": 0, "de440": set()}
    for ob, evs in _obligations():
        if ob is None or ob.skip:
            continue
        expected = [f"{e}: {c}" for e in ob.evidence for c in evs[e].caveats]
        listed = [a for a in ob.assumptions if any(a.startswith(f"{e}: ") and a[len(e) + 2:] in evs[e].caveats
                                                   for e in ob.evidence)]
        assert listed == expected, (ob.claim, ob.evidence)
        seen["with" if expected else "without"] += 1
        seen["de440"] |= {e for e in ob.evidence if evs[e].caveats}
    # the three obligation kinds that read DE440 files, and files without caveats (synthetic, PPN) adding nothing
    assert seen["with"] > 0 and seen["without"] > 0
    assert {"trajectory-mercury-10d", "kepler-earth", "orbit-halley"} <= seen["de440"]


def test_a_file_without_caveats_adds_nothing():
    th = load_theory(ROOT / "theories" / "kepler-wrong-factor.json")
    spec = json.loads((D / "kepler-earth.json").read_text())
    with_c = {"kepler-earth": load_evidence(spec)}
    spec.pop("caveats")
    without = {"kepler-earth": load_evidence(spec)}
    a = obligations.build("law_vs_evidence", {"law": th.laws[0].name, "evidence": "kepler-earth"}, th, with_c)
    b = obligations.build("law_vs_evidence", {"law": th.laws[0].name, "evidence": "kepler-earth"}, th, without)
    assert a.assumptions == b.assumptions + [f"kepler-earth: {c}" for c in with_c["kepler-earth"].caveats]
    assert (a.claim, a.guarantee, a.statement, a.evidence) == (b.claim, b.guarantee, b.statement, b.evidence)
    assert "caveats" not in with_c["kepler-earth"].extra
