"""Decide, per unit, whether a fresh statement says what the reference says, pointwise (NOTES.md, "The criterion").

Usage:
  uv run python research/next-paper/fresh-writer/harness/equiv.py --statements statements.json --out equiv.json
      [--ids ids.json] [--refs data/references.json] [--sanity data/sanity.json] [--heartbeats N]
      [--errors errors.json]

statements.json: {unit_id: {"statement": "<Lean text>", "notes": "..."}}. A unit id is a reference key (`uid #ci`,
data/references.json), or a neutral id that --ids maps to one ({neutral id: key}, written by stage_writer.py).

Per unit, all in ONE Lean batch (import PhysVerify.Scheme, open PhysVerify PhysVerify.Scheme; continued in a further
file where Lean stops at its 100-error limit, leanrun.py; `lean_files` counts the files):
  elab    `F → F`: the fresh text elaborates (else ELAB_FAIL, whatever else happens);
  dom     (i) `∀ params, Dom_fresh ↔ Dom_ref`;
  body    (ii) `∀ params, Dom_ref → (Body_fresh ↔ Body_ref)`, proved only by congruence from term equality of the
          aligned leaves (structure.py), never by proving both bodies true;
  wd_*    a domain witness: `Dr(p) ∧ ¬ Df(p)` or `Df(p) ∧ ¬ Dr(p)` at a rational point, by norm_num;
  wb      a body witness at a point of both domains (witness.py).
Outcome:
  ELAB_FAIL          the fresh text does not elaborate against the library;
  STRUCTURE_DIFFERS  the split or the alignment fails (other binders, polarity, predicate, arity), with the detail;
  MATCH              (i) and (ii) both accepted;
  MISMATCH           at least one witness accepted by Lean; direction from the witnesses: a point the reference
                     covers and the fresh statement leaves out, or where the fresh body holds and the reference's
                     fails, is evidence that the fresh statement is WEAKER; the converse, STRONGER; both,
                     INCOMPARABLE. For a negated statement the two are swapped (¬ reverses implication);
  UNDECIDED          neither (a witness found by Python only is listed, not counted);
  HARNESS_ERROR      MATCH and a witness both accepted (cannot happen if the harness is right; never folded in).
The wall-clock limit of the batch is a crash guard: if it is hit the run fails (exit 2) and nothing is written.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import leanrun  # noqa: E402
import leanterm as T  # noqa: E402
import structure as S  # noqa: E402
import witness as W  # noqa: E402

DATA = HERE / "data"


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def binder(names: list[str]) -> str:
    return f"∀ ({' '.join(names)} : ℝ), " if names else ""


def plan(i: int, fresh: str, ref: dict, ref_true: bool) -> dict:
    """The obligations of one unit and what each one means."""
    tag = f"u{i:03d}"
    p = {"elab": f"elab_{tag}", "items": [(f"elab_{tag}", f"({fresh}) → ({fresh})", "intro h\nexact h")],
         "structure": None, "witnesses": [], "python_only": None}
    try:
        rs = S.split(ref["statement"])
        fs = S.rename_params(S.split(fresh), rs)
        leaves = S.align(fs.body, rs.body)
        body_proof = S.body_iff_proof(rs.names, len(rs.hyps), fs.body, rs.body)
    except (T.ParseError, S.StructureError) as ex:
        p["structure"] = f"{type(ex).__name__}: {ex}"
        return p
    names, hf, hr = rs.names, fs.hyps, rs.hyps
    p["dom"], p["body"] = f"dom_{tag}", f"body_{tag}"
    p["leaves_differ"] = len(leaves)
    p["items"].append((p["dom"], f"{binder(names)}({T.pr(T.conj(hf))}) ↔ ({T.pr(T.conj(hr))})",
                       "\n".join(S.dom_iff_proof(names))))
    p["items"].append((p["body"], f"{binder(names)}({T.pr(T.conj(hr))}) → (({T.pr(fs.body)}) ↔ ({T.pr(rs.body)}))",
                       "\n".join(body_proof)))
    for kind, point in sorted(W.domain_witnesses(names, hf, hr).items()):
        name = f"wd_{tag}_{kind}"
        ins, outs = (hr, hf) if kind.startswith("ref_only") else (hf, hr)
        p["items"].append(W.domain_obligation(name, names, ins, outs, point))
        p["witnesses"].append({"name": name, "on": "domain", "kind": kind, "point": _pt(point),
                               "evidence": "weaker" if kind.startswith("ref_only") else "stronger"})
    if leaves:
        w = W.body_witness(names, hf, hr, fs.body, rs.body, ref_true and not rs.neg)
        if w and "python_only" in w:
            p["python_only"] = {**w["python_only"], "point": _pt(w["python_only"]["point"])}
        elif w:
            name = f"wb_{tag}"
            p["items"].append(W.body_obligation(name, names, hf, hr, fs.body, rs.body, ref["statement"], len(hr), w))
            p["witnesses"].append({"name": name, "on": "body", "point": _pt(w["point"]),
                                   "kind": "fresh_fails" if w["ref"] else "ref_fails",
                                   "uses_reference": w["proof_ref"] is None and w["ref"],
                                   "evidence": "stronger" if w["ref"] else "weaker"})
    p["neg"] = rs.neg
    return p


def _pt(point: dict) -> dict:
    return {k: str(v) for k, v in point.items()}


FLIP = {"weaker": "stronger", "stronger": "weaker"}


def outcome(p: dict, res: dict) -> dict:
    out = {"elab": res[p["elab"]]}
    if not out["elab"]:
        return {**out, "outcome": "ELAB_FAIL"}
    if p["structure"]:
        return {**out, "outcome": "STRUCTURE_DIFFERS", "detail": p["structure"]}
    out.update({"dom_equal": res[p["dom"]], "body_equal": res[p["body"]], "leaves_differ": p["leaves_differ"]})
    wits = [{**w, "lean": res[w["name"]]} for w in p["witnesses"]]
    out["witnesses"] = [{k: v for k, v in w.items() if k != "name"} for w in wits]
    if p["python_only"]:
        out["python_only_witness"] = p["python_only"]
    good = [w for w in wits if w["lean"]]
    if out["dom_equal"] and out["body_equal"]:
        out["outcome"] = "HARNESS_ERROR" if good else "MATCH"
        return out
    if good:
        ev = {FLIP[w["evidence"]] if p["neg"] else w["evidence"] for w in good}
        out["outcome"] = "MISMATCH"
        out["direction"] = ("fresh_" + ev.pop()) if len(ev) == 1 else "incomparable"
        return out
    out["outcome"] = "UNDECIDED"
    return out


def run(statements: dict, refs: dict, sanity: dict | None, heartbeats: int, errors: Path | None = None) -> dict:
    keys = sorted(statements)
    plans, items = {}, []
    for i, k in enumerate(keys):
        rk = statements[k]["ref"]
        ref = refs[rk]
        ok = bool(sanity and sanity["units"].get(rk, {}).get("accepted"))
        plans[k] = plan(i, statements[k]["statement"], ref, ref_true=ok and ref["verdict"] == "VERIFIED")
        items += plans[k]["items"]
    stats: dict = {}
    res = leanrun.run(items, heartbeats=heartbeats, log=errors, stats=stats)
    units = {k: {"ref": statements[k]["ref"], **outcome(plans[k], res)} for k in keys}
    counts = {}
    for u in units.values():
        counts[u["outcome"]] = counts.get(u["outcome"], 0) + 1
    return {"heartbeats": heartbeats, "obligations": len(items), "lean_files": stats["lean_files"],
            "counts": dict(sorted(counts.items())),
            "units": units}


def load_statements(path: Path, ids: Path | None, refs: dict) -> tuple[dict, list[str]]:
    raw = json.loads(path.read_text())
    m = json.loads(ids.read_text()) if ids else {}
    out, bad = {}, []
    for uid, v in raw.items():
        key = m.get(uid, uid)
        if key not in refs:
            bad.append(f"{uid}: no reference")
        elif not isinstance(v, dict) or not isinstance(v.get("statement"), str):
            bad.append(f"{uid}: no statement string")
        else:
            out[uid] = {**v, "ref": key}
    return out, bad


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--statements", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--ids", type=Path)
    ap.add_argument("--refs", type=Path, default=DATA / "references.json")
    ap.add_argument("--sanity", type=Path, default=DATA / "sanity.json")
    ap.add_argument("--heartbeats", type=int, default=leanrun.HEARTBEATS)
    ap.add_argument("--errors", type=Path)
    a = ap.parse_args(argv)
    refs = json.loads(a.refs.read_text())["references"]
    sanity = json.loads(a.sanity.read_text()) if a.sanity.is_file() else None
    statements, bad = load_statements(a.statements, a.ids, refs)
    for x in bad:
        print("skipped:", x)
    try:
        out = run(statements, refs, sanity, a.heartbeats, a.errors)
    except leanrun.BatchFailed as ex:
        print(f"FAILED RUN (the Lean batch did not finish; no verdicts): {ex}")
        return 2
    out["inputs"] = {"statements_sha256": sha256(a.statements.read_bytes()),
                     "refs_sha256": sha256(a.refs.read_bytes()), "skipped": bad}
    a.out.write_text(json.dumps(out, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    print(f"{len(out['units'])} units, {out['obligations']} obligations: {out['counts']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
