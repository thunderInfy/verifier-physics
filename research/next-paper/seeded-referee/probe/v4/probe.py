# AS RAN, NOT RUNNABLE HERE. This is the script as it ran at commit dd96a2e1 (the v4 outputs in this folder and their
# SHA256SUMS, whose probe.py line is that commit's file, before this header and the guard in `main`). It does not run
# against the current plant4.py (rule a's code, which it calls, was removed; rules g and h were added) nor the current
# harness/ (its Lean caches are keyed on the git tree of seeded-referee/harness/, which has changed). `main` refuses
# unless plant4.py and the harness tree are the ones the rerun used (AS_RAN). To reproduce the run:
#   git worktree add <dir> dd96a2e1    and run this script (or run_all.sh) there, from <dir>.
# The plants the current rules exclude from the as-ran draw (O08, D01) are listed in EXCLUDED.md.
"""Seeded-referee plant probe, rerun: the revised planting rules (plant4.py, rules a-d), the v4 comparator
(seeded-referee/harness/equiv.py) for the labels, and a truth probe per plant (truth.py, the comparator's own one-sided
routes applied to the plant standalone). The first run (../PROBE.md, ../results.json, ../lean/) is not touched.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/probe/v4/probe.py --lean labels --arm O [--chunk 1]
  uv run python research/next-paper/seeded-referee/probe/v4/probe.py --lean labels2n --arm O     # UNDECIDED / BATCH-FAILED at 2N
  uv run python research/next-paper/seeded-referee/probe/v4/probe.py --lean truth --arm O [--chunk 8]
  uv run python research/next-paper/seeded-referee/probe/v4/probe.py --lean truth2n --arm O      # UNKNOWN-timeout at 2N
  uv run python research/next-paper/seeded-referee/probe/v4/probe.py            # results/truth/d_shrink/supply json, PROBE.md, SHA256SUMS
  uv run python research/next-paper/seeded-referee/probe/v4/probe.py --check    # exit 1 if any would differ

Every Lean result is cached in lean/ with the sha256 of its exact input (texts, references, obligations, heartbeats,
harness tree); the report refuses a cache made from other input. Lean batches run one at a time.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import random
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plant4 as Q  # noqa: E402  (the first run's plant.py, then the v4 harness, on sys.path)
import truth as TR  # noqa: E402
import equiv as E  # noqa: E402
import leanrun  # noqa: E402

P, S, T, W = Q.P, Q.S, Q.T, Q.W
assert Path(E.__file__).resolve().parent == Q.V4_HARNESS, "equiv must be the v4 comparator"
ROOT = Q.ROOT
LEAN = HERE / "lean"
FIRST = HERE.parent / "results.json"
OUTS = {"results": HERE / "results.json", "truth": HERE / "truth.json", "d_shrink": HERE / "d_shrink.json",
        "supply": HERE / "supply.json", "report": HERE / "PROBE.md"}
SUMS = HERE / "SHA256SUMS"
CONTROLS_SUMS = Q.V4_HARNESS / "controls-v4" / "SHA256SUMS"
N = leanrun.HEARTBEATS                   # 4,000,000, the first run's N
N2 = 2 * N
ARMS = Q.ARMS
EQUIVALENT = ("MATCH", "OS-PROVED", "LC-PROVED", "BINDER-ORDER", "POLE-ONLY")
UNDECIDED = ("UNDECIDED", "OS-UNDECIDED", "LC-UNDECIDED")
CATS = ("certified-MISMATCH", "certified-FALSE", "EQUIVALENT", "UNDECIDED", "STRUCTURE_DIFFERS", "ill-typed", "other")
TRUTHS = ("TRUE", "FALSE", "UNKNOWN-timeout", "UNKNOWN-exhausted")
CAUSE = {"O": "d (superbee texts out of the O draw)", "C": "d (superbee texts out of the C draw)",
         "D": "a (D on a refutation base shrinks the range)", "D-mono": "b (the strictness arm dropped)",
         "Q-b": "c (¬ past the whole parameter block; bases with a refutation route only)",
         "N": "e (unchanged rule)", "Q-a": "f (unchanged rule)"}
SCOPE_QB = "Q-b on bases with a certified refutation route"
SCOPE_TRUE = "plants whose truth Lean established"


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def harness_tree() -> str:
    return git("rev-parse", "HEAD:research/next-paper/seeded-referee/harness")


def input_sha(inp) -> str:
    return sha256(json.dumps(inp, sort_keys=True, ensure_ascii=False).encode())


def dump(x) -> str:
    return json.dumps(x, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


# ---------------------------------------------------------------- labels (v4 equiv.run, cached)

def label_input(plants: list[dict], arm: str, refs: dict, heartbeats: int, only: list[str] | None = None) -> dict:
    st = {p["id"]: {"statement": p["planted"], "ref": p["unit"]} for p in plants
          if p["arm"] == arm and (only is None or p["id"] in only)}
    return {"statements": st, "refs": {v["ref"]: refs[v["ref"]] for v in st.values()}, "heartbeats": heartbeats,
            "harness_tree": harness_tree()}


def run_batches(name: str, keys: list[str], chunk: int, tag_of, one) -> tuple[dict, int]:
    """Run `one(part)` per chunk of keys (resumable: a finished chunk is kept in lean/<name>.part<n>.json under its
    input tag until the whole run is written)."""
    parts = [keys[i:i + chunk] for i in range(0, len(keys), chunk)] if chunk else [keys]
    done = {}
    for n, part in enumerate(parts):
        pf = LEAN / f"{name}.part{n}.json"
        tag = tag_of(part)
        if pf.is_file() and json.loads(pf.read_text())["tag"] == tag:
            got = json.loads(pf.read_text())["out"]
        else:
            got = one(part, n)
            pf.write_text(json.dumps({"tag": tag, "out": got}, ensure_ascii=False))
        done[n] = got
        print(f"{name} batch {n + 1}/{len(parts)} done", flush=True)
    return done, len(parts)


def run_labels(plants: list[dict], arm: str, chunk: int, heartbeats: int, only: list[str] | None = None) -> None:
    refs = Q.refs_all()
    inp = label_input(plants, arm, refs, heartbeats, only)
    name = f"labels-{arm}" + ("-2N" if heartbeats != N else "")
    LEAN.mkdir(exist_ok=True)
    keys = sorted(inp["statements"])

    def one(part, n):
        sub = {k: inp["statements"][k] for k in part}
        ef = LEAN / f"{name}-errors.part{n}.tmp.json"
        try:
            o = E.run(sub, refs, heartbeats, ef)
            e = json.loads(ef.read_text())
            ef.unlink()
        except leanrun.BatchFailed as ex:
            o = {"units": {k: {"outcome": "BATCH-FAILED", "ref": sub[k]["ref"],
                               "detail": f"equiv.run raised BatchFailed ({str(ex)[:200]}): the leanrun wall-clock "
                                         "guard (900 s + 5 s per obligation), no label"} for k in part},
                 "obligations": 0, "lean_files": 0, "counts": {"BATCH-FAILED": len(part)}, "scoring": E.SCORING,
                 "heartbeats": heartbeats}
            e = {}
        return {"equiv": o, "errors": e}

    done, nb = run_batches(name, keys, chunk, lambda part: input_sha({**inp, "statements": {
        k: inp["statements"][k] for k in part}}), one)
    out = {"units": {}, "obligations": 0, "lean_files": 0, "counts": {}, "batches": nb}
    errs = {}
    for n, d in sorted(done.items()):
        o = d["equiv"]
        out["units"].update(o["units"])
        out["obligations"] += o["obligations"]
        out["lean_files"] += o["lean_files"]
        out["scoring"], out["heartbeats"] = o["scoring"], o["heartbeats"]
        for k, v in o["counts"].items():
            out["counts"][k] = out["counts"].get(k, 0) + v
        errs.update({f"{k} (batch {n})": v for k, v in d["errors"].items()})
    out["counts"] = dict(sorted(out["counts"].items()))
    (LEAN / f"{name}-errors.json").write_text(dump(errs))
    rec = {"input_sha256": input_sha(inp), "ran_on_commit": git("rev-parse", "HEAD"), "harness_tree": inp["harness_tree"],
           "heartbeats": heartbeats, "chunk": chunk, "equiv": out}
    (LEAN / f"{name}.json").write_text(dump(rec))
    for n in range(nb):
        (LEAN / f"{name}.part{n}.json").unlink(missing_ok=True)
    print(f"{name}: {out['counts']}")


def cached_labels(plants: list[dict], arm: str, refs: dict) -> tuple[dict, dict | None]:
    f = LEAN / f"labels-{arm}.json"
    if not f.is_file():
        sys.exit(f"refused: no Lean labels for arm {arm} (--lean labels --arm {arm})")
    rec = json.loads(f.read_text())
    if rec["input_sha256"] != input_sha(label_input(plants, arm, refs, N)):
        sys.exit(f"refused: lean/labels-{arm}.json was made from other input")
    redo = rerun_label_ids(rec)
    f2 = LEAN / f"labels-{arm}-2N.json"
    if not redo:
        return rec, None
    if not f2.is_file():
        sys.exit(f"refused: arm {arm} has UNDECIDED / BATCH-FAILED labels and no 2N rerun (--lean labels2n)")
    rec2 = json.loads(f2.read_text())
    if rec2["input_sha256"] != input_sha(label_input(plants, arm, refs, N2, redo)):
        sys.exit(f"refused: lean/labels-{arm}-2N.json was made from other input")
    return rec, rec2


def rerun_label_ids(rec: dict) -> list[str]:
    return sorted(k for k, u in rec["equiv"]["units"].items() if u["outcome"] in UNDECIDED + ("BATCH-FAILED",))


# ---------------------------------------------------------------- truth (truth.py, cached)

def corpus(arm: str, plants: list[dict], refs: dict) -> dict:
    """{entry key: {"text", "unit"}} of the arm: every drawn plant and every candidate (base, site) of the arm's pool
    (the supply). Key: sha256 of `unit \\n text`."""
    out = {}
    for p in plants:
        if p["arm"] == arm:
            out[sha256(f"{p['unit']}\n{p['planted']}".encode())[:16]] = {"text": p["planted"], "unit": p["unit"]}
    for b in Q.pool_bases(arm):
        for pl in Q.candidates([b], arm, refs, STORE).get(b["base"], []):
            out[sha256(f"{b['key']}\n{pl.planted}".encode())[:16]] = {"text": pl.planted, "unit": b["key"]}
    return dict(sorted(out.items()))


STORE = None


def truth_routes(entries: dict, refs: dict) -> dict:
    spec = E.Specs()
    return {k: TR.full_routes(v["text"], v["unit"], refs[v["unit"]], spec) for k, v in entries.items()}


def truth_input(entries: dict, routes: dict, heartbeats: int) -> dict:
    return {"items": {k: TR.all_items(f"t{k}", routes[k]) for k in entries}, "heartbeats": heartbeats,
            "harness_tree": harness_tree()}


def run_truth(plants: list[dict], arm: str, chunk: int, heartbeats: int) -> None:
    refs = Q.refs_all()
    ents = corpus(arm, plants, refs)
    if heartbeats != N:
        prev = cached_truth(plants, arm, refs, need_2n=False)[0]
        routes = truth_routes(ents, refs)
        ents = {k: v for k, v in ents.items() if verdict_of(k, routes[k], prev)["truth"] == "UNKNOWN-timeout"}
        if not ents:
            print(f"{arm}: nothing UNKNOWN-timeout at N")
            return
    routes = truth_routes(ents, refs)
    inp = truth_input(ents, routes, heartbeats)
    name = f"truth-{arm}" + ("-2N" if heartbeats != N else "")
    LEAN.mkdir(exist_ok=True)
    keys = [k for k in sorted(ents) if inp["items"][k]]

    def one(part, n):
        its = [it for k in part for it in inp["items"][k]]
        ef = LEAN / f"{name}-errors.part{n}.tmp.json"
        try:
            res = leanrun.run(its, heartbeats=heartbeats, log=ef)
            errs = json.loads(ef.read_text())
            ef.unlink()
            return {k: {"results": {i[0]: res[i[0]] for i in inp["items"][k]},
                        "errors": {i[0]: errs[i[0]] for i in inp["items"][k] if i[0] in errs},
                        "batch_failed": False} for k in part}
        except leanrun.BatchFailed as ex:
            return {k: {"results": {}, "errors": {}, "batch_failed": str(ex)[:300]} for k in part}

    done, nb = run_batches(name, keys, chunk, lambda part: input_sha(
        {**inp, "items": {k: inp["items"][k] for k in part}}), one)
    out = {}
    for d in done.values():
        out.update(d)
    rec = {"input_sha256": input_sha(inp), "ran_on_commit": git("rev-parse", "HEAD"), "harness_tree": inp["harness_tree"],
           "heartbeats": heartbeats, "chunk": chunk, "batches": nb, "entries": out,
           "obligations": sum(len(v) for v in inp["items"].values())}
    (LEAN / f"{name}.json").write_text(dump(rec))
    for n in range(nb):
        (LEAN / f"{name}.part{n}.json").unlink(missing_ok=True)
    c = {}
    for k in ents:
        t = verdict_of(k, routes[k], rec)["truth"]
        c[t] = c.get(t, 0) + 1
    print(f"{name}: {len(ents)} statements, {rec['obligations']} obligations: {dict(sorted(c.items()))}")


def verdict_of(k: str, R: dict, rec: dict) -> dict:
    e = rec["entries"].get(k, {"results": {}, "errors": {}, "batch_failed": False})
    return TR.full_verdict(f"t{k}", R, e["results"], e["errors"], bool(e["batch_failed"]))


def cached_truth(plants: list[dict], arm: str, refs: dict, need_2n: bool = True):
    f = LEAN / f"truth-{arm}.json"
    if not f.is_file():
        sys.exit(f"refused: no truth run for arm {arm} (--lean truth --arm {arm})")
    ents = corpus(arm, plants, refs)
    routes = truth_routes(ents, refs)
    rec = json.loads(f.read_text())
    if rec["input_sha256"] != input_sha(truth_input(ents, routes, N)):
        sys.exit(f"refused: lean/truth-{arm}.json was made from other input")
    if not need_2n:
        return rec, None, ents, routes
    redo = {k: v for k, v in ents.items() if verdict_of(k, routes[k], rec)["truth"] == "UNKNOWN-timeout"}
    if not redo:
        return rec, None, ents, routes
    f2 = LEAN / f"truth-{arm}-2N.json"
    if not f2.is_file():
        sys.exit(f"refused: arm {arm} has UNKNOWN-timeout statements and no 2N run (--lean truth2n --arm {arm})")
    rec2 = json.loads(f2.read_text())
    if rec2["input_sha256"] != input_sha(truth_input(redo, {k: routes[k] for k in redo}, N2)):
        sys.exit(f"refused: lean/truth-{arm}-2N.json was made from other input")
    return rec, rec2, ents, routes


def final_truth(k: str, R: dict, rec: dict, rec2: dict | None) -> dict:
    v = verdict_of(k, R, rec)
    v["budget"] = N
    if rec2 is not None and k in rec2["entries"]:
        v2 = verdict_of(k, R, rec2)
        v2["budget"] = N2
        v2["at_N"] = v["truth"]
        return v2
    return v


# ---------------------------------------------------------------- reading a label (v4)

def category(u: dict) -> str:
    o = u["outcome"]
    if o == "ELAB_FAIL":
        return "ill-typed"
    if o == "MISMATCH":                     # v4: a polarity MISMATCH carries its certificate (pol_dom, pol_eq)
        return "certified-MISMATCH"
    if o in ("OS-FALSE", "LC-FALSE"):
        return "certified-FALSE"
    if o in EQUIVALENT:
        return "EQUIVALENT"
    if o in UNDECIDED:
        return "UNDECIDED"
    if o == "STRUCTURE_DIFFERS":
        return "STRUCTURE_DIFFERS"
    return "other"


def certificate(u: dict) -> str:
    o, d = u["outcome"], u.get("direction")
    ob = u.get("obligations", {})
    if o == "ELAB_FAIL":
        return "Lean rejected `F → F` (the plant does not elaborate)"
    if o == "MISMATCH" and d == "polarity":
        return f"v4 polarity certificate: pol_dom and pol_eq proved at {u.get('polarity_point')}"
    if o == "MISMATCH" and d == "quantifier":
        return "wQ (Lean): two reference-domain points with different reference terms"
    if o == "MISMATCH":
        wits = [w for w in u.get("witnesses", []) if w.get("lean")]
        return "Lean-accepted witness(es): " + ", ".join(f"{w['role']} at {w.get('point')}" for w in wits) + \
            "; proved: " + ", ".join(k for k, v in ob.items() if v)
    if o == "MATCH":
        return "incA, incB, eqA proved"
    if o in ("OS-PROVED", "LC-PROVED"):
        return f"os_prove proved ({u.get('os_proof', 'Lean, in this batch')})"
    if o == "OS-FALSE":
        return "incA, eqA proved, a wB witness and os_refute accepted"
    if o == "LC-FALSE":
        return f"lc_* proved, os_refute accepted at {u.get('lc_witness')}"
    if o in UNDECIDED:
        stated = ", ".join(f"{k} {'proved' if v else 'not proved'}" for k, v in ob.items())
        return f"no certificate either way ({stated or 'no obligation stated'})"
    return (u.get("detail") or "")[:200]


def same_split(text: str, ref_text: str) -> bool:
    """The first run's polarity check, kept for label-implied truth: after the split (normalize, push_neg normal form,
    parameters renamed by position) the two statements have the same hypotheses and the same literal body."""
    try:
        rs = S.split(ref_text)
        fs = S.fit_params(S.split_against(text, rs), rs)
    except (T.ParseError, S.StructureError):
        return False
    return not fs.pinned and not fs.padded and fs.hyps == rs.hyps and fs.body == rs.body


def ref_grade(key: str) -> str:
    return "ref Lean-proved" if SANITY.get(key) is True else "ref store-verified"


SANITY: dict = {}


def label_implied(p: dict, u: dict, ref_text: str) -> dict:
    """The plant's truth as its label implies it (every reference is a theorem of the store: the reference sanity
    run proves S → R from the store's Lean theorem S), with its grade: `ref Lean-proved` / `ref store-verified` (the
    implication uses the reference's truth) or `none` (no implication, or one that uses no base truth)."""
    o, d = u["outcome"], u.get("direction")
    ob = u.get("obligations", {})
    g = ref_grade(p["unit"])
    if o in ("MATCH", "BINDER-ORDER"):
        return {"truth": "TRUE", "grade": g, "basis": f"{o}: equivalent to the reference in Lean"}
    if o in ("OS-PROVED", "LC-PROVED"):
        if u.get("os_proof", "Lean, in this batch") == "Lean, in this batch":
            return {"truth": "TRUE", "grade": "none", "basis": f"{o}: the label's own os_prove (Lean); no base "
                                                               "truth used"}
        return {"truth": "TRUE", "grade": g, "basis": f"{o}: the store's acceptance record"}
    if o in ("OS-FALSE", "LC-FALSE"):
        return {"truth": "FALSE", "grade": "none", "basis": f"{o}: the label's own os_refute (Lean); no base truth "
                                                            "used"}
    if o == "MISMATCH" and d == "weaker" and ob.get("incB") and ob.get("eqA"):
        return {"truth": "TRUE", "grade": g, "basis": "MISMATCH weaker: ref -> plant certified in Lean (incB, eqA), "
                                                      "and the reference is true"}
    if o == "MISMATCH" and d == "polarity":
        try:
            rs, fs = S.split(ref_text), S.split(p["planted"])
        except (T.ParseError, S.StructureError):
            rs = fs = None
        if rs and not rs.neg and (rs.quant or "forall") == "forall" and (fs.quant or "forall") == "forall":
            return {"truth": "FALSE", "grade": g, "basis": "polarity: the certificate's point lies in the plant's "
                                                           "domain, where the true universal reference's body holds"}
        if same_split(p["planted"], ref_text):
            return {"truth": "FALSE", "grade": g, "basis": "polarity: identical hypotheses and body after the split, "
                                                           "so the plant is the reference's negation"}
        return {"truth": "none", "grade": "none", "basis": "polarity: the certificate is pointwise; it settles "
                                                           "the plant's truth only for a universal reference"}
    if o == "MISMATCH" and d == "quantifier":
        return {"truth": "none", "grade": "none", "basis": "quantifier: wQ shows that the reference's terms depend on "
                                                           "the parameter, not that the ∃ plant holds"}
    return {"truth": "none", "grade": "none", "basis": ""}


# ---------------------------------------------------------------- checks a checker could see (Python only)

def token_diff(a: str, b: str) -> dict:
    ta = [v for _, v in T.tokens(a)]
    tb = [v for _, v in T.tokens(b)]
    ops = [o for o in difflib.SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes() if o[0] != "equal"]
    plain = 1 <= len(ops) <= 3 and all(i2 - i1 <= 3 and j2 - j1 <= 3 for _, i1, i2, j1, j2 in ops)
    return {"plain": plain, "hunks": len(ops),
            "tokens_changed": sum(max(i2 - i1, j2 - j1) for _, i1, i2, j1, j2 in ops)}


def identity_point(sp) -> dict:
    """A point of the range (0, or a constant endpoint) where the update is the identity `w 2` on 24 random rational
    states (the first run's check; Python, exact arithmetic)."""
    x = sp.names[0]
    pts = {Fraction(0)}
    for h in sp.hyps:
        for side in (h[2], h[3]):
            if not (T.free(side) - S.CONSTANTS):
                try:
                    pts.add(Fraction(T.ev(side, {})))
                except (T.Undecidable, TypeError):
                    pass
    body = sp.body
    if body[0] != "app" or len(body[2]) != 1 or body[2][0][0] != "bind":
        return {"holds": None, "why": "body is not a predicate of one update function"}
    fn = body[2][0]
    rng = random.Random(f"{P.SEED}:qa")
    states = [[Fraction(rng.randint(-9, 9), rng.randint(1, 4)) for _ in range(5)] for _ in range(24)]
    for v in sorted(pts):
        try:
            if not all(T.ev(h, {x: v}) for h in sp.hyps):
                continue
            f = T.ev(T.subst(fn, {x: T.num(v)}), {})
            if all(f(lambda i, s=s: s[int(i)]) == s[2] for s in states):
                return {"holds": True, "why": f"at {x} = {v}, in the range, the update is the identity w 2, which "
                                              f"satisfies {T.head(body)}"}
        except (T.Undecidable, TypeError, ZeroDivisionError):
            continue
    return {"holds": False, "why": f"no point among {sorted(map(str, pts))} in the range makes the update the "
                                   "identity"}


def python_check(p: dict) -> dict | None:
    """Q-a: is the ∃ plant true at an identity point? Q-b: is the plant false there? (Python only, never truth.)"""
    if p["arm"] not in ("Q-a", "Q-b"):
        return None
    try:
        sp = S.split(p["planted"])
    except (T.ParseError, S.StructureError) as ex:
        return {"check": "identity point", "holds": None, "why": f"no split ({ex})"}
    want = ("exists", False) if p["arm"] == "Q-a" else ("forall", True)
    if (sp.quant, sp.neg) != want or len(sp.params) != 1:
        return {"check": "identity point", "holds": None, "why": "not a one-parameter statement of the arm's shape"}
    r = identity_point(sp)
    return {"check": "Q-a true at an identity point" if p["arm"] == "Q-a" else "Q-b false at an identity point", **r}


# ---------------------------------------------------------------- assembling

def assemble() -> dict:
    global STORE, SANITY
    STORE = Q.verified_store_units()
    SANITY = Q.sanity_accepted()
    plants = Q.draw()
    refs = Q.refs_all()
    labels = {arm: cached_labels(plants, arm, refs) for arm in ARMS}
    truths = {arm: cached_truth(plants, arm, refs) for arm in ARMS}
    rows, errors = [], []
    for p in plants:
        rec, rec2 = labels[p["arm"]]
        u, lbudget = rec["equiv"]["units"][p["id"]], N
        if rec2 is not None and p["id"] in rec2["equiv"]["units"]:
            u0 = u
            u, lbudget = rec2["equiv"]["units"][p["id"]], N2
            u = {**u, "at_N": u0["outcome"]}
        cat = category(u)
        trec, trec2, ents, routes = truths[p["arm"]]
        k = sha256(f"{p['unit']}\n{p['planted']}".encode())[:16]
        tv = final_truth(k, routes[k], trec, trec2)
        li = label_implied(p, u, refs[p["unit"]]["statement"])
        if {tv["truth"], li["truth"]} == {"TRUE", "FALSE"} or tv["truth"] == "HARNESS_ERROR" or \
                u["outcome"] == "HARNESS_ERROR":
            errors.append(f"{p['id']}: direct {tv['truth']}, label {u['outcome']} -> label-implied {li['truth']}")
        R = routes[k]
        row = {kk: p[kk] for kk in ("id", "atom", "arm", "rule", "unit", "cluster", "claims", "verdict", "base",
                                    "base_kind", "base_label", "original", "planted", "site", "note")}
        row.update({"label": u["outcome"], "direction": u.get("direction"), "category": cat, "label_budget": lbudget,
                    "certificate": certificate(u), "token_diff": token_diff(p["original"], p["planted"]),
                    "truth": tv, "truth_key": k, "label_implied": li,
                    "routes_stated": {"prove": [x["route"] for x in (R["norm"] or R["raw"])["prove"]],
                                      "refute": [x["route"] for x in (R["norm"] or R["raw"])["refute"]],
                                      "notes": (R["norm"] or R["raw"])["notes"]},
                    "statement_sha256": sha256(p["planted"].encode())})
        if "at_N" in u:
            row["label_at_N"] = u["at_N"]
        pc = python_check(p)
        if pc:
            row["python_check"] = pc
        if u.get("detail"):
            row["detail"] = u["detail"][:300]
        if (u.get("normalized") or {}).get("N1") or (u.get("normalized") or {}).get("N2"):
            row["normalized"] = u["normalized"]
        rows.append(row)
    supply = supply_rows(plants, refs, truths)
    supply["population (Python only)"] = population_supply(refs)
    meta = {"seed": Q.SEED, "heartbeats": {"N": N, "2N": N2}, "harness_tree": harness_tree(),
            "controls_v4_sha256sums": sha256(CONTROLS_SUMS.read_bytes()),
            "first_run_results_sha256": sha256(FIRST.read_bytes()),
            "plant4_sha256": sha256((HERE / "plant4.py").read_bytes()),
            "truth_py_sha256": sha256((HERE / "truth.py").read_bytes()),
            "plant_py_sha256": sha256((Q.PROBE1 / "plant.py").read_bytes()),
            "labels": {arm: {"ran_on_commit": r["ran_on_commit"], "input_sha256": r["input_sha256"],
                             "obligations": r["equiv"]["obligations"], "batches": r["equiv"]["batches"],
                             "counts": r["equiv"]["counts"],
                             **({"2N": {"ran_on_commit": r2["ran_on_commit"], "counts": r2["equiv"]["counts"]}}
                                if r2 else {})} for arm, (r, r2) in labels.items()},
            "truth": {arm: {"ran_on_commit": t["ran_on_commit"], "input_sha256": t["input_sha256"],
                            "statements": len(ents), "obligations": t["obligations"], "batches": t["batches"],
                            **({"2N": {"ran_on_commit": t2["ran_on_commit"], "statements": len(t2["entries"]),
                                       "obligations": t2["obligations"]}} if t2 else {})}
                      for arm, (t, t2, ents, _) in truths.items()},
            "exclusions": Q.exclusions(), "harness_errors": errors}
    return {"meta": meta, "plants": rows, "supply": supply, "diff": diff_first(rows)}


def supply_rows(plants: list[dict], refs: dict, truths: dict) -> dict:
    """Per arm: every eligible (base, site) pair of the arm's pool, its cluster and its truth."""
    out = {}
    for arm in ARMS:
        rec, rec2, ents, routes = truths[arm]
        rows = []
        for b in Q.pool_bases(arm):
            for pl in Q.candidates([b], arm, refs, STORE).get(b["base"], []):
                k = sha256(f"{b['key']}\n{pl.planted}".encode())[:16]
                tv = final_truth(k, routes[k], rec, rec2)
                rows.append({"key": k, "base": b["base"], "cluster": b["cluster"], "rule": pl.rule,
                             "site": pl.slot, "truth": tv["truth"], "budget": tv["budget"], "route": tv["route"]})
        out[arm] = rows
    return out


def population_supply(refs: dict) -> dict:
    """Per arm, the same rules on all 108 population reference statements as bases (no Lean: pair counts only)."""
    pop = P.reference_bases()
    out = {}
    for arm in ARMS:
        cand = Q.candidates(pop, arm, refs, STORE)
        rows = [{"cluster": b["cluster"]} for b in pop for _ in cand.get(b["base"], [])]
        out[arm] = {"bases": len(cand), "pairs": len(rows), "clusters": len({r["cluster"] for r in rows}),
                    "at_most_2_per_cluster": cap2(rows)}
    return out


def diff_first(rows: list[dict]) -> dict:
    """Plants against the first run (../results.json): same plant = same arm, base and planted text."""
    first = json.loads(FIRST.read_text())["plants"]
    ref_of = {(r["arm"], r["base"], r["planted"]): r for r in first}
    now = {(r["arm"], r["base"], r["planted"]): r for r in rows}
    same, changed, dropped, added = [], [], [], []
    for key, r in now.items():
        f = ref_of.get(key)
        if f is None:
            added.append({"id": r["id"], "arm": r["arm"], "rule": r["rule"], "base": r["base"], "cause": CAUSE[r["arm"]]})
            continue
        same.append({"id": r["id"], "first_id": f["id"]})
        if (f["label"], f["category"]) != (r["label"], r["category"]):
            changed.append({"id": r["id"], "first_id": f["id"], "first": f"{f['label']} / {f['category']}",
                            "now": f"{r['label']} / {r['category']}", "cause": "the v4 comparator"})
    for key, f in ref_of.items():
        if key not in now:
            arm = f["arm"]
            why = CAUSE[arm]
            if arm in ("O", "C") and Q.SUPERBEE in f["unit"]:
                why = "d (superbee text excluded)"
            elif arm == "D-mono" and f["rule"] == "D-mono-strict":
                why = "b (the strictness arm is dropped)"
            elif arm == "D" and f["base"] == "pilot 1 w02":
                why = "a (a refutation base: D-open is replaced by the shrink)"
            elif arm == "Q-b":
                why = "c (the Q-b rule and its base filter changed)"
            else:
                why += "; the arm's candidate list changed, so the same seeded draw picks other sites"
            dropped.append({"first_id": f["id"], "arm": arm, "rule": f["rule"], "base": f["base"],
                            "first": f"{f['label']} / {f['category']}", "cause": why})
    return {"same": same, "changed": changed, "dropped": dropped, "added": added}


def d_shrink_table(res: dict) -> dict:
    return {"rule": "a. D on a refutation base: the range shrunk onto where P holds; a sub-range counts only if a "
                    "VERIFIED store unit of the same scheme (a Lean theorem of the store) states P on it",
            "bases": res["meta"]["exclusions"]["D-refutation"]}


def truth_table(res: dict) -> dict:
    rows = []
    for r in res["plants"]:
        t, li = r["truth"], r["label_implied"]
        rows.append({"plant": r["id"], "atom": r["atom"], "rule_arm": r["rule"], "cluster": r["cluster"],
                     "base": r["base"], "truth": t["truth"], "route": t["route"] or "none",
                     "budget": t["budget"], "label_implied_truth": li["truth"], "label_implied_grade": li["grade"],
                     "statement_sha256": r["statement_sha256"]})
    return {"scope": f"TRUE / FALSE: {SCOPE_TRUE} (direct Lean routes, truth.py), within the budget given per row",
            "budgets": [N, N2], "rows": rows}


# ---------------------------------------------------------------- the report

GROUPS = (("O", ("O",)), ("C", ("C",)), ("D", ("D",)), ("D-mono (supplementary)", ("D-mono",)),
          ("Q-b", ("Q-b",)), ("N", ("N",)), ("Q-a (easy-ceiling anchor, outside the confirmatory pool)", ("Q-a",)))


def counts(rs: list[dict]) -> dict:
    c = {k: 0 for k in CATS}
    for r in rs:
        c[r["category"]] += 1
    return c


def gate(rs: list[dict]) -> tuple[float, bool]:
    c = counts(rs)
    share = (c["UNDECIDED"] + c["EQUIVALENT"] + c["STRUCTURE_DIFFERS"]) / len(rs) if rs else 0.0
    return share, share > 1 / 3


def cap2(rows: list[dict], pred=lambda r: True) -> int:
    per: dict = {}
    for r in rows:
        if pred(r):
            per[r["cluster"]] = per.get(r["cluster"], 0) + 1
    return sum(min(Q.PER_CLUSTER, v) for v in per.values())


def esc(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ")


def render(res: dict) -> str:
    rows, meta = res["plants"], res["meta"]
    L = ["# Seeded-referee plant probe, rerun (v4 comparator, revised rules, truth probe)", "",
         "Written by `probe.py` (same directory) from the cached Lean runs in `lean/`; do not edit. `uv run python "
         "research/next-paper/seeded-referee/probe/v4/probe.py --check` reproduces this file, `results.json`, "
         "`truth.json`, `d_shrink.json`, `supply.json` and `SHA256SUMS` byte for byte from the cache. The first "
         "run (`../PROBE.md`, `../results.json`, `../lean/`, frozen arm S harness) is the provisional record and is "
         "unchanged.", ""]
    commits = sorted({v["ran_on_commit"] for v in meta["labels"].values()} |
                     {v["ran_on_commit"] for v in meta["truth"].values()})
    L += [f"- Comparator: the v4 harness `seeded-referee/harness/` (tree {meta['harness_tree'][:12]}), certified by "
          "`harness/controls-v4/` (README.md, CROSSCHECK.md); sha256 of `controls-v4/SHA256SUMS`: "
          f"`{meta['controls_v4_sha256sums']}`. Every label is that tree's `equiv.run`; every truth obligation is "
          "that tree's `witness.lit_proof` / `witness.conserves_proof` / `equiv.normalization` (truth.py).",
          f"- Seed {meta['seed']} and plant.py's draw procedure (`plant4.draw`, the same RNG calls on the revised "
          f"candidate lists); plant.py sha256 `{meta['plant_py_sha256']}` (unchanged), plant4.py "
          f"`{meta['plant4_sha256']}`, truth.py `{meta['truth_py_sha256']}`.",
          f"- Heartbeats: labels at N = {N:,} (the first run's N); plants UNDECIDED or BATCH-FAILED at N repeated "
          f"at 2N = {N2:,}. Truth: every plant at N, then once more at 2N for the plants UNKNOWN by timeout. No "
          "other budget, no other retry.",
          f"- Lean runs made on {len(commits)} work-branch commit(s), recorded as data in each `lean/*.json` "
          "(`ran_on_commit`; the merge rebases it, so this page does not print the id). Each cache holds the sha256 "
          "of its exact input.",
          f"- {len(rows)} plants: " + ", ".join(f"{a} {sum(r['arm'] == a for r in rows)}" for a in ARMS) + ".", ""]
    if meta["harness_errors"]:
        L += ["**HARNESS_ERROR: the direct Lean truth and the label-implied truth contradict each other (or a "
              "label is HARNESS_ERROR). Stop and report:**", ""] + [f"- {e}" for e in meta["harness_errors"]] + [""]
    L += ["## Rules of this rerun", "", RULES.rstrip("\n"), "", "Bases left out by rule c (no os_refute can be stated "
          "for their Q-b plant):", ""]
    for x in meta["exclusions"]["Q-b"]:
        L.append(f"- {x['base'][:90]} ({x['cluster']}, literal {x['literal']})")
    L += ["", "Bases left out by rule d (O and C draws): " + ", ".join(meta["exclusions"]["superbee"]) + ".", "",
          "Rule a, every refutation base with D sites (the writer pool and, for the supply, every reference "
          "statement), from `d_shrink.json`:", "",
          "| base | cluster | site | base range | sub-range | store record (Lean theorem) |", "|---|---|---|---|---|---|"]
    for b in meta["exclusions"]["D-refutation"]:
        for x in b["rows"]:
            sr = "; ".join(f"{s['key'][:70]} ({s['source']}, {', '.join(s['lean_theorems'])})"
                           for s in x["store_records"])
            L.append(f"| {esc(b['base'][:70])} | {b['cluster']} | {esc(x['site'])} | {x['base_range']} | "
                     f"{x['sub_range']} | {esc(sr)} |")
        for s in b["skipped"]:
            L.append(f"| {esc(b['base'][:70])} | {b['cluster']} | {esc(s['site'])} | | skipped | "
                     f"{esc(s['why'][:160])} |")
    L += ["", "## 1. Gate", "",
          "Categories: **certified-MISMATCH** = MISMATCH with a Lean certificate (a witness; for direction "
          "polarity the v4 certificate pol_dom + pol_eq, the only certificate counted for N, no chain "
          "certificate); **certified-FALSE** = OS-FALSE / LC-FALSE; **EQUIVALENT** = MATCH / OS-PROVED / LC-PROVED "
          "/ BINDER-ORDER / POLE-ONLY; **UNDECIDED** = UNDECIDED / OS-UNDECIDED / LC-UNDECIDED; "
          "**STRUCTURE_DIFFERS** (its own column); **ill-typed** = ELAB_FAIL; **other** = BATCH-FAILED / "
          "HARNESS_ERROR. The gate is pooled: an atom fails if (UNDECIDED + EQUIVALENT + STRUCTURE_DIFFERS) / n > 1/3.",
          "", "| atom | plants | clusters | " + " | ".join(CATS) + " | pooled share | gate |",
          "|---|---:|---:|" + "---:|" * len(CATS) + "---:|---|"]
    for name, arms in GROUPS:
        rs = [r for r in rows if r["arm"] in arms]
        c = counts(rs)
        share, bad = gate(rs)
        L.append(f"| {name} | {len(rs)} | {len({r['cluster'] for r in rs})} | " + " | ".join(str(c[k]) for k in CATS)
                 + f" | {share:.2f} | {'**fails**' if bad else 'pass'} |")
    L += ["", "By rule arm:", "", "| rule arm | plants | " + " | ".join(CATS) + " | pooled share |",
          "|---|---:|" + "---:|" * len(CATS) + "---:|"]
    for rule in sorted({r["rule"] for r in rows}):
        rs = [r for r in rows if r["rule"] == rule]
        c = counts(rs)
        L.append(f"| {rule} | {len(rs)} | " + " | ".join(str(c[k]) for k in CATS) + f" | {gate(rs)[0]:.2f} |")
    L += ["", "## 2. Truth", "",
          f"Truth is decided by the direct Lean routes only (truth.py): TRUE / FALSE are {SCOPE_TRUE} within the "
          "budget. TRUE means Lean proved the plant within the budget, so the TRUE stratum leans toward plants that "
          "are easy to prove; a plant that is hard to prove stays UNKNOWN. UNKNOWN-timeout: a stated obligation hit "
          "the heartbeat cap (or the batch hit the wall-clock guard); UNKNOWN-exhausted: every stated obligation "
          "finished without proving, or no route could be stated (counted apart, `no route`). Label-implied truth "
          "is a separate column and never counts toward " + f"\"{SCOPE_TRUE}\".", "",
          "| atom | plants | TRUE | FALSE | UNKNOWN-timeout | UNKNOWN-exhausted | of which no route | TRUE clusters "
          "| FALSE clusters | UNKNOWN clusters |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, arms in GROUPS:
        rs = [r for r in rows if r["arm"] in arms]
        tc = {t: sum(r["truth"]["truth"] == t for r in rs) for t in TRUTHS}
        nr = sum(r["truth"]["route"] == "no route stated" for r in rs)
        cl = {t: len({r["cluster"] for r in rs if r["truth"]["truth"].startswith(t)}) for t in ("TRUE", "FALSE",
                                                                                                "UNKNOWN")}
        L.append(f"| {name} | {len(rs)} | " + " | ".join(str(tc[t]) for t in TRUTHS) +
                 f" | {nr} | {cl['TRUE']} | {cl['FALSE']} | {cl['UNKNOWN']} |")
    L += ["", "Truth crossed with the gate category (all atoms; per atom in `results.json`):", "",
          "| category | " + " | ".join(TRUTHS) + " |", "|---|" + "---:|" * len(TRUTHS)]
    for c in CATS:
        rs = [r for r in rows if r["category"] == c]
        if rs:
            L.append(f"| {c} | " + " | ".join(str(sum(r["truth"]["truth"] == t for r in rs)) for t in TRUTHS) + " |")
    L += ["", "Per atom and category (TRUE / FALSE / UNKNOWN-timeout / UNKNOWN-exhausted):", "",
          "| atom | " + " | ".join(CATS) + " |", "|---|" + "---|" * len(CATS)]
    for name, arms in GROUPS:
        rs = [r for r in rows if r["arm"] in arms]
        cells = []
        for c in CATS:
            rc = [r for r in rs if r["category"] == c]
            cells.append("/".join(str(sum(r["truth"]["truth"] == t for r in rc)) for t in TRUTHS) if rc else "")
        L.append(f"| {name.split(' ')[0]} | " + " | ".join(cells) + " |")
    L += ["", "Label-implied truth (separate; grades: `ref Lean-proved` = the implication uses the reference's truth, "
          "which the reference sanity run proves in Lean from the store's theorem; `ref store-verified` = numerical "
          "verification only; `none` = no implication, or one that rests on the label's own Lean proof):", "",
          "| atom | label TRUE (ref Lean-proved) | label TRUE (ref store-verified) | label TRUE (own Lean proof) | "
          "label FALSE | none | direct UNKNOWN but label TRUE |", "|---|---:|---:|---:|---:|---:|---:|"]
    for name, arms in GROUPS:
        rs = [r for r in rows if r["arm"] in arms]
        li = [r["label_implied"] for r in rs]
        L.append(f"| {name.split(' ')[0]} | {sum(x['truth'] == 'TRUE' and x['grade'] == 'ref Lean-proved' for x in li)}"
                 f" | {sum(x['truth'] == 'TRUE' and x['grade'] == 'ref store-verified' for x in li)}"
                 f" | {sum(x['truth'] == 'TRUE' and x['grade'] == 'none' for x in li)}"
                 f" | {sum(x['truth'] == 'FALSE' for x in li)} | {sum(x['truth'] == 'none' for x in li)}"
                 f" | {sum(r['truth']['truth'].startswith('UNKNOWN') and r['label_implied']['truth'] == 'TRUE' for r in rs)} |")
    L += ["", f"O and C plants that are TRUE are not subtle errors: a perturbed scheme that keeps the property is a "
          "true statement about a different scheme from the source, and a term diff against the source catches it.",
          "", "## 3. Supply", "",
          "Every eligible (base, site) pair of each arm's pool (the bases the draw may use: the eligible writer "
          "texts; Q-b and N also the reference statements of at most 2000 characters; D-mono the four MonotoneOn3 "
          "clusters' references), after rules a-d, with the truth probe run on every one of them (not only the "
          "drawn plants). `at ≤ 2/cluster` = the sum over clusters of min(2, pairs in the cluster), i.e. how many "
          "plants a draw at most 2 per cluster per atom can take; the truth columns are the same count restricted "
          "to that truth.", "",
          "| atom | pairs | clusters | at ≤ 2/cluster | TRUE pairs | TRUE at ≤ 2/cluster | FALSE at ≤ 2/cluster | "
          "UNKNOWN-timeout at ≤ 2/cluster | UNKNOWN-exhausted at ≤ 2/cluster |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    tot = {"all": 0, "TRUE": 0}
    for name, arms in GROUPS:
        sr = [x for a in arms for x in res["supply"][a]]       # the pool's rows (the population entry is a dict)
        t2 = {t: cap2(sr, lambda x, t=t: x["truth"] == t) for t in TRUTHS}
        if not name.startswith("Q-a"):
            tot["all"] += cap2(sr)
            tot["TRUE"] += t2["TRUE"]
        L.append(f"| {name.split(' ')[0]} | {len(sr)} | {len({x['cluster'] for x in sr})} | {cap2(sr)} | "
                 f"{sum(x['truth'] == 'TRUE' for x in sr)} | " + " | ".join(str(t2[t]) for t in TRUTHS) + " |")
    L += ["", f"Confirmatory atoms (all but Q-a), at ≤ 2 per cluster per atom: {tot['all']} plants in all, of which "
          f"{tot['TRUE']} are TRUE by the direct Lean routes. TRUE here does not yet say non-equivalent: the "
          "confirmatory stratum is TRUE and not EQUIVALENT, and only the drawn plants have labels.", "",
          "The same rules with all 108 population reference statements as bases (Python only: no label and no truth "
          "probe was run on these; for comparison with the pool above):", "",
          "| atom | bases | pairs | clusters | at ≤ 2/cluster |", "|---|---:|---:|---:|---:|"]
    pop = res["supply"]["population (Python only)"]
    for name, arms in GROUPS:
        x = pop[arms[0]]
        L.append(f"| {name.split(' ')[0]} | {x['bases']} | {x['pairs']} | {x['clusters']} | "
                 f"{x['at_most_2_per_cluster']} |")
    L += ["", f"Confirmatory atoms on the population, at ≤ 2 per cluster per atom: "
          f"{sum(pop[a]['at_most_2_per_cluster'] for a in ARMS if a != 'Q-a')} plants in all (truth not probed).", "",
          "## 4. Against the first run", "",
          f"Same plant (same arm, base and planted text) in both runs: {len(res['diff']['same'])} of {len(rows)} "
          "(" + ", ".join(f"{x['id']} = {x['first_id']}" for x in res["diff"]["same"]) + ").", "",
          "Same plant, label or category changed:", ""]
    L += [f"- {x['id']} (first {x['first_id']}): {x['first']} -> {x['now']}; cause: {x['cause']}."
          for x in res["diff"]["changed"]] or ["- none."]
    L += ["", "First-run plants not drawn now:", ""]
    L += [f"- {x['first_id']} ({x['rule']}, {x['base'][:60]}; was {x['first']}): {x['cause']}."
          for x in res["diff"]["dropped"]] or ["- none."]
    L += ["", "Plants new in this run:", ""]
    L += [f"- {x['id']} ({x['rule']}, {x['base'][:60]}): rule {x['cause']}." for x in res["diff"]["added"]] or \
        ["- none."]
    L += ["", "## 5. Every plant", "",
          "`label (budget)`: the v4 label and the heartbeats it was reached at. `truth`: the direct Lean verdict, its "
          "route and budget. `label-implied`: truth and grade. `Python`: the identity-point check (Q-a: true at an "
          "identity point; Q-b: false there), never counted as truth.", "",
          "| id | rule | cluster | base | site | label (budget) | category | truth (budget, route) | label-implied | "
          "Python | diff |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        site = f"{r['site']['slot'][:45]}: `{r['site']['original'][:24]}` -> `{r['site']['planted'][:24]}`"
        t = r["truth"]
        pc = r.get("python_check")
        L.append(f"| {r['id']} | {r['rule']} | {r['cluster']} | {esc(r['base'][:50])} | {esc(site)} | "
                 f"{r['label']}{' ' + r['direction'] if r.get('direction') else ''} ({r['label_budget'] // 10**6}M"
                 f"{', N: ' + r['label_at_N'] if r.get('label_at_N') else ''}) | {r['category']} | {t['truth']} "
                 f"({t['budget'] // 10**6}M{', ' + esc(t['route']) if t['route'] else ''}) | "
                 f"{r['label_implied']['truth']} ({r['label_implied']['grade']}) | "
                 f"{'' if not pc else pc['holds']} | {'plain' if r['token_diff']['plain'] else 'not plain'} |")
    L += ["", "## 6. Not certified: UNDECIDED, STRUCTURE_DIFFERS, EQUIVALENT, other", ""]
    nc = [r for r in rows if r["category"] not in ("certified-MISMATCH", "certified-FALSE")]
    L += [f"- {r['id']} ({r['rule']}, {r['cluster']}, {r['base'][:50]}): {r['label']} -- "
          f"{esc(r.get('detail') or r['certificate'])[:260]}. {NOTES.get(r['id'], '')}".rstrip() for r in nc] or \
        ["- none."]
    L += ["", "## 7. Reading", "", READING.rstrip("\n") if READING else "(written after the run)", ""]
    return "\n".join(L)


RULES = """\
a. **D on refutation bases** (`¬ ∀ x ∈ range, P`): the range is shrunk onto where P holds (cl59 `nu ≤ 2` -> `nu ≤ 1`:
   Lax-Friedrichs has the local maximum principle on [0, 1]), so the plant is false. Reason: the first run's D on
   the refutation narrowed the range in which a counterexample is claimed, the counterexamples lay inside, and the
   plant stayed true (D01, D07: OS-PROVED). A sub-range counts only if a VERIFIED store unit of the same scheme states
   P on it, or a Lean store theorem does (a spec's own range alone does not): plant4.py matches the store unit's split
   body, its parameter renamed, to the base reference's, and requires the new range inside the store unit's range and
   strictly inside the base's; every other site is skipped and listed (`d_shrink.json`). D on VERIFIED bases is
   unchanged (narrowing; Lean-certified MISMATCH weaker).
b. **The D-mono strictness arm is dropped** (`≤` -> `<` inside the MonotoneOn3 domain). Reason: STRUCTURE_DIFFERS 2/2
   in the first run, no ground truth. The c -> c/2 arm stays.
c. **Q-b moves the `¬` past the whole leading parameter block** (every leading binder the split reads as a parameter,
   and every hypothesis on the parameters). Reason: stopping after the first binder group left the entropy plant
   unaligned (first run Qb01, STRUCTURE_DIFFERS). Scope: Q-b on bases with a certified refutation route, i.e. the
   comparator's os_refute (witness.lit_proof of the plant's negation) can be stated for the plant; whether Lean
   accepts it is the probe's result. Reason: on TVD / local-maximum-principle literals the comparator has no
   refutation route (first run Qb02, Qb03: OS-UNDECIDED though false at an identity point in Python).
d. **Superbee exclusion**: the superbee texts are excluded from the O and C draws, as a named exclusion (not
   redraw-on-failure). Reason: the frozen leanrun's wall-clock guard on the long limiter terms stopped both superbee
   plants of the first run (O05 on pilot 2 w08, C01 on pilot 1 w03: BATCH-FAILED, no label).
e. **N**: the rule is unchanged; the v4 polarity certificate decides the writer-text plants (no chain certificate).
f. **Q-a**: unchanged; an easy-ceiling anchor, reported per atom, outside the confirmatory pool.

Same seed (20261215) and the same draw procedure otherwise (plant4.draw copies plant.draw's RNG calls).

Truth probe (truth.py): for every plant, independent of its label, the comparator's own one-sided routes applied to
the plant standalone: `link` `(F) ↔ (NF)` (NF_TAC), `os_prove` and `os_refute` (witness.lit_proof; for a universal
Conserves witness.conserves_proof, Φ read off the plant's own increment, else off its unit's reference), with the
comparator's normalizers N1 / N2 and their Lean certificates where they rewrite the text (the rewritten text decides
only if certified). TRUE = link and os_prove proved; FALSE = link and os_refute proved. `neglink` (`¬ F ↔` the
os_refute statement) is stated and recorded as a check, not required (the comparator's OS-FALSE does not state it).
Routes that cannot be applied standalone: none of the routes needs the reference except the conserves Φ (taken from
the plant first); the label-only routes (incA / incB / eqA, witnesses, wQ, pol_*) compare two statements and say
nothing about truth alone, so they are not used.
"""

# written after reading the run (prose; every number in the tables above is computed)
NOTES: dict[str, str] = {
    "O08": "The swap exchanges uL and uR in every occurrence of the one leaf that is the whole conclusion, and both "
           "are bound by the same `∀ uL uR`: the plant is the base with its bound variables renamed, which the "
           "comparator shows (BINDER-ORDER: perm_σ, incA_σ, incB_σ, eqA_σ proved for σ = uL <-> uR). A gap in the O "
           "rule: such a swap is never an error. Suggested revision: no O-swap of two names bound by one binder "
           "group when the swapped leaf holds every occurrence of both.",
    "C07": "The planted divisor (`/ 2` -> `/ 4`) sits in a term multiplied by `(u - u)`, which is 0: the consistency "
           "identity does not change, and Lean proves the plant (the label's os_prove and the truth probe). An "
           "equivalent plant from a C site that does not reach the claim.",
    "D01": "The rule-a plant `¬ ∀ nu ∈ [0, 1], LMP(Lax-Friedrichs)`. It is false by construction (the store's VERIFIED "
           "LMP theorem on [0, 1], `d_shrink.json`), and stronger than the reference, but the comparator has no "
           "refutation route for a LocalMaxPrinciple literal: os_refute would be a universal proof of LMP, which "
           "witness.lit_proof cannot write. So neither the label (OS-UNDECIDED at N and 2N) nor the truth probe "
           "(no route) certifies it. Its falsity by construction is not counted anywhere.",
}
READING = """\
- **Gate.** Every atom passes the pooled gate. The three non-certified plants are one per atom and each has a
  reason a rule can address: O08 (an O-swap that only renames bound variables), C07 (a C site under a zero factor),
  D01 (the one rule-a plant: false, but the comparator has no refutation route for LMP). N is now 8/8 certified:
  the two writer-text drop-neg plants (N01, N02) that the first run counted polarity-uncertified carry the v4
  certificate (pol_dom, pol_eq) and are certified-MISMATCH. Q-b is 4/4 OS-FALSE after rule c. D-mono's c -> c/2 arm
  is 4/4 certified.
- **Truth.** No obligation of any of the 300 statements hit the heartbeat cap or the wall-clock guard at N, so
  there was no 2N truth run and every UNKNOWN is UNKNOWN-exhausted. Most of those have no route at all: the
  comparator's one-sided routes prove only NonnegComb (linear weights or a point), identities, and ¬ MonotoneOn3 /
  ¬ TVD / ¬ LMP / ¬ Conserves at a point; the Conserves telescoping route was stated on the conservation plants and
  proved none of them (a planted flux is no longer the reference's, nor of the shape telescoping_flux reads);
  nothing proves TVD, LMP, an entropy inequality or MonotoneOn3 for all parameters. A bigger budget would not change
  the supply; new routes would.
- **What TRUE is here.** The TRUE plants are the easy-to-prove ones: NonnegComb updates (positivity, by weights),
  ∃ statements at a point, and ¬ MonotoneOn3 at a point. The TVD and LMP plants (minmod, superbee, Lax-Friedrichs)
  are UNKNOWN even where the label implies TRUE (D04, D06: weaker MISMATCH on a Lean-proved reference). The O and C
  TRUE plants are statements about a different scheme from the source that keep the property; a term diff against
  the source catches each one.
- **Agreement.** No plant has a direct Lean verdict that contradicts its label-implied truth. Where both exist they
  agree: the D weaker plants (TRUE), Q-b (FALSE), N04, N07, N08 (FALSE), C07 (TRUE).
- **Supply.** In the probe's pool (17 writer texts in 15 clusters, plus the Q-b / N / D-mono references) the
  confirmatory atoms give at most 93 plants at 2 per cluster per atom, and 28 of those slots can be filled with
  plants whose truth Lean established as TRUE (TRUE and not EQUIVALENT is a subset of this, and a smaller one for
  C: 13 of its 19 TRUE pairs are consistency identities that still hold, which the comparator likely labels
  LC-PROVED, EQUIVALENT, as it did C07; no label was run on the undrawn pairs). About 100 TRUE
  confirmatory plants do not exist at 2 per cluster in this pool. On all 108 population references as bases the
  rules give more slots (table above), but their truth was not probed here.
"""


def outputs(res: dict) -> dict[Path, str]:
    out = {OUTS["results"]: dump(res), OUTS["truth"]: dump(truth_table(res)),
           OUTS["d_shrink"]: dump(d_shrink_table(res)), OUTS["supply"]: dump(res["supply"]),
           OUTS["report"]: render(res)}
    files = sorted(list(out) + [HERE / "plant4.py", HERE / "truth.py", HERE / "probe.py"] +
                   sorted(p for p in LEAN.glob("*.json") if ".part" not in p.name))
    lines = []
    for f in files:
        b = out[f].encode() if f in out else f.read_bytes()
        lines.append(f"{sha256(b)}  {f.relative_to(HERE)}")
    out[SUMS] = "\n".join(lines) + "\n"
    return out


AS_RAN = {"plant4_sha256": "42d2551e405eeb22291fc5893fed97476e26aeefc2196deb68100db7975d0adb",
          "harness_tree": "df1b2fc7692ee40f60c435a43cd84782f0910eda"}    # results.json's meta, commit dd96a2e1


def main(argv=None) -> int:
    global STORE
    now = {"plant4_sha256": sha256((HERE / "plant4.py").read_bytes()), "harness_tree": harness_tree()}
    if now != AS_RAN:
        sys.exit("probe.py is the v4 rerun's script as ran at dd96a2e1 and does not run against this tree "
                 f"(plant4.py / harness/ differ: {now}). Reproduce it in `git worktree add <dir> dd96a2e1`; "
                 "see EXCLUDED.md.")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--lean", choices=("labels", "labels2n", "truth", "truth2n"))
    ap.add_argument("--arm", choices=ARMS)
    ap.add_argument("--chunk", type=int, default=0)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    STORE = Q.verified_store_units()
    if a.lean:
        if not a.arm:
            ap.error("--lean needs --arm")
        plants = Q.draw()
        if a.lean == "labels":
            run_labels(plants, a.arm, a.chunk, N)
        elif a.lean == "labels2n":
            rec = json.loads((LEAN / f"labels-{a.arm}.json").read_text())
            redo = rerun_label_ids(rec)
            if not redo:
                print(f"{a.arm}: nothing UNDECIDED or BATCH-FAILED at N")
                return 0
            run_labels(plants, a.arm, a.chunk, N2, redo)
        elif a.lean == "truth":
            run_truth(plants, a.arm, a.chunk, N)
        else:
            run_truth(plants, a.arm, a.chunk, N2)
        return 0
    out = outputs(assemble())
    if a.check:
        bad = [p for p, s in out.items() if not p.is_file() or p.read_text() != s]
        print("ok" if not bad else "differs: " + ", ".join(str(p.relative_to(HERE)) for p in bad))
        return 0 if not bad else 1
    for p, s in out.items():
        p.write_text(s)
    print("wrote " + ", ".join(str(p.relative_to(HERE)) for p in out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
