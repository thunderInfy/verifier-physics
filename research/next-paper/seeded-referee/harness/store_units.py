"""The statement units at the pinned store, with the text of every statement Lean accepted for them.

Usage:
  uv run python research/next-paper/seeded-referee/harness/store_units.py           # write data/store_units.json
  uv run python research/next-paper/seeded-referee/harness/store_units.py --check   # exit 1 if it would differ

The pin: the store `build_10ii.STORE` (MAIN_STORE of arm 10.ii; the checker at this commit writes exactly the files
it measured, which `replay` asserts). The store keeps only the sha of each theorem file, so the text is recovered as
arm 10.ii's extractor recovers it: the checker's own Lean path for the unit (`measure_lean.units()`) runs under
`measure_lean.Replay`, every file handed to Lean is captured, and each captured file must have the sha the store
recorded for the unit, in the store's order, and an `accepted` record. Nothing runs Lean.

A unit is one claim verdict of the store whose guarantee is a whole-statement Lean label and whose deciding check is
one of PILOT_CHECKS (positivity, conservation, consistency, tvd_harten, the refutations). Its statement is the one
theorem of the verdict that is not a `_sqrt` side theorem; a verdict with several (a system, one theorem per
component) is kept with `multi: true` and left out of the dry runs. The 29 units of arm 10.ii are added from that
arm's sources/ (sha-checked by its builder): the two local-maximum-principle units in their text at this commit
(fixed) and, as `variant: pre-fix`, before the fix; and the four monotone units.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ARM = ROOT / "research" / "next-paper" / "g1enc-referee" / "arm-10ii"
# arm S's tree, frozen under PREREG-S revision 9: its data/ (store units, references) is read from there, read only
FW = HERE.parents[1] / "fresh-writer"
FW_HARNESS = FW / "harness"
OUT = FW_HARNESS / "data" / "store_units.json"
sys.path.insert(0, str(ROOT))


def refuse_frozen(p: Path) -> bool:
    """True (and says so) if p is in the frozen fresh-writer/ tree: this tree only reads it."""
    p = p.resolve()
    if p == FW.resolve() or FW.resolve() in p.parents:
        print(f"REFUSED: {p} is in the frozen fresh-writer/ tree (read only here); --check compares against it")
        return True
    return False


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = _load("harness_build_10ii", ARM / "build_10ii.py")
STORE = B.STORE
LEAN = "proven (Lean)"
PILOT_CHECKS = ("positivity", "conservation", "consistency", "tvd_harten", "tv_increase", "max_principle_violation",
                "monotonicity", "entropy_stability", "steady_nonentropy_step", "steady_nonentropy_step_semidiscrete")


def is_unit(v: dict) -> bool:
    """A whole-statement Lean verdict of a pilot check (a per-cell label is not a statement of the claim)."""
    g = v.get("guarantee", "")
    return g.startswith(LEAN) and not g.startswith(LEAN + ", per cell") and v.get("lean_check") in PILOT_CHECKS


def replay(thunk, st: dict, rec: dict) -> dict[str, tuple[str, str]]:
    """{theorem name: (sha, file text)} of one store unit, from the checker's Lean path answered by the store."""
    ml = B._load("harness_measure_lean", ROOT / "papers" / "scheme-claims" / "measure_lean.py")
    from physverify import lean_backend as lb
    captured = []
    with ml.Replay(st) as rp:
        inner = lb._run

        def run(src, timeout, inner=inner):
            captured.append(src)
            return inner(src, timeout)
        lb._run = run
        thunk()
    used = [list(x) for x in rp.used]
    assert not rp.pending, "a theorem the checker writes here is not in the store: the pin does not hold"
    assert used == [list(x) for x in rec["theorems"]], (used, rec["theorems"])
    assert [ml.sha(s) for s in captured] == [h for _, h in used]
    return {n: (h, s) for (n, h), s in zip(used, captured)}


def unit_record(uid: str, ci: int, v: dict, files: dict, st: dict) -> dict:
    names = B.theorem_names(st["specs"][uid], v)
    main = [n for n in names if not n.endswith("_sqrt")]
    for n in names:
        assert st["theorems"][files[n][0]]["status"] == "accepted", (uid, n)
    stm = {n: B.statement_of(files[n][1], n) for n in names}
    spec_file, override = B.resolved(uid)
    return {"key": f"{uid} #{ci}", "uid": uid, "ci": ci, "claim": v["claim"], "verdict": v["verdict"],
            "lean_check": v["lean_check"], "spec_file": spec_file, "override": json.loads(override),
            "source": "store", "theorems": [[n, files[n][0]] for n in names], "multi": len(main) != 1,
            "statement": stm[main[0]], "sqrt": next((stm[n] for n in names if n.endswith("_sqrt")), None)}


def store_units(st: dict) -> list[dict]:
    ml = B._load("harness_measure_lean", ROOT / "papers" / "scheme-claims" / "measure_lean.py")
    want = {uid for uid, rec in st["specs"].items() if any(is_unit(v) for v in rec.get("claims", []))}
    out = []
    for uid, kind, thunk in ml.units():
        if uid not in want:
            continue
        rec = st["specs"][uid]
        files = replay(thunk, st, rec)
        for ci, v in enumerate(rec["claims"]):
            if is_unit(v):
                out.append(unit_record(uid, ci, v, files, st))
        print(f"{uid}: {sum(1 for u in out if u['uid'] == uid)} unit(s)", flush=True)
    return out


def tenii_units(st: dict) -> list[dict]:
    """The arm-10.ii units that are not store units here: the paired (fixed and pre-fix) and the monotone ones."""
    units = B.tagged(B.select(st))
    idx = B.sources()
    out = []
    for u in units:
        if u["role"] == "paired":
            versions = (("fixed", None), ("pre", "pre-fix"))
        elif u.get("gluing"):
            versions = (("fixed", None),)
        else:
            continue
        for version, variant in versions:
            (name, stmt), = B.statements(u, idx, version)
            e = idx["paired"][u["uid"]][version] if u["role"] == "paired" else idx["gluing"][u["uid"]]
            out.append({"key": f"{u['uid']} #{u['ci']}" + (f" {variant}" if variant else ""), "uid": u["uid"],
                        "ci": u["ci"], "claim": u["claim"], "verdict": u["verdict"], "lean_check": u["lean_check"],
                        "spec_file": u["file"][0], "override": json.loads(u["file"][1]),
                        "source": "10ii-sources", "theorems": [[name, e["sha"]]], "multi": False,
                        "statement": stmt, "sqrt": None, **({"variant": variant} if variant else {})})
    return out


def tenii_tags(st: dict) -> dict[str, str]:
    """{unit key: arm-10.ii tag} (the store key `uid #ci`)."""
    return {f"{u['uid']} #{u['ci']}": u["tag"] for u in B.tagged(B.select(st))}


def build() -> dict:
    st = B.store()
    units = store_units(st) + tenii_units(st)
    tags = tenii_tags(st)
    for u in units:
        u["tenii_tag"] = tags.get(u["key"].removesuffix(" pre-fix"))
    missing = sorted(set(tags) - {u["key"] for u in units})
    assert not missing, f"arm-10.ii units with no record: {missing}"
    units.sort(key=lambda u: u["key"])
    return {"store": STORE, "pilot_checks": list(PILOT_CHECKS), "units": units}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    data = (json.dumps(build(), indent=1, ensure_ascii=False, sort_keys=True) + "\n").encode()
    if a.check:
        same = OUT.is_file() and OUT.read_bytes() == data
        print("ok" if same else f"differs: {OUT.relative_to(ROOT)}")
        return 0 if same else 1
    if refuse_frozen(OUT):
        return 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(data)
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
