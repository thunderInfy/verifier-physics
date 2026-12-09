"""Round 7, G1: REPORT_G1_R7.{json,md} from the committed probe run of Trixi.jl #0 and #1 (run_g1_r7/, written by
run_g1_r7.py). Deterministic: `--check` rebuilds both files from the committed inputs and compares bytes.

    uv run python benchmark/claims_r7/g1_member/report_g1_r7.py [--check]

What it reads (all committed): run_g1_r7/state.json and the probe traces under run_g1_r7/w/, FREEZE_G1_R7.json,
SMOKE_G1_R7.json, claim_0/1/MEMBER.txt, PREREG_R7.md (the expected outcomes, copied from the 2026-12-08 G1 entry's
item 3 in code), SPIKE_G1_R7.md (the secondary BLAS line, cited by line, not rebuilt), REPORT_RECLASS_R7.json (the
two denominators). No Julia, no probe.

Grading (no new grade): per claim, probe_g1_r7.outcome_of on the record; a reached claim is graded by report_r5's
verdict path (`_verdict_of`: verdict_r5.verdict on the claim as resolve_repo gives it, with the manifest's
default_config) and worded "for the member with sha256 <MEMBER.txt sha256>". A NOT REACHED (member ...) has no verdict
and is final (2026-12-09 entry, item 1).

EXPECTED vs GOT. The expected text is the entry's; the comparison is computed from the checker result on the side the
claim selects (verdict_r5: time_dependence unstated -> non-autonomous):
  #0 "order 2 exact ...": MATCH iff the selected order is decided as exactly 2 (order 3 shown to fail), orders 1..2
     carry the label VERIFIED, and the round 5 verdict is ACCEPTED.
  #1 "order 3 only to about 2^-55, so at best COMPUTED-WITHIN-BOUND, never VERIFIED": MATCH iff orders 1..3 hold on
     the selected side, order 3's label there is COMPUTED-WITHIN-BOUND, and the order is not certified.
  Anything else reached: SURPRISE. Not reached: "not reached, no comparison" (neither).

The #1 bound line: the checker's own numbers, recomputed from the archived trace with the pinned functions
(harvest.decide -> recognise's entries -> rk_round2.verdicts): per order and side the label, max |exact residual| at the
doubles and the a-priori radii; per stage row c_i, sum_j a_ij, their exact difference and the row's bound. Every
value is an exact rational of the doubles the probe read (Fraction), never a Rational*Float64 promotion.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import os
import re
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
R7 = os.path.dirname(HERE)
ME = os.path.abspath(__file__)


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


G = _load("run_g1_r7_for_report", os.path.join(HERE, "run_g1_r7.py"))
P, R = G.P, G.R
RP, V, H, M7 = R.RP, R.V, R.H, P.M7

RUN = G.ARCHIVE
PREREG = os.path.join(R7, "PREREG_R7.md")
SPIKE = os.path.join(R7, "SPIKE_G1_R7.md")
RECLASS = os.path.join(R7, "REPORT_RECLASS_R7.json")
SMOKE = os.path.join(R7, "g1_writers", "SMOKE_G1_R7.json")
OUT_JSON, OUT_MD = os.path.join(R7, "REPORT_G1_R7.json"), os.path.join(R7, "REPORT_G1_R7.md")
ENTRY_HEAD = "## 2026-12-08 Round 7, G1: the Trixi.jl PERK member channel"
WRITERS_HEAD = "## 2026-12-09 Round 7, G1: adapter writers for Trixi.jl #0 and #1"
MATCH, SURPRISE, NO_COMPARISON = "MATCH", "SURPRISE", "not reached, no comparison"
CLAIM0, CLAIM1 = f"{P.REPO}#0", f"{P.REPO}#1"
SPIKE_ROWS = ("| 1 (part 1's member) |", "| 2 (default on this 4-CPU VM) |", "| 4 |")
SPIKE_TABLE_HEAD = "| BLAS threads | rows where fl(c_i - a_{i,i-1}) rounds"
SPIKE_PERK2 ="PERK2's order 2 is exact in all three members."


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def rel(p):
    return os.path.relpath(p, ROOT)


# ---------------------------------------------------------------- the prereg texts

def entry_text(head, prereg=PREREG):
    text = open(prereg, encoding="utf-8").read()
    i = text.index(head)
    j = text.find("\n## ", i + 1)
    return text[i:j if j >= 0 else len(text)]


def expected_texts(prereg=PREREG) -> dict:
    """{claim: expected text} from the 2026-12-08 G1 entry, item 3 (whitespace runs of the wrapped lines joined)."""
    t = re.sub(r"\s+", " ", entry_text(ENTRY_HEAD, prereg))
    m = re.search(r"Expected outcomes, stated now from the spike residuals: #0 (.+?\)); #1 (.+?)\. The grade line", t)
    if not m:
        raise SystemExit(f"{rel(prereg)}: item 3's expected outcomes not found")
    return {CLAIM0: m.group(1), CLAIM1: m.group(2)}


# ---------------------------------------------------------------- the comparison

def selected_side(claim) -> str:
    return "autonomous" if V.effective_time_dependence(claim.time_dependence) == "autonomous" else "nonautonomous"


def labels(cfg, side, upto) -> list:
    prof = (cfg.get("rk_round2") or {}).get("orders") or {}
    return [(prof.get(str(q)) or {}).get(side) for q in range(1, upto + 1)]


def compare(claim_id, reached, cfg=None, result=None, verdict=None, side=None) -> dict:
    """{'flag': MATCH | SURPRISE | NO_COMPARISON, 'got': text} (module docstring)."""
    if not reached:
        return {"flag": NO_COMPARISON, "got": "not reached"}
    o = getattr(result, side) if result is not None else None
    if not isinstance(o, V.Order):
        why = o.reason if isinstance(o, V.Undecided) else "no decided order"
        return {"flag": SURPRISE, "got": f"{side} order undecided ({why}); round 5 verdict {verdict.verdict}"}
    shown = V.show_order(o)
    labs = labels(cfg, side, max(o.order, 3))
    got = (f"{side}: {shown} ({'certified' if o.certified else 'not certified'}); labels orders 1..{len(labs)}: "
           f"{', '.join(map(str, labs))}; round 5 verdict {verdict.verdict}"
           + (f" ({verdict.reason})" if verdict.reason else ""))
    if claim_id == CLAIM0:
        ok = (o.order == 2 and not o.at_least and labs[:2] == ["VERIFIED", "VERIFIED"]
              and verdict.verdict == V.ACCEPTED)
    elif claim_id == CLAIM1:
        ok = o.order >= 3 and not o.certified and labs[2] == V.WITHIN_BOUND
    else:
        raise SystemExit(f"{claim_id}: no expected outcome in the G1 entry")
    return {"flag": MATCH if ok else SURPRISE, "got": got}


# ---------------------------------------------------------------- the #1 bound line (checker numbers from the trace)

def _frac_text(x: Fraction) -> str:
    if x == 0:
        return "0"
    return f"{float(x):.3g} (2^{math.log2(abs(x)):.1f})"


def bound_line(run, key) -> dict:
    """rk_round2's full output on what the probe read (module docstring)."""
    from physverify import rk_round2 as RR
    from physverify.stepmap import recognise as RC
    w = P.probe_work(run, key, 0)
    tr = H._read_jsonl(os.path.join(w, "trace.jsonl"))[0]["trace"]
    s = H.decide(tr)["state"]
    A, b, c, _, _ = RC.read_table(s)
    rad = s["radius"]
    n = len(b)
    Ae = [[RC._entry(RR, A[i][j], rad["A"][i][j]) for j in range(n)] for i in range(n)]
    be = [RC._entry(RR, b[j], rad["b"][j]) for j in range(n)]
    ce = None if c is None else [RC._entry(RR, ci, rad["c"][i]) for i, ci in enumerate(c)]
    ver = RR.verdicts(Ae, be, ce, orders=RC.ORDERS)
    orders = {}
    for p, v in ver["orders"].items():
        orders[str(p)] = {side: {k: v[side].get(k) for k in ("label", "max_abs_residual", "exact_pass")}
                          | {"max_radius": str(max([e.radius for e in [x for r in Ae for x in r] + be
                                                    + (ce if side == "nonautonomous" and ce else [])]))}
                          for side in ("autonomous", "nonautonomous")}
    rows = []
    for i in range(n):
        r = sum((A[i][j] for j in range(i)), Fraction(0))
        bound = (ce[i].radius if ce else 0) + sum((Ae[i][j].radius for j in range(i)), Fraction(0))
        lab = ver["stage_times"][i]["label"] if ver.get("stage_times") else None
        rows.append({"row": i + 1, "c": str(c[i]) if c else None, "row_sum": str(r),
                     "c_minus_row_sum": str(c[i] - r) if c else None,
                     "c_minus_row_sum_text": _frac_text(c[i] - r) if c else None,
                     "bound": str(bound), "bound_text": _frac_text(bound), "label": lab})
    # the autonomous order conditions up to 3 against the row sums r and against the stored c (exact rationals)
    r_ = [sum((A[i][j] for j in range(i)), Fraction(0)) for i in range(n)]

    def conds(x):
        Ax = [sum((A[i][j] * x[j] for j in range(n)), Fraction(0)) for i in range(n)]
        return {"b.1 - 1": sum(b) - 1, "b.x - 1/2": sum(bi * xi for bi, xi in zip(b, x)) - Fraction(1, 2),
                "b.x^2 - 1/3": sum(bi * xi * xi for bi, xi in zip(b, x)) - Fraction(1, 3),
                "b.(A x) - 1/6": sum(bi * y for bi, y in zip(b, Ax)) - Fraction(1, 6)}
    residuals = {"row sums (x = r)": {k: _frac_text(v) for k, v in conds(r_).items()}}
    if c is not None:
        residuals["stored c (x = c)"] = {k: _frac_text(v) for k, v in conds(c).items()}
    dyadic = all((x.denominator & (x.denominator - 1)) == 0 for x in [*(e for row in A for e in row), *(c or [])])
    return {"orders": orders, "stage_rows": rows, "residuals_order3": residuals, "table_kind": ver["table_kind"],
            "A_and_c_dyadic_rationals": dyadic, "b": [str(x) for x in b],
            "rows_off": [x["row"] for x in rows if x["c_minus_row_sum"] not in (None, "0")]}


def within_bound_reading(bl, side) -> str:
    """Where 'within bound' sits for #1: the order conditions (an order label COMPUTED-WITHIN-BOUND) and/or the row
    sums (a stage row c_i != sum_j a_ij inside its bound)."""
    on_orders = [p for p, o in bl["orders"].items() if int(p) <= 3 and o[side]["label"] == V.WITHIN_BOUND]
    on_rows = [x["row"] for x in bl["stage_rows"] if x["label"] == "CONSISTENT-WITHIN-BOUND"]
    parts = []
    if on_orders:
        parts.append(f"on the order conditions (orders {', '.join(on_orders)} on the {side} side are "
                     "COMPUTED-WITHIN-BOUND)")
    if on_rows:
        parts.append(f"on the row sums (c_i vs sum_j a_ij within bound at rows {', '.join(map(str, on_rows))})")
    return " and ".join(parts) if parts else "neither (no within-bound label on orders 1..3 or on a stage row)"


# ---------------------------------------------------------------- the spike citation (secondary line)

def spike_citation(spike=SPIKE) -> dict:
    lines = open(spike, encoding="utf-8").read().splitlines()
    head = [i for i, ln in enumerate(lines) if ln.startswith(SPIKE_TABLE_HEAD)]
    if len(head) != 1:
        raise SystemExit(f"{rel(spike)}: the part 2 (a) table header found {len(head)} times")
    rows = []
    for k, pref in enumerate(SPIKE_ROWS):
        n = head[0] + 2 + k                              # header, separator, then the three member rows in order
        if not lines[n].startswith(pref):
            raise SystemExit(f"{rel(spike)}:{n + 1}: expected the row {pref!r}")
        rows.append({"line": n + 1, "text": lines[n]})
    n2 = [i for i, ln in enumerate(lines) if SPIKE_PERK2 in ln]
    if len(n2) != 1:
        raise SystemExit(f"{rel(spike)}: {SPIKE_PERK2!r} found {len(n2)} times")
    return {"file": rel(spike), "sha256": sha256(spike), "perk3_rows": rows,
            "perk2": {"line": n2[0] + 1, "text": SPIKE_PERK2},
            "note": "as measured in the spike (exact rationals of the stored doubles); cited, not rebuilt; not a "
                    "verdict; no claim is scored on the BLAS 2 or 4 members (2026-12-08 entry, item 5)"}


# ---------------------------------------------------------------- the report

def claims_of_repo():
    rep = next(r for r in R.load_repos() if r["repo"] == P.REPO)
    rr = RP.RS.resolve_repo(rep["repo"], rep["writer_a"], rep["writer_b"])
    return {RP.claim_key(rr.repo, i): c for i, c in enumerate(rr.claims)}


def writer_facts(key, smoke, freeze):
    row = next(r for r in smoke["rows"] if r["key"] == key)
    fz = next(k for k in freeze["keys"] if k["key"] == key)
    out_dir = os.path.join(R7, "g1_writers", "out", key)
    rewrites = int(os.path.exists(os.path.join(out_dir, G.SG.REWRITE_DIR, "adapter_r6.json")) or bool(row.get("rewrite")))
    return {"writers": 1, "rewrites_used": rewrites, "smoke_first_attempt": row["overall"], "smoke_final": row["final"],
            "adapter": fz["adapter"], "adapter_sha256": fz["adapter_sha256"]}


def build(run=RUN):
    state = json.load(open(os.path.join(run, "state.json"), encoding="utf-8"))
    freeze = json.load(open(G.FREEZE, encoding="utf-8"))
    smoke = json.load(open(SMOKE, encoding="utf-8"))
    reclass = json.load(open(RECLASS, encoding="utf-8"))
    entries = G.entries(freeze)
    expected = expected_texts()
    resolved = claims_of_repo()
    outs = G.outcomes(state)
    rows = []
    for key in sorted(P.G1_KEYS):
        g = P.G1_KEYS[key]
        cid = g["claim"]
        mtxt = open(g["member_txt"], encoding="utf-8").read()
        member = M7.parse_member(mtxt)["coefficients sha256"]
        rec, o = state["keys"][key], outs[cid]
        row = {"claim": cid, "key": key, "member_txt": rel(g["member_txt"]), "member_sha256": member,
               "writer": writer_facts(key, smoke, freeze), "wall_s": state["wall_s"][key],
               "expected": expected[cid], "in_denominators": {
                   "preregistered": reclass["denominators"]["preregistered"],
                   "after_entry": reclass["denominators"]["after_entry"],
                   "moved_by_the_entry": cid in reclass["moved"]}}
        if not o["reached"]:
            mc = rec["member_check"]
            row["outcome"] = o["cause"]
            row["not_reached"] = {"cause": o["cause"], "reason": mc["reason"],
                                  "sha256": {k: mc.get(k) for k in ("member_sha256", "fresh_sha256",
                                                                     "adapter_member_sha256") if k in mc},
                                  "detail": mc.get("detail") or (mc.get("member_channel") or {}).get("detail")}
            ch = mc.get("member_channel") or {}
            if mc["reason"] == P.MEMBER_MISMATCH:
                row["not_reached"]["semi_diff"] = ch.get("semi_diff")
            if ch.get("observed") is not None:
                row["not_reached"]["observed"] = ch["observed"]
            row["final"] = "final: no rerun, no adapter edit, no other writer (2026-12-09 entry, item 1)"
            row["comparison"] = compare(cid, False)
        else:
            c = resolved[cid]
            side = selected_side(c)
            oo = {**o, "default_config": entries[key]["default_config"]}
            v = RP._verdict_of(cid, c, oo, frozenset())
            wording = rec["result"].get("member_wording")
            ch = rec["result"].get("member_channel") or {}
            if wording != f"for the member with sha256 {member}":
                raise SystemExit(f"{cid}: member wording {wording!r} is not the MEMBER.txt sha256's (member channel "
                                 f"{ch.get('status')})")
            row["outcome"] = (f"{v.verdict} for the member with sha256 {member}"
                              + (f" ({v.reason})" if v.reason else "") + f"; compared side {v.side}")
            row["verdict"] = {"verdict": v.verdict, "reason": v.reason, "side": v.side,
                              "default_config": v.default_config, "classes": list(v.classes),
                              "checker_lines": V.render(v)[1:], "harvest_verdict": rec["result"].get("verdict"),
                              "orders": (rec["result"].get("rk_round2") or {}).get("orders"),
                              "stage_times": (rec["result"].get("rk_round2") or {}).get("stage_times")}
            row["member_channel"] = {"status": ch.get("status"), "adapter_member_sha256":
                                     ch.get("adapter_member_sha256"), "steps_observed": ch.get("steps_observed"),
                                     "fresh_sha256": (rec["result"].get("member") or {}).get("fresh_sha256")}
            row["comparison"] = compare(cid, True, rec["result"], o["result"], v, side)
            if cid == CLAIM1:
                bl = bound_line(run, key)
                row["bound_line"] = {"within_bound_on": within_bound_reading(bl, side), "side": side, **bl}
        rows.append(row)
    surprises = [r for r in rows if r["comparison"]["flag"] == SURPRISE]
    return {"schema": "claims_r7/g1 report v1",
            "what": "round 7 G1: the probe of Trixi.jl #0 and #1 on the frozen writer adapters "
                    "(benchmark/claims_r7/g1_member/report_g1_r7.py)",
            "claims": rows, "surprises": [r["claim"] for r in surprises],
            "secondary_blas_line": spike_citation(),
            "denominators": {"preregistered": reclass["denominators"]["preregistered"],
                             "after_entry": reclass["denominators"]["after_entry"],
                             "source": rel(RECLASS),
                             "g1_claims_reached": [r["claim"] for r in rows if "verdict" in r]},
            "inputs": {rel(p): sha256(p) for p in (os.path.join(run, "state.json"), G.FREEZE, SMOKE, PREREG, SPIKE,
                                                   RECLASS, ME, G.ME,
                                                   *(P.G1_KEYS[k]["member_txt"] for k in sorted(P.G1_KEYS)))}}


def first_paragraph(doc) -> str:
    parts = []
    for r in doc["claims"]:
        parts.append(f"{r['claim']}: {r['outcome']} [{r['comparison']['flag']}]")
    lead = "; ".join(parts) + "."
    if doc["surprises"]:
        lead = (f"SURPRISE on {', '.join(doc['surprises'])}: the result differs from the outcome the 2026-12-08 entry "
                f"expected (rows below). " + lead)
    return lead


def _md_lines_not_reached(r):
    nr = r["not_reached"]
    out = [f"- Cause: **{nr['reason']}**. No verdict. {r['final']}."]
    for k, v in nr["sha256"].items():
        out.append(f"- {k}: `{v}`")
    if nr.get("detail"):
        out.append(f"- detail: {nr['detail']}")
    sd = nr.get("semi_diff")
    if sd:
        out.append(f"- `semi` diff ({sd['note']}):")
        out += ["", "```diff", sd.get("diff") or "(no diff)", "```", ""]
    return out


def render_md(doc, json_sha) -> str:
    L = ["# Round 7, G1: probe of Trixi.jl #0 and #1 on the frozen writer adapters", "",
         "Generated by `benchmark/claims_r7/g1_member/report_g1_r7.py`; do not edit by hand.",
         f"PIN: sha256 of `REPORT_G1_R7.json` = `{json_sha}`.", "", first_paragraph(doc), "",
         "Rules: PREREG_R7.md, entries \"Round 7, G1\" (2026-12-08) and \"Round 7, G1: adapter writers ...\" "
         "(2026-12-09). Raw run: `benchmark/claims_r7/g1_member/run_g1_r7/` (run_g1_r7.py). A verdict is worded for "
         "the member (frozen coefficient bytes plus pinned code), never for the constructor call.", ""]
    for r in doc["claims"]:
        w = r["writer"]
        L += [f"## {r['claim']}", "", f"Key `{r['key']}`.", "", f"**Outcome:** {r['outcome']}", "",
              f"- EXPECTED (2026-12-08 entry, item 3, verbatim): \"{r['expected']}\"",
              f"- GOT: {r['comparison']['got']}", f"- Comparison: **{r['comparison']['flag']}**",
              f"- Member (MEMBER.txt): sha256 `{r['member_sha256']}`",
              f"- Writer: {w['writers']} writer session, rewrites used {w['rewrites_used']}, smoke "
              f"{w['smoke_first_attempt']} (final {w['smoke_final']}); adapter `{w['adapter']}` sha256 "
              f"`{w['adapter_sha256']}` (FREEZE_G1_R7.json)",
              f"- Probe wall time: {r['wall_s']} s",
              f"- Denominators: in the preregistered {r['in_denominators']['preregistered']} and in the post-entry "
              f"{r['in_denominators']['after_entry']}"
              + (" (moved by the entry)" if r["in_denominators"]["moved_by_the_entry"] else "")]
        if "not_reached" in r:
            L += _md_lines_not_reached(r)
        else:
            v, mc = r["verdict"], r["member_channel"]
            L += [f"- Member channel: {mc['status']}; adapter MEMBER sha256 `{mc['adapter_member_sha256']}`; docs "
                  f"rebuild sha256 `{mc['fresh_sha256']}`; PERK_k1! calls observed {mc['steps_observed']}",
                  f"- Harvest verdict {v['harvest_verdict']}; DEFAULT-CONFIG {v['default_config']}; classes "
                  f"{v['classes'] or 'none'}", "- Checker lines:", "", "```", *v["checker_lines"], "```", ""]
            if v["orders"]:
                L += ["| order | autonomous | non-autonomous |", "|---|---|---|"]
                L += [f"| {p} | {o['autonomous']} | {o['nonautonomous']} |"
                      for p, o in sorted(v["orders"].items(), key=lambda t: int(t[0]))]
                L += [""]
            if v["stage_times"]:
                L += [f"Stage times (rows 1..{len(v['stage_times'])}): {', '.join(v['stage_times'])}", ""]
        if "bound_line" in r:
            b = r["bound_line"]
            L += ["### Where \"within bound\" applies (#1)", "",
                  f"Within bound {b['within_bound_on']}. Every value below is computed in exact rationals from what "
                  f"the probe read: A and c are the doubles taken exactly (all dyadic: {b['A_and_c_dyadic_rationals']}"
                  f"), b = ({', '.join(b['b'])}) as the probe read the code's weights; no Rational*Float64 "
                  "promotion.", "",
                  "| order | side | label | max abs residual at the doubles | largest a-priori entry radius |",
                  "|---|---|---|---|---|"]
            for p, o in sorted(b["orders"].items(), key=lambda t: int(t[0])):
                for side in ("autonomous", "nonautonomous"):
                    x = o[side]
                    mr = x["max_abs_residual"]
                    L.append(f"| {p} | {side} | {x['label']} | "
                             f"{_frac_text(Fraction(mr)) if mr is not None else '0 (exact pass)'} | "
                             f"{_frac_text(Fraction(x['max_radius']))} |")
            L += ["", "| row | c_i - sum_j a_ij | bound (radius of c_i + radii of row i) | label |", "|---|---|---|---|"]
            L += [f"| {x['row']} | {x['c_minus_row_sum_text']} | {x['bound_text']} | {x['label']} |"
                  for x in b["stage_rows"]]
            L += ["", "Order conditions up to 3 (exact): " + "; ".join(
                f"{k}: " + ", ".join(f"{c} = {v}" for c, v in d.items()) for k, d in b["residuals_order3"].items()),
                ""]
        L += [""]
    s = doc["secondary_blas_line"]
    L += ["## Secondary line (not a verdict): order residuals of the three members we built (BLAS 1, 2, 4)", "",
          f"From `{s['file']}` (sha256 `{s['sha256']}`), {s['note']}.", "",
          f"- PERK2(6), line {s['perk2']['line']}: \"{s['perk2']['text']}\"",
          "- PERK3(8), part 2 (a) table (columns: BLAS threads | rows where fl(c_i - a_{i,i-1}) rounds | NLsolve eq. "
          "| order-<=3 conditions, stored c | order-<=3 conditions, row sums):", ""]
    L += [f"  - line {x['line']}: `{x['text']}`" for x in s["perk3_rows"]]
    d = doc["denominators"]
    L += ["", "## Denominators", "",
          f"Preregistered: {d['preregistered']} in-domain claims; after the 2026-12-08 classification entry: "
          f"{d['after_entry']} (`{d['source']}`). Trixi.jl #0 and #1 are in both. G1 claims reached here: "
          f"{', '.join(d['g1_claims_reached']) or 'none'}.", "", "## Inputs (sha256)", ""]
    L += [f"- `{k}` `{v}`" for k, v in sorted(doc["inputs"].items())]
    return "\n".join(L) + "\n"


def dump(doc) -> str:
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--run", default=RUN)
    a = ap.parse_args(argv)
    doc = build(a.run)
    js = dump(doc)
    md = render_md(doc, hashlib.sha256(js.encode()).hexdigest())
    if a.check:
        same = (os.path.exists(OUT_JSON) and open(OUT_JSON, encoding="utf-8").read() == js
                and os.path.exists(OUT_MD) and open(OUT_MD, encoding="utf-8").read() == md)
        print("REPORT_G1_R7 is current" if same else "REPORT_G1_R7 differs from a fresh build")
        return 0 if same else 1
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        fh.write(js)
    with open(OUT_MD, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(first_paragraph(doc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
