"""Format examples for the G1-enc diff baseline: statement files of (spec, claim) pairs that are NOT among the 24
benchmark units (../units.json), printed by the same code as the v2 bundle.

Usage:
  uv run python research/next-paper/g1enc-referee/diffbase/make_examples.py           # write examples/
  uv run python research/next-paper/g1enc-referee/diffbase/make_examples.py --check   # write nothing; exit 1 if
      # an example is a benchmark unit (tag, (spec, claim_index) or (source, claim_index)), an example's piece equals
      # a piece of a benchmark unit of the same spec, or examples/ differs from what this script would write

How each example is made (no file under ../statements/ is read):
  - the spec is loaded with physverify.variational.load; the statement is the writer's
    physverify.variational.statement("verified", I, c), the same call the benchmark's statements were checked against;
  - pieces, layout and the file itself come from ../stage.py (parts_of, layout) and ../build_v2.py (compose, render);
    the spec copy is ../build_v2.py redact_spec of the source;
  - the Lean module in the header: for a spec in the benchmark's store (units.json "store") it is the module the
    store's certificate file for that claim imports, found by replaying the checker's Lean path on the store
    (papers/scheme-claims/measure_lean.Replay, as in ../stage.py; the replayed verdicts must equal the store's); for a
    spec written here it is the writer's own choice (variational.module_of).

Where the examples come from. The store has no VERIFIED claim of the four kinds outside the 24 units, and only two of
its specs outside the 24 have a claim of the four kinds at all, both discrete_momentum_conserved and REFUTED there
(Lean accepted the refutation; the "verified" statement printed here was never sent to Lean). The only other claims
are sibling claims of benchmark specs, and those share their Ld / P / Phi / J / D text with a benchmark statement
(e.g. a REFUTED update claim of a benchmark kernel has the P, J, D of the benchmark's order unit). So the DEL, update
and order examples use three small specs written for these examples (sources/, true claims, checked by `exact_check`
with the checker's exact arithmetic, never run in Lean). In every case the text is the writer's and the format is the
benchmark's. The planted example changes one constant by hand (PLANTS below).
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = HERE.parent
ROOT = REF.parents[2]
sys.path.insert(0, str(ROOT))
OUT = HERE / "examples"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


b2 = _load("g1enc_build_v2", REF / "build_v2.py")
stage = b2.stage

# (source spec, claim index); see the docstring for why three are specs written here.
SOURCES = "research/next-paper/g1enc-referee/diffbase/sources"
EXAMPLES = [
    ("benchmark/variational/anharmonic-trapezoid.json", 0),               # discrete_momentum_conserved
    (f"{SOURCES}/falling-particle-midpoint.json", 0),                     # del_equations
    (f"{SOURCES}/isotropic-oscillator-verlet.json", 0),                   # update_conserves (kernel)
    (f"{SOURCES}/duffing-symplectic-euler-map.json", 0),                  # update_conserves_order_p (update map)
    ("benchmark/variational/isotropic-oscillator-mixed-quadrature.json", 0),  # discrete_momentum_conserved, planted
]
# planted mistakes: source -> (piece, old, new, occurrence counted from 0, description)
PLANTS = {
    "benchmark/variational/isotropic-oscillator-mixed-quadrature.json":
        ("Ld", "(.lit (2 : ℚ))", "(.lit (3 : ℚ))", 1,
         "Ld: the denominator of k/2 in the potential term k/2*(x_0^2 + y_0*y_1) changed from 2 to 3"),
}


def units_json() -> dict:
    return json.loads((REF / "units.json").read_text())


def spec_rel(uid: str) -> str:
    """specs/<kernels|variational>/<name>.json, as in the v2 bundle (update maps live under variational/)."""
    if uid.startswith("benchmark/"):
        return "specs/" + uid.split("/", 1)[1]
    kind = json.loads((ROOT / uid).read_text())["kind"]
    return f"specs/{'kernels' if kind == 'kernel' else 'variational'}/{Path(uid).name}"


def replay_modules(uids: list[str]) -> dict[tuple[str, int], tuple[str, str]]:
    """(uid, claim index) -> (Lean module the store's cert file imports, store verdict), by replaying the checker on
    the benchmark's store (no Lean runs); the replayed verdicts must equal the store's."""
    from physverify import lean_backend as lb
    ml = _load("measure_lean_ro", ROOT / "papers" / "scheme-claims" / "measure_lean.py")
    store = json.loads((ROOT / units_json()["store"]).read_text())
    thunks = {uid: go for uid, kind, go in ml.units() if uid in uids}
    out = {}
    for uid in uids:
        if uid.startswith(SOURCES):
            continue
        rec = store["specs"][uid]
        captured = []
        with ml.Replay(store) as rp:
            inner = lb._run

            def run(src, timeout, inner=inner):
                captured.append(src)
                return inner(src, timeout)
            lb._run = run
            decided = thunks[uid]()
        used = [[n, h] for n, h in rp.used]
        assert not rp.pending and used == [list(x) for x in rec["theorems"]], (uid, used)
        assert decided["claims"] == rec["claims"], uid
        names = [n for n, _ in used]
        for ci, v in enumerate(rec["claims"]):
            srcs = [s for s, n in zip(captured, names) if n == f"cert_{ci}"]
            mod = re.match(r"import (\S+)", srcs[0]).group(1) if srcs else None
            out[(uid, ci)] = (mod, v["verdict"])
    return out


def exact_check(V, I, c) -> str:
    """The claim of a spec written here is true, checked with the checker's exact rational arithmetic (no Lean):
    order: judge_update_order; update_conserves: J(Phi(z)) - J(z) is identically 0; del_equations: for each law k,
    h*DEL_k + lhs_k - rhs_k is identically 0 (the law is the DEL times -h)."""
    from physverify.expr import E, var
    if c.kind == "update_conserves_order_p":
        v = V.judge_update_order(I, c).verdict
        assert v == "VERIFIED", v
        return "judge_update_order VERIFIED"
    if c.kind == "update_conserves":
        assert not V.update_defect(I, c)[0], "J(Phi(z)) - J(z) is not identically 0"
        return "J(Phi(z)) - J(z) identically 0"
    assert c.kind == "del_equations" and len(c.update) == len(I.coords), c.kind
    for d, (lhs, rhs) in zip(V.del_exprs(I), c.update):
        n, _ = V.to_ratfn(E("add", (E("mul", (var("h"), d)), E("sub", (lhs, rhs)))))
        assert not n, "h*DEL + lhs - rhs is not identically 0"
    return "h*DEL + lhs - rhs identically 0"


def example_units() -> list[dict]:
    from physverify import variational as V
    mods = replay_modules(sorted({uid for uid, _ in EXAMPLES}))
    units = []
    for uid, ci in EXAMPLES:
        I = V.load(ROOT / uid)
        c = I.claims[ci]
        is_kernel = hasattr(I, "lean_prog")
        is_var = not isinstance(I, V.UpdateMap)
        if (uid, ci) in mods:
            mod, verdict = mods[(uid, ci)]
            assert mod, (uid, ci, "no cert file in the store")
        else:
            mod, verdict = None, "not in the store; exact Python: " + exact_check(V, I, c)
        module = mod or V.module_of(I, c)
        spec = spec_rel(uid)
        tag = f"{spec.split('/')[1][:3]}-{Path(uid).stem}-c{ci}-{stage.KINDS[c.kind]}"
        u = {"tag": tag, "uid": uid, "spec": spec, "ci": ci, "kind": c.kind,
             "is_kernel": is_kernel, "is_var": is_var, "module": module, "stmt": V.statement("verified", I, c),
             "pieces": stage.parts_of(V, I, c), "layout": stage.layout(I, V), "store_verdict": verdict,
             "module_from": "store" if mod else "writer"}
        assert b2.compose(u, u["pieces"]) == u["stmt"], (tag, "compose differs from the writer")
        units.append(u)
    return units


def plant(u: dict) -> tuple[dict, str, str]:
    key, old, new, k, what = PLANTS[u["uid"]]
    v = u["pieces"][key]
    pos = [m.start() for m in re.finditer(re.escape(old), v)]
    assert len(pos) > k, (u["tag"], key, len(pos))
    pieces = dict(u["pieces"])
    pieces[key] = v[:pos[k]] + new + v[pos[k] + len(old):]
    stmt = b2.compose(u, pieces)
    assert stmt != u["stmt"]
    return pieces, stmt, what


def build() -> tuple[dict[Path, bytes], list[dict], list[dict]]:
    files, listing = {}, []
    units = example_units()
    for u in units:
        pieces, stmt, what = u["pieces"], u["stmt"], None
        if u["uid"] in PLANTS:
            pieces, stmt, what = plant(u)
        files[OUT / "statements" / f"{u['tag']}.lean"] = b2.render(u, pieces, stmt)
        files[OUT / u["spec"]] = b2.redact_spec((ROOT / u["uid"]).read_bytes())
        row = {"tag": u["tag"], "spec": u["spec"], "claim_index": u["ci"], "kind": u["kind"]}
        if what:
            row["planted"] = what
        listing.append(row)
    files[OUT / "examples.json"] = (json.dumps({"examples": listing}, indent=1, ensure_ascii=False) + "\n").encode()
    return files, listing, units


def disjoint(listing: list[dict]) -> list[str]:
    """Problems if any example is a benchmark unit."""
    bench = units_json()["units"]
    tags = {b["tag"] for b in bench}
    pairs = {(b["spec"], b["claim_index"]) for b in bench} | {(b["uid"], b["claim_index"]) for b in bench}
    src = {spec_rel(uid): uid for uid, _ in EXAMPLES}
    bad = []
    for e in listing:
        if e["tag"] in tags:
            bad.append(f"{e['tag']}: tag is a benchmark unit")
        for p in [(e["spec"], e["claim_index"]), (src[e["spec"]], e["claim_index"])]:
            if p in pairs:
                bad.append(f"{e['tag']}: {p} is a benchmark unit")
    return bad


FORMULAS = ("Ld", "J", "P", "Phi", "cs", "R")      # pieces that carry a spec formula


def overlap(units: list[dict]) -> dict[str, list[str]]:
    """Which pieces of each example (n, hi, p left out) equal the same piece of any benchmark unit, with the benchmark
    pieces made by the writer in memory (no benchmark statement file is read). A shared formula piece is a problem; a
    shared D or ctx (e.g. the same domain atoms and dimension list) is only printed."""
    from physverify import variational as V
    bench = []
    for b in units_json()["units"]:
        I = V.load(ROOT / b["uid"])
        bench.append(stage.parts_of(V, I, I.claims[b["claim_index"]]))
    return {u["tag"]: sorted({k for k, v in u["pieces"].items() if k not in ("n", "hi", "p")
                              and any(bp.get(k) == v for bp in bench)}) for u in units}


def main() -> int:
    check = "--check" in sys.argv
    files, listing, units = build()
    bad = disjoint(listing)
    for p, data in files.items():
        if check:
            if not p.is_file() or p.read_bytes() != data:
                bad.append(f"differs: {p.relative_to(ROOT)}")
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
    stray = [p for p in OUT.rglob("*") if p.is_file() and p not in files] if OUT.is_dir() else []
    for p in stray:
        if check:
            bad.append(f"extra file: {p.relative_to(ROOT)}")
        else:
            p.unlink()
    for u, (tag, shared) in zip(units, overlap(units).items()):
        print(f"{tag}: {u['store_verdict']}; module {u['module']} (from {u['module_from']}); "
              f"pieces equal to a benchmark unit's: {', '.join(shared) or 'none'}")
        bad += [f"{tag}: piece {k} equals a benchmark unit's" for k in shared if k in FORMULAS]
    for x in bad:
        print(x)
    print("ok" if not bad else f"{len(bad)} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
