"""Seeded-referee power simulation, input step: the EXPECTED structure of the study's draw (PREREG sections 5, 7, 8),
in Python only (no Lean). Writes `structure.json`, which `sim.py` reads.

What it computes, with the probe rerun's own code (`../probe/v4/plant4.py` for the sites, `../probe/v4/truth.py` for
the truth routes):

1. The study's bases: the eligible arm S writer texts (their own text) and the 56 units of `../bases/units.txt` (their
   writer texts do not exist yet: the unit's reference statement stands in for its text, as the probe's supply table
   did for the population).
2. Per base and confirmatory atom (O, C, D with its MonotoneOn3 arm, Q-b, N), every site the revised rules give, with
   the route class of the planted statement: which one-sided truth routes (`truth.full_routes`) can be stated.
   Removed before the simulation (DECISION_RULE.md): D rule-a plants (D on a refutation base), O-swaps of two names
   of one quantifier binder group that hold every occurrence of both (a bound-variable rename, like O08), and the
   plants that are EQUIVALENT whenever their route says TRUE (a parameter-free true literal, or a consistency
   identity that still holds because the planted term sits under a zero factor: C's consistency identities, like
   C07).
3. The calibration: on the probe's own pool (`supply.json`, where Lean decided every pair), the same route classes
   crossed with the Lean truth verdict, after the same removals.
4. The certification counts per atom: the probe's drawn plants (`results.json`) after the same removals, certified
   (certified-MISMATCH or certified-FALSE) or not.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/power/structure.py           # write structure.json
  uv run python research/next-paper/seeded-referee/power/structure.py --check   # exit 1 if it would differ
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SR = HERE.parent
V4 = SR / "probe" / "v4"
sys.dont_write_bytecode = True
sys.path.insert(0, str(V4))
import plant4 as Q  # noqa: E402  (puts the first probe's plant.py and the v4 harness on sys.path)
import truth as TR  # noqa: E402
import equiv as E  # noqa: E402

P, T, S, CEN = Q.P, Q.T, Q.S, Q.CEN
ROOT = Q.ROOT
OUT = HERE / "structure.json"
UNITS = SR / "bases" / "units.txt"
SUPPLY = V4 / "supply.json"
RESULTS = V4 / "results.json"
INPUTS = [UNITS, SUPPLY, RESULTS, V4 / "plant4.py", V4 / "truth.py", SR / "probe" / "plant.py",
          P.FW / "population.txt", P.FW / "harness" / "data" / "store_units.json",
          P.FW / "harness" / "data" / "references.json"]
ATOMS = ("O", "C", "D", "Q-b", "N")             # the confirmatory atoms; D holds the MonotoneOn3 arm (section 5)
ARMS_OF = {"O": ("O",), "C": ("C",), "D": ("D", "D-mono"), "Q-b": ("Q-b",), "N": ("N",)}
DECIDING_PROVE = ("NonnegComb weights", "point", "no parameter", "pinned point", "identity")


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def dump(x) -> str:
    return json.dumps(x, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


# ---------------------------------------------------------------- per site

def is_rename(original: str, planted: str, term: str) -> bool:
    """An O-swap of two names `a ↔ b` that is a bound-variable rename: after exchanging a and b everywhere in the
    plant, it differs from the base only at the two binder positions, and the group binding them opens with ∀ or ∃
    (under `fun` the argument order matters, so a swap there is a real change: O03, O05)."""
    a, b = [x.strip() for x in term.split("↔")]
    if " " in a or " " in b:                        # stencil values `w 1 ↔ w 2` are not bound names
        return False
    to = T.tokens(original)
    tp = [(k, {a: b, b: a}.get(v, v) if k == "id" else v) for k, v in T.tokens(planted)]
    if len(to) != len(tp):
        return False
    diff = [i for i, (x, y) in enumerate(zip(to, tp)) if x != y]
    if len(diff) != 2 or {to[diff[0]][1], to[diff[1]][1]} != {a, b}:
        return False
    for _, v in reversed(to[:diff[0]]):
        if v in ("∀", "∃", "fun", "λ"):
            return v in ("∀", "∃")
    return False


def route_class(R: dict) -> str:
    """`refute` if an os_refute can be stated; else `prove:<route>` for the first deciding os_prove route; else
    `telescoping only` (the Conserves route alone) or `none`."""
    r = R["norm"] or R["raw"]
    if r["refute"]:
        return "refute"
    names = [x["route"].split(" (")[0] for x in r["prove"]]
    for d in DECIDING_PROVE:
        if any(n.startswith(d) for n in names):
            return f"prove:{d}"
    if names:
        return "telescoping only"
    return "none"


EQ_WHY = "true literal equal to the reference's (EQUIVALENT)"


def equivalent_if_true(c: str, claims: str) -> bool:
    """A site whose plant, when TRUE (its route class says so), is EQUIVALENT to its reference: a parameter-free
    literal (a closed true statement), or any TRUE plant of a consistency identity (the identity still holds only
    when the planted term sits under a zero factor such as `(q 0 - q 0)`, so the plant's terms equal the reference's
    at every point: C07, LC-PROVED)."""
    return c == "prove:no parameter" or (claims == "consistent" and c.startswith("prove:"))


def sites(b: dict, refs: dict, store: list, spec) -> dict:
    """{atom: {"kept": [[rule, class], ...], "removed": {reason: n}}} for one base."""
    out = {}
    ref_neg = S.split(refs[b["key"]]["statement"]).neg
    for atom in ATOMS:
        kept, removed = [], {}
        for arm in ARMS_OF[atom]:
            if arm == "D" and ref_neg:
                n = len(Q.candidates([b], arm, refs, store).get(b["base"], []))
                if n:
                    removed["D rule a (refutation base)"] = removed.get("D rule a (refutation base)", 0) + n
                continue
            for pl in Q.candidates([b], arm, refs, store).get(b["base"], []):
                if pl.rule == "O-swap" and is_rename(b["statement"], pl.planted, pl.original_term):
                    removed["O-swap bound-variable rename"] = removed.get("O-swap bound-variable rename", 0) + 1
                    continue
                c = route_class(TR.full_routes(pl.planted, b["key"], refs[b["key"]], spec))
                if equivalent_if_true(c, b["claims"]):
                    removed[EQ_WHY] = removed.get(EQ_WHY, 0) + 1
                    continue
                kept.append([pl.rule, c])
        out[atom] = {"kept": sorted(kept), "removed": dict(sorted(removed.items()))}
    return out


# ---------------------------------------------------------------- the study's bases

def study_bases() -> list[dict]:
    units = {u["unit_id"]: u for u in CEN.load()["units"]}
    by_key = {u["key"]: u for u in units.values()}
    out = []
    for b in P.writer_bases():
        if b["eligible"]:
            u = by_key[b["key"]]
            out.append({**b, "source": "arm S writer text", "spec_file": u["spec_file"], "unit_id": u["unit_id"]})
    for line in UNITS.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        uid = line.split(" | ")[0].strip()
        u = units[uid]
        out.append({"base": f"unit {uid}", "kind": "reference", "key": u["key"], "cluster": u["cluster"],
                    "claims": u["claims"], "verdict": u["verdict"], "statement": u["statement"],
                    "source": "base writer run unit (reference statement stands in)", "spec_file": u["spec_file"],
                    "unit_id": uid})
    return out


# ---------------------------------------------------------------- calibration on the probe's pool

def calibration(refs: dict, store: list, spec) -> dict:
    """{atom: {class: {truth: n}}} over the probe's supply pairs (Lean truth known for every one), after the
    removals."""
    sup = json.loads(SUPPLY.read_text())
    out = {}
    for atom in ATOMS:
        tab: dict = {}
        for arm in ARMS_OF[atom]:
            truth = {r["key"]: r for r in sup[arm]}
            for b in Q.pool_bases(arm):
                for pl in Q.candidates([b], arm, refs, store).get(b["base"], []):
                    k = sha256(f"{b['key']}\n{pl.planted}".encode())[:16]
                    if arm == "D" and pl.rule == "D-shrink":
                        continue
                    if pl.rule == "O-swap" and is_rename(b["statement"], pl.planted, pl.original_term):
                        continue
                    c = route_class(TR.full_routes(pl.planted, b["key"], refs[b["key"]], spec))
                    t = truth[k]["truth"]
                    if equivalent_if_true(c, b["claims"]) and t == "TRUE":
                        continue
                    tab.setdefault(c, {}).setdefault(t, 0)
                    tab[c][t] += 1
        out[atom] = {c: dict(sorted(v.items())) for c, v in sorted(tab.items())}
    return out


def certification() -> dict:
    """{atom: {"certified": k, "drawn": n, "removed": [ids]}}: the probe's drawn plants after the removals."""
    res = json.loads(RESULTS.read_text())
    atom_of = {"O": "O", "C": "C", "D": "D", "D-mono": "D", "Q-b": "Q-b", "N": "N"}
    out = {a: {"certified": 0, "drawn": 0, "removed": []} for a in ATOMS}
    for p in res["plants"]:
        a = atom_of.get(p["arm"])
        if a is None:
            continue
        if p["rule"] == "D-shrink" or (p["rule"] == "O-swap" and is_rename(p["original"], p["planted"],
                                                                             p["site"]["original"])) or \
                (p["category"] == "EQUIVALENT" and p["truth"]["route"].startswith("os_prove: no parameter")):
            out[a]["removed"].append(f"{p['id']} ({p['label']})")
            continue
        out[a]["drawn"] += 1
        out[a]["certified"] += p["category"] in ("certified-MISMATCH", "certified-FALSE")
    return out


def build() -> dict:
    refs = Q.refs_all()
    store = Q.verified_store_units()
    spec = E.Specs()
    bases = []
    for b in study_bases():
        bases.append({k: b[k] for k in ("base", "source", "unit_id", "key", "cluster", "claims", "verdict",
                                         "spec_file")} | {"sites": sites(b, refs, store, spec)})
    return {"inputs": {str(p.relative_to(ROOT)): sha256(p.read_bytes()) for p in INPUTS},
            "atoms": list(ATOMS), "bases": bases, "calibration": calibration(refs, store, spec),
            "certification": certification()}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    s = dump(build())
    if a.check:
        ok = OUT.is_file() and OUT.read_text() == s
        print("ok" if ok else "differs: structure.json")
        return 0 if ok else 1
    OUT.write_text(s)
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
