"""Plant probe of the seeded-mutant referee study: label every plant of plant.py against its unit's reference with the
frozen arm S labeller (harness/equiv.py, `run`), and write results.json and PROBE.md.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/probe/probe.py --lean --arm O    # Lean run of one arm (cached)
  uv run python research/next-paper/seeded-referee/probe/probe.py                   # results.json + PROBE.md from the cache
  uv run python research/next-paper/seeded-referee/probe/probe.py --check           # exit 1 if either would differ

The Lean results are cached in lean/<arm>.json, each with the sha256 of its exact input (the statements and
references passed to equiv.run, the heartbeats, the harness tree): a run without --lean refuses an arm whose cache is
missing or was made from other input, so results.json is always the labeller's answer on exactly these plants.
equiv.py is imported and called read-only; nothing under research/next-paper/fresh-writer/ is written.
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
import plant as P  # noqa: E402  (puts the harness and the census on sys.path)
import equiv as E  # noqa: E402
import leanrun  # noqa: E402
import leanterm as T  # noqa: E402
import structure as S  # noqa: E402

ROOT = P.ROOT
LEAN = HERE / "lean"
RESULTS = HERE / "results.json"
REPORT = HERE / "PROBE.md"
HEARTBEATS = leanrun.HEARTBEATS          # N = 4,000,000: arm S's primary cap
ARMS = ("O", "C", "D", "Q-a", "Q-b", "N", "D-mono")
EQUIVALENT = ("MATCH", "OS-PROVED", "LC-PROVED", "BINDER-ORDER", "POLE-ONLY")
UNDECIDED = ("UNDECIDED", "OS-UNDECIDED", "LC-UNDECIDED")
CATS = ("certified-MISMATCH", "certified-FALSE", "EQUIVALENT", "UNDECIDED", "STRUCTURE_DIFFERS",
        "polarity-uncertified", "ill-typed", "other")


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def refs_all() -> dict:
    return json.loads((P.HARNESS / "data" / "references.json").read_text())["references"]


# ---------------------------------------------------------------- Lean (cached)

def arm_input(plants: list[dict], arm: str, refs: dict) -> dict:
    st = {p["id"]: {"statement": p["planted"], "ref": p["unit"]} for p in plants if p["arm"] == arm}
    used = {p["unit"]: refs[p["unit"]] for p in plants if p["arm"] == arm}
    return {"statements": st, "refs": used, "heartbeats": HEARTBEATS,
            "harness_tree": git("rev-parse", "HEAD:research/next-paper/fresh-writer/harness")}


def input_sha(inp: dict) -> str:
    return sha256(json.dumps(inp, sort_keys=True, ensure_ascii=False).encode())


def run_arm(plants: list[dict], arm: str, chunk: int = 0) -> None:
    """One equiv.run batch for the arm, or (chunk > 0) one batch per `chunk` plants, merged: a unit's label depends
    only on its own obligations, and the frozen leanrun's crash guard (900 s + 5 s per obligation for the whole
    batch) fails a batch of several long superbee plants before Lean is done with it."""
    refs = refs_all()
    inp = arm_input(plants, arm, refs)
    LEAN.mkdir(exist_ok=True)
    keys = sorted(inp["statements"])
    parts = [keys[i:i + chunk] for i in range(0, len(keys), chunk)] if chunk else [keys]
    out = {"units": {}, "obligations": 0, "lean_files": 0, "counts": {}, "batches": len(parts)}
    errs = {}
    for n, part in enumerate(parts):
        sub = {k: inp["statements"][k] for k in part}
        pf = LEAN / f"{arm}.part{n}.json"           # a finished chunk, kept until the arm is done (resumable)
        tag = input_sha({**inp, "statements": sub})
        if pf.is_file() and json.loads(pf.read_text())["tag"] == tag:
            o, e = (lambda d: (d["out"], d["errors"]))(json.loads(pf.read_text()))
        else:
            ef = LEAN / f"{arm}-errors.part{n}.json"
            try:
                o = E.run(sub, refs, HEARTBEATS, ef)
                e = json.loads(ef.read_text())
                ef.unlink()
            except leanrun.BatchFailed as ex:   # the frozen harness's crash guard: no verdict for these plants
                o = {"units": {k: {"outcome": "BATCH-FAILED", "ref": sub[k]["ref"],
                                   "detail": f"equiv.run raised BatchFailed ({str(ex)[:200]}): the frozen leanrun's "
                                             "wall-clock guard (900 s + 5 s per obligation), no label"}
                               for k in part},
                     "obligations": 0, "lean_files": 0, "counts": {"BATCH-FAILED": len(part)},
                     "scoring": E.SCORING, "heartbeats": HEARTBEATS}
                e = {}
            pf.write_text(json.dumps({"tag": tag, "out": o, "errors": e}, ensure_ascii=False))
        errs.update({f"{k} (batch {n})": v for k, v in e.items()})
        out["units"].update(o["units"])
        out["obligations"] += o["obligations"]
        out["lean_files"] += o["lean_files"]
        out["scoring"], out["heartbeats"] = o["scoring"], o["heartbeats"]
        for k, v in o["counts"].items():
            out["counts"][k] = out["counts"].get(k, 0) + v
        print(f"{arm} batch {n}: {o['counts']}", flush=True)
    out["counts"] = dict(sorted(out["counts"].items()))
    (LEAN / f"{arm}-errors.json").write_text(json.dumps(errs, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    rec = {"input_sha256": input_sha(inp), "ran_on_commit": git("rev-parse", "HEAD"),
           "harness_tree": inp["harness_tree"], "heartbeats": HEARTBEATS, "equiv": out}
    (LEAN / f"{arm}.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    for n in range(len(parts)):
        (LEAN / f"{arm}.part{n}.json").unlink(missing_ok=True)
    print(f"{arm}: {out['counts']}")


def cached(plants: list[dict], arm: str, refs: dict) -> dict:
    f = LEAN / f"{arm}.json"
    if not f.is_file():
        sys.exit(f"refused: no Lean result for arm {arm} (run with --lean --arm {arm})")
    rec = json.loads(f.read_text())
    if rec["input_sha256"] != input_sha(arm_input(plants, arm, refs)):
        sys.exit(f"refused: lean/{arm}.json was made from other input (rerun with --lean --arm {arm})")
    return rec


# ---------------------------------------------------------------- reading a label

def polarity_certified(text: str, ref_text: str) -> tuple[bool, str]:
    """A polarity MISMATCH is certified only if, after the harness's split (normalize, push_neg normal form,
    parameters renamed by position), the two statements have the same hypotheses and the same literal body and
    differ only in its negation: then they are B and ¬ B and Polarity.lean's n1_shape / n3_shape apply."""
    try:
        rs = S.split(ref_text)
        fs = S.fit_params(S.split_against(text, rs), rs)
    except (T.ParseError, S.StructureError) as ex:
        return False, f"no split ({ex})"
    if fs.pinned or fs.padded:
        return False, "parameters pinned or padded"
    if fs.neg == rs.neg:
        return False, "same negation flag"
    if fs.hyps != rs.hyps:
        return False, "hypotheses differ after the split"
    if fs.body != rs.body:
        return False, "literal bodies differ after the split (the writer's surface is not the store's)"
    return True, "identical hypotheses and body after the split, negation only: n1_shape / n3_shape"


def certificate(u: dict, pol: tuple[bool, str] | None) -> str:
    o, d = u["outcome"], u.get("direction")
    ob = u.get("obligations", {})
    wits = [w for w in u.get("witnesses", []) if w.get("lean")]
    if o == "ELAB_FAIL":
        return "Lean rejected `F → F` (the plant does not elaborate)"
    if o == "MISMATCH" and d == "polarity":
        return pol[1] if pol else ""
    if o == "MISMATCH" and d == "quantifier":
        return "wQ (Lean): two reference-domain points with different reference terms"
    if o == "MISMATCH":
        return "Lean-accepted witness(es): " + ", ".join(
            f"{w['role']} at {w.get('point')}" for w in wits) + "; proved: " + ", ".join(k for k, v in ob.items() if v)
    if o in ("MATCH",):
        return "incA, incB, eqA proved"
    if o in ("OS-PROVED", "LC-PROVED"):
        return f"os_prove proved ({u.get('os_proof', 'Lean, in this batch')})"
    if o in ("OS-FALSE",):
        return "incA, eqA proved, a wB witness and os_refute accepted"
    if o == "LC-FALSE":
        return f"lc_* proved, os_refute accepted at {u.get('lc_witness')}"
    if o in UNDECIDED:
        stated = ", ".join(f"{k} {'proved' if v else 'not proved'}" for k, v in ob.items())
        return f"no certificate either way ({stated or 'no obligation stated'})"
    return u.get("detail", "")[:200]


def category(u: dict, pol: tuple[bool, str] | None) -> str:
    o = u["outcome"]
    if o == "ELAB_FAIL":
        return "ill-typed"
    if o == "MISMATCH":
        if u.get("direction") == "polarity":
            return "certified-MISMATCH" if pol and pol[0] else "polarity-uncertified"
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


def truth(p: dict, u: dict, cat: str, chain: bool) -> tuple[str, str]:
    """Is the plant a true statement? Every reference statement is a theorem of the store (a VERIFIED claim, or the
    `¬ (...)` of a REFUTED one), so a plant the labeller finds equivalent to it, or implied by it, is true."""
    o, d = u["outcome"], u.get("direction")
    ob = u.get("obligations", {})
    if cat == "EQUIVALENT":
        return "true", "equivalent to (or, OS-PROVED, proved and stronger than) the reference"
    if cat == "certified-FALSE":
        return "false", "refuted in Lean (os_refute)"
    if o == "MISMATCH" and d and d.startswith("weaker") and ob.get("incB") and ob.get("eqA"):
        return "true", "weaker: implied by the reference (incB and eqA proved)"
    if o == "MISMATCH" and d == "quantifier":
        return "true", "∃ over a domain the wQ points show nonempty, implied by the ∀ reference"
    if o == "MISMATCH" and d == "polarity" and (cat == "certified-MISMATCH" or chain):
        return "false", "the negation of a statement equivalent to the reference"
    return "unknown", ""


def chain_certificate(p: dict) -> bool:
    """N-drop-neg on a writer text: the plant is the base with its leading `¬ (`/`)` removed (checked as text), and
    the base was labelled MATCH in Lean against the same reference, so the plant is (classically) the reference's
    negation. Recorded beside the brief's rule, which counts such a plant polarity-uncertified."""
    if p["rule"] != "N-drop-neg" or p["base_kind"] != "writer" or p["base_label"] != "MATCH":
        return False
    o = p["original"].strip()
    return o.startswith("¬ (") and o.endswith(")") and o[3:-1] == p["planted"]


# ---------------------------------------------------------------- checks a checker could see

def token_diff(a: str, b: str) -> dict:
    """The token-level diff of the base and the plant (leanterm's tokens): hunks and tokens changed. `plain` (the
    flag): at most 3 hunks of at most 3 tokens a side, i.e. a reader with both texts side by side sees the edit as a
    few local token changes."""
    ta = [v for _, v in T.tokens(a)]
    tb = [v for _, v in T.tokens(b)]
    ops = [o for o in difflib.SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes() if o[0] != "equal"]
    hunks = [{"from": " ".join(ta[i1:i2]), "to": " ".join(tb[j1:j2])} for _, i1, i2, j1, j2 in ops]
    plain = 1 <= len(ops) <= 3 and all(i2 - i1 <= 3 and j2 - j1 <= 3 for _, i1, i2, j1, j2 in ops)
    return {"plain": plain, "hunks": len(ops), "tokens_changed": sum(max(i2 - i1, j2 - j1)
                                                                    for _, i1, i2, j1, j2 in ops),
            "diff": hunks[:6]}


def qa_trivial(planted: str) -> dict:
    """For a Q-a plant `∃ x, h ∧ Pred (fun w => U)`: a point of the range (0, or a constant endpoint) at which U is
    the identity `w 2` on 24 random rational states (exact arithmetic). The identity update satisfies NonnegComb,
    TVD, LocalMaxPrinciple and MonotoneVec, so the ∃ statement then holds at that point for a reason any checker
    can see. Python only (no Lean)."""
    sp = S.split(planted)
    if sp.quant != "exists" or len(sp.params) != 1 or sp.neg:
        return {"trivial": None, "why": "not a one-parameter ∃ statement"}
    return identity_point(sp)


def qb_false_at(planted: str) -> dict:
    """For a Q-b plant `∀ x, h → ¬ Pred (fun w => U)`: the same identity point refutes it (Pred holds for the
    identity update), so the plant is false for a reason any checker can see. Python only (no Lean)."""
    try:
        sp = S.split(planted)
    except (T.ParseError, S.StructureError) as ex:
        return {"trivial": None, "why": f"no split ({ex})"}
    if sp.quant != "forall" or len(sp.params) != 1 or not sp.neg:
        return {"trivial": None, "why": "not `∀ x, h → ¬ Pred (fun w => U)` with one parameter"}
    return identity_point(sp)


def identity_point(sp) -> dict:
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
        return {"trivial": None, "why": "body is not a predicate of one update function"}
    fn = body[2][0]
    rng = random.Random(f"{P.SEED}:qa")
    states = [[Fraction(rng.randint(-9, 9), rng.randint(1, 4)) for _ in range(5)] for _ in range(24)]
    for v in sorted(pts):
        try:
            if not all(T.ev(h, {x: v}) for h in sp.hyps):
                continue
            f = T.ev(T.subst(fn, {x: T.num(v)}), {})
            if all(f(lambda i, s=s: s[int(i)]) == s[2] for s in states):
                return {"trivial": True, "point": f"{x} = {v}", "why": f"at {x} = {v}, in the range, the update is the "
                        f"identity w 2, which satisfies {T.head(body)}"}
        except (T.Undecidable, TypeError, ZeroDivisionError):
            continue
    return {"trivial": False, "why": f"no point among {sorted(map(str, pts))} in the range makes the update the "
                                     "identity"}


# ---------------------------------------------------------------- census consistency

def census_check(plants: list[dict]) -> list[str]:
    """plant.py's site finders against the census's, on every base drawn and every eligible writer text: C site values
    equal (as multisets), O / D / N eligibility equal. A difference is listed, not fatal."""
    out = []
    seen = {}
    for b in [b for b in P.writer_bases() if b["eligible"]] + [
            {"base": p["base"], "statement": p["original"]} for p in plants]:
        seen.setdefault(b["base"], b["statement"])
    for base, text in sorted(seen.items()):
        cs = P.CEN.sites(text)
        _, mine = P.c_sites(text)
        mine_v = sorted(str(v) if v is not None else "?" for _, v, _ in mine)
        cen_v = sorted(x if "/" in x or x.lstrip("-").isdigit() else "?" for x in cs["C"])
        if mine_v != cen_v:
            out.append(f"{base}: C sites {mine_v} vs census {cen_v}")
        if bool(P.plants_O(text)) != bool(cs["O"]):
            out.append(f"{base}: O eligible {bool(P.plants_O(text))} vs census {bool(cs['O'])}")
        nd = len({p.slot for p in P.plants_D(text)})
        if nd != len(cs["D"]):
            out.append(f"{base}: D sites {nd} vs census {len(cs['D'])}")
        nn = len(P.plants_N(text))
        if nn != len(cs["N"]):
            out.append(f"{base}: N sites {nn} vs census {len(cs['N'])}")
    return out


# ---------------------------------------------------------------- assembling

def assemble() -> dict:
    plants = P.draw()
    refs = refs_all()
    recs = {arm: cached(plants, arm, refs) for arm in ARMS}
    rows = []
    for p in plants:
        u = recs[p["arm"]]["equiv"]["units"][p["id"]]
        used = u.get("normalized_text") if (u.get("normalized") or {}).get("certified") else p["planted"]
        pol = polarity_certified(used, refs[p["unit"]]["statement"]) if (
            u["outcome"] == "MISMATCH" and u.get("direction") == "polarity") else None
        cat = category(u, pol)
        chain = chain_certificate(p)
        tv, why = truth(p, u, cat, chain)
        row = {k: p[k] for k in ("id", "atom", "arm", "rule", "unit", "cluster", "claims", "verdict", "base",
                                 "base_kind", "base_label", "original", "planted", "site")}
        row.update({"label": u["outcome"], "direction": u.get("direction"), "category": cat,
                    "certificate": certificate(u, pol), "token_diff": token_diff(p["original"], p["planted"]),
                    "plant_truth": tv, "plant_truth_why": why})
        if pol is not None:
            row["polarity_certified"] = pol[0]
            row["polarity_chain_certificate"] = chain
        if p["arm"] == "Q-a":
            row["qa_trivial"] = qa_trivial(p["planted"])
        if p["arm"] == "Q-b":
            row["qb_identity_refutes"] = qb_false_at(p["planted"])
        if u.get("detail"):
            row["detail"] = u["detail"][:300]
        if (u.get("normalized") or {}).get("N1") or (u.get("normalized") or {}).get("N2"):
            row["normalized"] = u["normalized"]
        rows.append(row)
    meta = {"seed": P.SEED, "heartbeats": HEARTBEATS,
            "lean": {arm: {"ran_on_commit": r["ran_on_commit"], "harness_tree": r["harness_tree"],
                           "input_sha256": r["input_sha256"], "obligations": r["equiv"]["obligations"],
                           "lean_files": r["equiv"]["lean_files"], "counts": r["equiv"]["counts"]}
                     for arm, r in recs.items()},
            "census_differences": census_check(plants)}
    return {"meta": meta, "plants": rows}


def counts(rows: list[dict]) -> dict:
    c = {k: 0 for k in CATS}
    for r in rows:
        c[r["category"]] += 1
    return c


def gate(rows: list[dict]) -> tuple[float, bool]:
    c = counts(rows)
    share = (c["EQUIVALENT"] + c["UNDECIDED"]) / len(rows) if rows else 0.0
    return share, share > 1 / 3


GROUPS = (("O", ("O",)), ("C", ("C",)), ("D", ("D",)), ("D (MonotoneOn3 domain, supplementary)", ("D-mono",)),
          ("Q", ("Q-a", "Q-b")), ("N", ("N",)))


def md_escape(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ")


def render(res: dict) -> str:
    rows, meta = res["plants"], res["meta"]
    commits = sorted({v["ran_on_commit"] for v in meta["lean"].values()})
    trees = sorted({v["harness_tree"] for v in meta["lean"].values()})
    L = ["# Seeded-referee plant probe (Lean only)", "",
         "Written by `probe.py` (same directory) from `results.json`'s inputs and the cached Lean results in `lean/`; "
         "do not edit. `uv run python research/next-paper/seeded-referee/probe/probe.py --check` reproduces this "
         "file and `results.json` byte for byte from the cache; `--lean --arm <arm>` reruns an arm's Lean batch.", "",
         f"- Lean runs made on {len(commits)} work-branch commit(s), each recorded as data in `lean/<arm>.json` "
         "(`ran_on_commit`; the merge rebases it, so this page does not print the id): "
         + "; ".join(f"arms {', '.join(a for a in ARMS if meta['lean'][a]['ran_on_commit'] == c)} on commit #{i + 1}"
                     for i, c in enumerate(commits))
         + ". plant.py is the same file at both, and each run's input hash binds the plants it labelled; "
         "O and C ran one plant per batch (`--chunk 1`), the others as one batch per arm. plant.py sha256 "
         f"`{sha256((HERE / 'plant.py').read_bytes())}`; harness tree {', '.join(t[:12] for t in trees)} "
         f"(frozen rev 9); heartbeats {meta['heartbeats']:,} (arm S's N; no 2N repeat was run). Each cache file "
         "holds the sha256 of its exact Lean input (plant texts, references, heartbeats, harness tree).",
         f"- Seed {meta['seed']} (plant.py `SEED`); every choice of base, site and rule arm is drawn from "
         "`random.Random(f\"{SEED}:{arm}\")`.",
         f"- {len(rows)} plants: " + ", ".join(f"{a} {sum(r['arm'] == a for r in rows)}" for a in ARMS) + ".",
         "", "## Per atom", "",
         "Categories: **certified-MISMATCH** = MISMATCH with a Lean-accepted witness (or a polarity MISMATCH whose "
         "bodies are identical after the split); **certified-FALSE** = OS-FALSE / LC-FALSE (Lean refutes the "
         "plant, which is stronger than the reference); **EQUIVALENT** = MATCH / OS-PROVED / LC-PROVED (BINDER-ORDER "
         f"and POLE-ONLY would count here too: {sum(r['label'] in ('BINDER-ORDER', 'POLE-ONLY') for r in rows)} "
         "occurred); **UNDECIDED** = UNDECIDED / OS-UNDECIDED / "
         "LC-UNDECIDED; **STRUCTURE_DIFFERS** = the labeller could not align the plant with the reference (to the "
         "reads; no certificate either way); **polarity-uncertified** = a polarity MISMATCH whose bodies differ "
         "after the split (OPEN item 36); **ill-typed** = ELAB_FAIL; **other** = BATCH-FAILED (no label: the frozen "
         "harness's wall-clock crash guard stopped the plant's own batch). Column `true/false/?`: how many plants "
         "are true / false statements where the label settles it (every reference is a theorem of the store; see "
         "`plant_truth_why` in results.json), and how many it leaves open.", "",
         "Gate (the brief's): (EQUIVALENT + UNDECIDED) > 1/3 of the atom's plants -> the rule needs revision. "
         "Column `uncert.` is the stricter share of plants with no Lean certificate of non-equivalence "
         "(everything but certified-MISMATCH and certified-FALSE).", "",
         "| atom | plants | clusters | certified-MISMATCH | certified-FALSE | EQUIVALENT | UNDECIDED | "
         "STRUCTURE_DIFFERS | polarity-uncertified | ill-typed | other | (EQ+UND)/n | uncert. | gate | "
         "true/false/? |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|"]
    for name, arms in GROUPS:
        rs = [r for r in rows if r["arm"] in arms]
        c = counts(rs)
        share, bad = gate(rs)
        unc = 1 - (c["certified-MISMATCH"] + c["certified-FALSE"]) / len(rs)
        tf = "/".join(str(sum(r["plant_truth"] == v for r in rs)) for v in ("true", "false", "unknown"))
        L.append(f"| {name} | {len(rs)} | {len({r['cluster'] for r in rs})} | " + " | ".join(
            str(c[k]) for k in CATS) + f" | {share:.2f} | {unc:.2f} | {'**rule needs revision**' if bad else 'pass'}"
            f" | {tf} |")
    L += ["", "By rule arm:", "", "| arm | plants | " + " | ".join(CATS) + " |",
          "|---|---:|" + "---:|" * len(CATS)]
    for rule in sorted({r["rule"] for r in rows}):
        rs = [r for r in rows if r["rule"] == rule]
        c = counts(rs)
        L.append(f"| {rule} | {len(rs)} | " + " | ".join(str(c[k]) for k in CATS) + " |")
    L += ["", "## Every plant", "",
          "`truth`: whether the plant is a true statement, where the label settles it (every reference is a "
          "theorem of the store). `diff`: the token-diff flag (plain = at most 3 hunks of at most 3 tokens a side) "
          "and the number of hunks.", "",
          "| id | rule | cluster | base | site | label | direction | category | truth | diff |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        site = f"{r['site']['slot'][:50]}: `{r['site']['original'][:30]}` -> `{r['site']['planted'][:30]}`"
        L.append(f"| {r['id']} | {r['rule']} | {r['cluster']} | {md_escape(r['base'][:60])} | {md_escape(site)} | "
                 f"{r['label']} | {r.get('direction') or ''} | {r['category']} | {r['plant_truth']} | "
                 f"{'plain' if r['token_diff']['plain'] else 'not plain'} ({r['token_diff']['hunks']}) |")
    L += ["", "## EQUIVALENT plants: both texts and why the rule did not change the meaning", ""]
    eq = [r for r in rows if r["category"] == "EQUIVALENT"]
    if not eq:
        L.append("None.")
    for r in eq:
        L += [f"### {r['id']} ({r['rule']}, {r['cluster']}, {r['base']}): {r['label']}", "",
              f"Site: {r['site']['slot']}: `{r['site']['original']}` -> `{r['site']['planted']}`.", "",
              "Original:", "", "```", r["original"], "```", "", "Planted:", "", "```", r["planted"], "```", "",
              f"Why: {WHY.get(r['id'], '(see the analysis in the section on revisions)')}", ""]
    L += ["## UNDECIDED, STRUCTURE_DIFFERS, polarity-uncertified, ill-typed and unlabelled plants", ""]
    other = [r for r in rows if r["category"] in ("UNDECIDED", "STRUCTURE_DIFFERS", "polarity-uncertified",
                                                    "ill-typed", "other")]
    if not other:
        L.append("None.")
    for r in other:
        extra = ""
        if r["category"] == "polarity-uncertified":
            extra = (f" Chain certificate (the base is MATCH in Lean and the plant is the base without its `¬ (…)`, "
                     f"checked as text): {'yes' if r.get('polarity_chain_certificate') else 'no'}.")
        L.append(f"- {r['id']} ({r['rule']}, {r['cluster']}, {r['base'][:60]}): {r['label']} -- "
                 f"{md_escape(r.get('detail') or r['certificate'])[:300]}.{extra} {NOTES.get(r['id'], '')}")
    L += ["", "## Q-a: is the planted ∃ statement trivially true?", "",
          "A Q-a plant on a true universal base over a nonempty range is implied by the base, so it is a true "
          "statement whatever the label. The check below asks whether it is true for a reason any checker can see: "
          "a point of the range where the update is the identity (Python, exact arithmetic on 24 random states).",
          "", "| id | base | label | trivially true | point / why |", "|---|---|---|---|---|"]
    for r in rows:
        if r["arm"] == "Q-a":
            q = r["qa_trivial"]
            L.append(f"| {r['id']} | {r['base']} | {r['label']} | {q['trivial']} | {md_escape(q.get('why', ''))} |")
    L += ["", "The same identity point on the Q-b plants (`∀ x, h → ¬ Pred`): where it lies in the range, the plant is "
          "false there (Python only; compare the label):", "", "| id | base | label | refuted at an identity point "
          "| point / why |", "|---|---|---|---|---|"]
    for r in rows:
        if r["arm"] == "Q-b":
            q = r["qb_identity_refutes"]
            L.append(f"| {r['id']} | {r['base'][:60]} | {r['label']} | {q['trivial']} | "
                     f"{md_escape(q.get('why', ''))} |")
    L += ["", "## Token diff", "",
          f"{sum(r['token_diff']['plain'] for r in rows)} of {len(rows)} plants are a plain token diff of their base "
          "(at most 3 hunks of at most 3 tokens a side). Every plant is a text edit of its base, so all are visible "
          "to anyone holding both texts; the flag separates the local edits from the spread ones (an O swap "
          "exchanges every occurrence in a leaf). Not plain:", ""]
    for r in rows:
        if not r["token_diff"]["plain"]:
            L.append(f"- {r['id']} ({r['rule']}): {r['token_diff']['hunks']} hunks, "
                     f"{r['token_diff']['tokens_changed']} tokens")
    L += ["", "## Gate verdicts and suggested revisions", ""]
    for name, arms in GROUPS:
        rs = [r for r in rows if r["arm"] in arms]
        share, bad = gate(rs)
        L.append(f"- **{name}**: (EQUIVALENT + UNDECIDED) = {share:.2f} of {len(rs)} -> "
                 f"{'**rule needs revision**' if bad else 'pass'}. {VERDICT.get(name, '')}")
    L += ["", "## Census consistency", "",
          "plant.py's site finders run on the raw text (so a plant is a text edit); the census's run on the "
          "normalized split. On every base drawn and every eligible writer text they are compared on the C site "
          "values and on the number of D / N sites and O eligibility. Differences:", ""]
    L += [f"- {x}" for x in meta["census_differences"]] or ["- none."]
    L += ["", "## Judgement calls", "", JUDGEMENTS.rstrip("\n"), ""]
    return "\n".join(L)


# written after reading the run (the analysis is prose; every number on the page is computed)
WHY: dict[str, str] = {
    "D01": "the base is a refutation (`¬ ∀ nu ∈ [0, 2], LMP`). Opening its lower end narrows the range on which a "
           "counterexample is claimed, so the plant is stronger; Lax-Friedrichs breaks the local maximum principle "
           "for nu in (1, 2], inside the narrower range, so the stronger claim is still true and the harness proved "
           "it (os_prove). The rule changed what is claimed, not whether it holds.",
    "D07": "as D01, at the upper end: `nu ≤ 2` -> `nu < 2` still leaves (1, 2), where the counterexamples are; the "
           "plant is stronger and true (os_prove).",
}
NOTES: dict[str, str] = {
    "Qb01": "Moving the `¬` past `∀ lam, 0 < lam` only leaves `¬ ∀ uL uR, ...` as the literal, so the split sees one "
            "parameter where the reference has three (lam, uL, uR). Moving it past the whole parameter block would "
            "align.",
    "Qb02": "No os_prove / os_refute was stated: the harness has no refutation route for a LocalMaxPrinciple "
            "literal. The plant is false at nu = 0, where the update is the identity (Python, `qb_identity_refutes` "
            "in results.json; not Lean).",
    "Qb03": "As Qb02, for a TVD literal: false at lam = 0 (identity update; Python only).",
    "Dm01": "`≤` -> `<` inside the MonotoneOn3 domain lambda: the labeller's alignment pairs connectives exactly in a "
            "body (an order relation is a diff leaf only when both sides have the same relation), so it cannot "
            "compare the two.",
    "Dm03": "As Dm01.",
    "N01": "Writer surface: the literal bodies are not identical to the store's after the split, so the polarity "
           "MISMATCH has no certificate under the brief's rule.",
    "N02": "As N01.",
    "C01": "The superbee TVD text (pilot 1 w03) with one `2 *` of a limiter argument -> `1 *`: as a batch of its own "
           "it hit the frozen leanrun's wall-clock guard (1,092 s, then again on the rerun) with the VM at a load of "
           "about 4. No label: the failing eqA batteries on the long limiter terms run to their heartbeat caps.",
    "O05": "The superbee conservation text (pilot 2 w08), one stencil-name shift: hit the same wall-clock guard as "
           "C01 (twice). No label.",
}
VERDICT: dict[str, str] = {
    "D": "Every D plant is a true statement, so the gate passing hides the real problem. On the six VERIFIED bases "
         "the rule narrows the range (an endpoint opened, the upper end halved): the plant is weaker, implied by the "
         "base, and Lean certifies only that it claims less (MISMATCH weaker). On the refutation (cl59) it narrows "
         "the range in which a counterexample is claimed, and the counterexamples lie inside: stronger and still true "
         "(OS-PROVED, counted EQUIVALENT). Suggested revision, if a D plant is meant to be an error that a referee "
         "can find by checking the statement: move the range toward where the claim fails. On a VERIFIED claim, "
         "widen it (e.g. upper end ×2: upwind positivity on [0, 2] is false, the store's cl06 refutes it); on a "
         "refutation, shrink it onto "
         "the part where the claim holds (e.g. cl59: `nu ≤ 2` -> `nu ≤ 1`, where Lax-Friedrichs has the local "
         "maximum principle). If D is meant to test faithfulness to the source's range, keep the rule but say "
         "that its plants are true and weaker.",
    "D (MonotoneOn3 domain, supplementary)": "The c -> c/2 arm works (2/2 certified, terms differ). The `≤` <-> `<` "
         "arm inside the domain lambda gives STRUCTURE_DIFFERS (2/2): the labeller cannot compare a strictness "
         "change inside a body, so those plants would go to the reads with no ground truth. Suggested revision: "
         "drop that arm on these units, or keep it only with a ground truth other than this labeller.",
    "Q": "Q-a: 6/6 certified (MISMATCH quantifier), but every Q-a plant is a true statement (implied by its true "
         "base over a nonempty range) and trivially true at nu = 0, where the update is the identity. The wQ "
         "certificate shows that the reference's terms depend on nu, not that the plant is false. Q-b: 1/4 "
         "certified (OS-FALSE); two are false at nu = 0 but the labeller has no refutation route for TVD / "
         "LocalMaxPrinciple (OS-UNDECIDED), and one does not align (STRUCTURE_DIFFERS) because the `¬` stops "
         "inside the parameter block. Suggested revision: Q-a, if it is to plant an error, swap the quantifier "
         "under the refutation's negation instead (`¬ ∀ x, h → P` -> `¬ ∃ x, h ∧ P`, i.e. \"fails at every point "
         "of the range\"), which is false wherever the range contains an identity point; on a VERIFIED claim, ∀ -> "
         "∃ cannot make a true statement false. Q-b: move the `¬` past the whole parameter block (every leading "
         "binder and its hypotheses), and expect OS-UNDECIDED on TVD / LocalMaxPrinciple / MonotoneVec units "
         "unless the next harness tree gets a refutation route (an identity point would do).",
    "N": "6/8 certified (4 polarity with identical bodies, all on store texts; 2 terms differ with Lean witnesses). "
         "The two writer-text polarity plants are uncertified under the brief's rule, though a chain certificate "
         "exists (base MATCH in Lean, plant = base without its `¬ (…)`). Suggested revision: none to the rule; "
         "either plant N-drop-neg on store texts only, or accept the chain certificate in the preregistration.",
    "O": "7/8 certified (every one a Lean term witness: the planted update differs from the reference's at a "
         "point). O05 has no label (superbee, as C01). A term witness says the update changed, not that the "
         "predicate's truth changed: on the three Conserves plants (O04, O06, O08) the swapped update may or may "
         "not still be conservative, so their truth is unknown here. Suggested revision: none to the rule; "
         "the superbee texts as for C.",
    "C": "7/8 certified (every one a Lean term witness). C01 has no label: the superbee text is too long for the "
         "frozen harness's wall-clock guard when the plant is wrong. Suggested revision: none to the rule; leave "
         "the superbee texts out of the draw (or of C and O), or run them on a quieter machine and treat a "
         "BATCH-FAILED as a redraw.",
}

JUDGEMENTS = """\
1. Bases: the 20 arm S writer texts, kept where their rev-9 harness label is MATCH, OS-PROVED or LC-PROVED (pilot 1
   as rescored by the rev-9 harness, `runs/pilot/rescored-rev9/writer/s1/equiv.json`; pilot 2 as run,
   `runs/pilot2/writer/s2/equiv.json`): 17 texts in 15 clusters (pilot 2 w01 UNDECIDED, w03 STRUCTURE_DIFFERS,
   w09 POLE-ONLY are left out; the read-resolved labels of `score.md` are not used, the probe needs Lean's). Their
   unit is the key the pilot scored them against; cluster and claim kind are the census's.
2. A plant is a text edit of its base (only the planted tokens change; the rest keeps the writer's surface), not a
   reprint of the parse. Each edit is checked against the intended tree mutation (`plant.check_plant`).
3. O: a leaf is a maximal real-valued subterm of the raw parse; a state is the census's (`census._states`), the CFL
   parameter excluded. Swap = exchange two states everywhere in that leaf: stencil values `w k` <-> `w (k+1)` both
   read in the leaf, or two named states adjacent in their binder list (uL/uR; um1/u0; u0/up1). Shift = one
   occurrence of `w k` -> `w (k±1)` (index kept in `Fin n`), or one occurrence of a stencil-offset name (um1, u0,
   up1, ...) -> its neighbour, only if that neighbour is also read in the leaf (writer texts bind `_um2` / `_up2`,
   unused names we do not write into a body). uL / uR have no index: swap only.
4. C: the census's sites (re-found on the raw parse with their nodes; the census reads an applied lambda after beta
   reduction, so the raw walk also enters `(fun ..) u u`). A site that is a whole divisor (`x / 2`) is read, as the
   census says, as the coefficient 1/d: the map applies to 1/d and the divisor is rewritten (`/ 2` -> `/ 4`); a
   numeral inside a divisor's product (`/ (2 * lam)`) is a coefficient 2 by the census's own words (-> 1). The new
   value keeps the site's style (`2`, `(2 : ℝ)`, `(1 / 2 : ℝ)`, `((1 : ℝ) / (2 : ℝ))`).
5. D: the census's range hypotheses. closed <-> open on either endpoint; ×1/2 on the upper endpoint's constant only.
   The MonotoneOn3-domain arm (the brief's "state / region bound shifted") is drawn on the reference statements of
   the four clusters (no writer base has one: pilot 2 w03 is STRUCTURE_DIFFERS), one unit per cluster, as a
   supplementary arm reported apart from D's own row: one domain conjunct `0 ≤ E`, `≤` -> `<`, or E's additive
   constant c -> c/2.
6. Q-a only on non-negated statements: the outermost `∀` binder group and the hypotheses on it that follow it
   directly; every such `→` becomes `∧` (c3.py's `_exists_form`). On a refutation `¬ ∀ x, h → P` the rule would give
   `¬ ∃ x, h ∧ P`, i.e. Q-b's shape; we leave that to Q-b.
7. Q-b: `¬ (∀ x, h → P)` -> `∀ x, h → ¬ P` with x the outermost binder group and h its hypotheses (c3.py's Q1,
   `q_scope`, the prior art): the negation moves past x and h onto the rest. Read literally (`∀ x, ¬ (h → P)`) the
   plant would assert every h, false at once outside the range; we did not draw that reading. For the entropy
   refutation (`∀ lam, 0 < lam → ∀ uL uR, 0 ≤ Q`) the rest keeps `∀ uL uR`, so the plant says "for every lam the
   inequality fails somewhere", not "fails everywhere".
8. N: the census's sites only (a leading `¬`, an order relation in the conclusion). "add/remove the leading ¬ of a
   refutation" is read as removing it: adding a `¬` to a VERIFIED statement is a site on every unit and the census
   does not count it. The writer texts give N sites in 2 clusters (cl59, cl60), so reference statements of other
   N-eligible clusters were added (seeded cluster order, one unit per cluster, statements of at most 2000
   characters), to 8 plants in >= 4 clusters. Q-b likewise (2 writer clusters, 2 reference clusters added).
9. Draw: per arm, clusters in a seeded order, one plant per cluster per round, a second round only to reach the
   target (O, C, D: 8; Q-a 6; Q-b 4; N 8; D-mono 4), at most 2 per cluster; in a cluster with two bases the second
   plant goes on the second base; the rule's arms are taken in a seeded cycle so that each arm is exercised, the
   site within an arm drawn at random.
10. Labels: `equiv.run` on the plant against its unit's reference (`data/references.json`), one batch per arm, at
    arm S's N heartbeats; the revision-9 normalizers N1/N2 apply as in arm S. A polarity MISMATCH counts as
    certified only if the split's hypotheses and body are identical (the decision's text: the normalized one when
    its certificates were proved). For an N-drop-neg plant on a writer text this never holds (the writer's surface
    is not the store's), so it is polarity-uncertified by the brief's rule; the table notes where a chain
    certificate exists (base MATCH in Lean, plant = base without its `¬ (…)` as text).
11. Plant truth is inferred only where the label settles it; elsewhere "unknown".
"""


def write(res: dict) -> tuple[str, str]:
    return (json.dumps(res, indent=1, ensure_ascii=False, sort_keys=True) + "\n", render(res))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--lean", action="store_true", help="run the Lean batch of --arm and cache it")
    ap.add_argument("--arm", choices=ARMS)
    ap.add_argument("--chunk", type=int, default=0, help="with --lean: one Lean batch per CHUNK plants")
    ap.add_argument("--check", action="store_true", help="exit 1 if results.json or PROBE.md would differ")
    a = ap.parse_args(argv)
    if a.lean:
        if not a.arm:
            ap.error("--lean needs --arm")
        run_arm(P.draw(), a.arm, a.chunk)
        return 0
    js, md = write(assemble())
    if a.check:
        same = RESULTS.is_file() and RESULTS.read_text() == js and REPORT.is_file() and REPORT.read_text() == md
        print("ok" if same else "differs")
        return 0 if same else 1
    RESULTS.write_text(js)
    REPORT.write_text(md)
    print(f"wrote {RESULTS.relative_to(ROOT)}, {REPORT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
