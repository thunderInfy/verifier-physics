"""Write RESULTS.md and numbers.json of the limiter / stencil cross-check from results.jsonl (development, not a
result). Reads files only: no checker is run here.

    uv run python benchmark/crosscheck_ls/report.py
    uv run python benchmark/crosscheck_ls/report.py --diff-from OLD_results.jsonl   # writes previous_run.json first

`compute()` is the single source of every number; tests/test_crosscheck_ls.py recomputes it from the results files
and compares with numbers.json.
"""

from __future__ import annotations

import hashlib
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DECIDED = ("VERIFIED", "REFUTED")
TYPES = {"L": "limiter", "S": "stencil"}
COLS = ("both VERIFIED", "both REFUTED", "ours only decided", "second only decided", "both UNKNOWN", "DISAGREE",
        "other")

# Hand classification of every DISAGREE (item id -> (who is wrong, the hand re-check)). Filled in after reading the
# certificates; an unclassified disagreement makes report.py fail.
CLASSIFICATION: dict[str, tuple[str, str]] = {}
REACH_CLASSES = {"S": ("offsets beyond -3..3", "tvd with weights not summing to 1", "box nu_range",
                       "witness bound (MAX_WITNESS_POINTS)"),
                 "L": ("witness bound (MAX_WITNESS_POINTS)",)}
# Read by hand from the reasons of every one-sided row (numbers.json "one_sided"), 2026-12-03.
ONE_SIDED_NOTES = [
    "Stencils: none since the stencil door was widened (2026-12-03, section Before / after). In the first run, 18 items were second-only: 12 with an offset at -3 (`bw/r15/shift#1`, `fromm/r15/shift#0`, every property), which the door refused, and 6 TVD items whose weights do not sum to 1 (`lf/r15/{transpose#0,sign#0,sign#2,swap#0,swap#1}`, `fromm/r15/swap#1`), which the second method VERIFIED by sum_j |c_j(nu)| <= 1 and the door could not (it used only sum c_k = 1 and c_k >= 0). The door now takes offsets -3..3 and decides TVD by sum_k |c_k(nu)| <= 1 exactly, labelling the 6 as TVD but not consistent; the change was designed after seeing these items (`designed_after.json`).",
    "Limiters, `koren/r15/transpose#0` (L1, L3, L4): one 15-place constant with two adjacent digits swapped; our "
    "door found an exact witness for L1 (c2 = 22598870056499/33898305084748) and whole-box exclusions for L3 and "
    "L4 (at long rational r0, both re-checked); the second method's witness candidates "
    "(simplest rational, printed value, corners) and fixed r0 set found neither. Search reach of the second "
    "method, not a disagreement.",
    "Timeouts (120 s, not retried): ours on `umist/r15/typo12#{0,1,2}/L3` (the exact decision on a 15-place "
    "symmetric-condition polynomial: our door took 61-85 s on the other UMIST L3 mutants); the second method on "
    "`smart/r15/typo12#0/L3` and `umist/r15/typo12#{1,2}/L3`. Where one side answered it was REFUTED.",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(name):
    p = HERE / name
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def prop_name(it):
    p = it["property"]
    return f"order {p['order']}" if isinstance(p, dict) else p


def prop_group(it):
    """The property column of the agreement table: order p relative to the known order of the source stencil."""
    p = it["property"]
    if isinstance(p, dict):
        return "order"
    return p


def cell(o, s):
    if o in DECIDED and s in DECIDED:
        return ("both " + o) if o == s else "DISAGREE"
    if o == "UNKNOWN" and s == "UNKNOWN":
        return "both UNKNOWN"
    if o in DECIDED and s == "UNKNOWN":
        return "ours only decided"
    if s in DECIDED and o == "UNKNOWN":
        return "second only decided"
    return "other"


def reach_reason(it, r):
    """The KERNEL-REACH class of one of our UNKNOWNs."""
    why = r["ours"].get("reason") or ""
    if it["type"] == "S":
        if "offset" in why and ("-3..3" in why or "-2..2" in why):
            return "offsets beyond -3..3"
        if prop_group(it) == "tvd" and ("sum" in why and ("1" in why)):
            return "tvd with weights not summing to 1"
        if "nu_range" in why:
            return "box nu_range"
    if "MAX_WITNESS_POINTS" in why:
        return "witness bound (MAX_WITNESS_POINTS)"
    if "normalisation refused" in why:
        return "other: slope normalisation refused"
    if "limit:" in why:
        return "other: time / degree limit"
    if "certificate failed re-check" in why:
        return "other: certificate failed re-check"
    if "no exact witness" in why:
        return "other: no witness among the candidates, nothing excluded"
    return "other: " + why[:90]


def compute(items=None, results=None):
    items = items if items is not None else load("items.jsonl")
    results = results if results is not None else load("results.jsonl")
    by_id = {it["id"]: it for it in items}
    res = {r["id"]: r for r in results}
    n = {"items": len(items), "results": len(res), "missing": sorted(set(by_id) - set(res))}
    # counts per type x variant x operator
    counts = Counter(f"{it['type']}|{it['variant']}|{it['operator']}" for it in items)
    n["item_counts"] = dict(sorted(counts.items()))
    # agreement per type x property
    table = defaultdict(Counter)
    table_op = defaultdict(Counter)
    other_rows = Counter()
    for iid, r in res.items():
        it = by_id[iid]
        c = cell(r["ours"]["verdict"], r["second"]["verdict"])
        table[f"{it['type']}|{prop_group(it)}"][c] += 1
        table[f"{it['type']}|all"][c] += 1
        table_op[f"{it['type']}|{it['operator'] if it['operator'] != 'none' else it['variant']}"][c] += 1
        if c == "other":
            other_rows[f"{r['ours']['verdict']} / {r['second']['verdict']}"] += 1
    n["agreement"] = {k: {c: v[c] for c in COLS} for k, v in sorted(table.items())}
    n["agreement_by_operator"] = {k: {c: v[c] for c in COLS} for k, v in sorted(table_op.items())}
    n["other_rows"] = dict(sorted(other_rows.items()))
    n["disagreements"] = sorted(iid for iid, r in res.items() if cell(r["ours"]["verdict"], r["second"]["verdict"])
                                == "DISAGREE")
    # keys
    misses, keyed = [], Counter()
    for iid, r in res.items():
        k = by_id[iid].get("key")
        if not k:
            continue
        keyed["items"] += 1
        for who in ("ours", "second"):
            v = r[who]["verdict"]
            exactish = by_id[iid]["variant"] in ("exact", "short")
            if v == k:
                keyed[f"{who} match"] += 1
            elif v in DECIDED or exactish:
                misses.append(f"{iid} ({who}): key {k}, got {v}")
            else:
                keyed[f"{who} {v}"] += 1
    n["keys"] = dict(sorted(keyed.items()))
    n["key_misses"] = sorted(misses)
    # RAW vs TYPED (second method)
    diffs, raw_runs = [], 0
    for iid, r in sorted(res.items()):
        sr = r["second_raw"]
        if not sr.get("same_input"):
            raw_runs += 1
        if sr["verdict"] != r["second"]["verdict"]:
            it = by_id[iid]
            expected = r.get("n_short_exact", 0) > 0
            diffs.append({"id": iid, "typed": r["second"]["verdict"], "raw": sr["verdict"],
                          "short_decimals_made_exact": r.get("n_short_exact", 0), "expected": expected,
                          "reason_typed": r["second"]["reason"][:200], "reason_raw": sr["reason"][:200],
                          "variant": it["variant"]})
    n["raw_vs_typed"] = {"items_with_different_raw_input": raw_runs, "verdict_changes": len(diffs),
                         "unexpected": [d["id"] for d in diffs if not d["expected"]], "changes": diffs}
    # normalisation rows: slope items vs their phi twins
    norm = []
    for iid, r in sorted(res.items()):
        it = by_id[iid]
        if it["type"] != "L" or it["form"] != "slope":
            continue
        twin_id = iid.replace(f"L/{it['source']}/", f"L/{it['twin']}/", 1)
        tr = res.get(twin_id)
        row = {"slope": iid, "twin": twin_id, "ours": [r["ours"]["verdict"], tr and tr["ours"]["verdict"]],
               "second": [r["second"]["verdict"], tr and tr["second"]["verdict"]]}
        row["same"] = bool(tr) and row["ours"][0] == row["ours"][1] and row["second"][0] == row["second"][1]
        norm.append(row)
    n["normalisation"] = {"rows": len(norm), "same_on_both_checkers": sum(x["same"] for x in norm),
                          "differ": [x for x in norm if not x["same"]], "all": norm}
    # re-checks
    rc = Counter()
    for r in res.values():
        o = r["ours"]
        if o["verdict"] in DECIDED:
            rc[f"{o['verdict']} rechecked"] += 1
            rc[f"{o['verdict']} recheck ok"] += bool(o.get("recheck", {}).get("ok"))
        if "certificate failed re-check" in (o.get("reason") or ""):
            rc["UNKNOWN after a failed internal re-check"] += 1
    n["rechecks"] = dict(sorted(rc.items()))
    # kernel reach
    reach = defaultdict(Counter)
    reach_ids = defaultdict(list)
    for iid, r in sorted(res.items()):
        if r["ours"]["verdict"] == "UNKNOWN":
            it = by_id[iid]
            c = reach_reason(it, r)
            reach[it["type"]][c] += 1
            reach_ids[c].append(iid)
    for t in ("L", "S"):
        for c in REACH_CLASSES[t]:
            reach[t][c] += 0
    n["kernel_reach"] = {t: dict(sorted(v.items())) for t, v in sorted(reach.items())}
    n["kernel_reach_examples"] = {c: v[:5] for c, v in sorted(reach_ids.items())}
    n["witness_bound_hit_among_unknown"] = sorted(
        iid for iid, r in res.items() if r["ours"]["verdict"] == "UNKNOWN"
        and "MAX_WITNESS_POINTS" in (r["ours"].get("reason") or ""))
    n["one_sided"] = [{"id": iid, "ours": r["ours"]["verdict"], "second": r["second"]["verdict"],
                       "ours_reason": (r["ours"].get("reason") or r["ours"].get("text") or "")[:160],
                       "second_reason": r["second"]["reason"][:160]}
                      for iid, r in sorted(res.items())
                      if cell(r["ours"]["verdict"], r["second"]["verdict"]) in ("ours only decided",
                                                                                 "second only decided", "other")]
    # timeouts and wall time
    wall = {}
    for who in ("ours", "second"):
        for t in ("L", "S"):
            secs = [r[who]["seconds"] for r in res.values() if by_id[r["id"]]["type"] == t]
            if secs:
                wall[f"{who}|{t}"] = {"n": len(secs), "total": round(sum(secs), 1),
                                      "median": round(statistics.median(secs), 3), "max": round(max(secs), 3)}
    n["wall"] = wall
    n["timeouts"] = {who: sorted(iid for iid, r in res.items() if r[who]["verdict"] == "TIMEOUT")
                     for who in ("ours", "second")}
    n["timeouts"]["second_raw"] = sorted(iid for iid, r in res.items() if r["second_raw"]["verdict"] == "TIMEOUT")
    n["errors"] = {who: sorted(iid for iid, r in res.items() if r[who]["verdict"] in ("ERROR", "MALFORMED"))
                   for who in ("ours", "second", "second_raw")}
    pr = HERE / "previous_run.json"
    n["previous_run"] = json.loads(pr.read_text()) if pr.exists() else None
    da = HERE / "designed_after.json"
    if da.exists():
        ids = json.loads(da.read_text())["ids"]
        n["designed_after"] = {iid: {"ours": res[iid]["ours"]["verdict"], "second": res[iid]["second"]["verdict"]}
                               for iid in ids if iid in res}
    return n


def diff_from(old_path):
    """previous_run.json: every verdict (ours, second) that moved between an earlier results.jsonl and this one."""
    old_bytes = Path(old_path).read_bytes()
    old = {r["id"]: r for r in (json.loads(x) for x in old_bytes.decode().splitlines() if x.strip())}
    new = {r["id"]: r for r in load("results.jsonl")}
    both = set(old) & set(new)
    changes = sorted(({"id": iid, "who": who, "before": old[iid][who]["verdict"], "after": new[iid][who]["verdict"]}
                      for iid in both for who in ("ours", "second", "second_raw")
                      if old[iid][who]["verdict"] != new[iid][who]["verdict"]), key=lambda x: (x["who"], x["id"]))
    moves = Counter(f"{x['who']}: {x['before']} -> {x['after']}" for x in changes)

    def c(r):
        return cell(r["ours"]["verdict"], r["second"]["verdict"])
    cells = Counter(f"{c(old[i])} -> {c(new[i])}" for i in both if c(old[i]) != c(new[i]))
    out = {"previous_sha256": hashlib.sha256(old_bytes).hexdigest(), "items_compared": len(both),
           "changes": changes, "moves": dict(sorted(moves.items())), "cell_moves": dict(sorted(cells.items())),
           "why": "physverify/stencil_box.py widened on 2026-12-03 (offsets -3..3; TVD by the exact criterion "
                  "sum_k |c_k(nu)| <= 1, with a consistency label), designed after the 18 second-only items of the "
                  "previous run (designed_after.json); only the stencil items were run again (run.py --redo-type S)"}
    (HERE / "previous_run.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(f"previous_run.json: {len(changes)} verdict changes")


def table_md(rows: dict) -> list[str]:
    out = ["| | " + " | ".join(COLS) + " |", "|---|" + "---|" * len(COLS)]
    for k, v in rows.items():
        t, p = k.split("|")
        out.append(f"| {TYPES[t]} {p} | " + " | ".join(str(v[c]) for c in COLS) + " |")
    return out


def main():
    n = compute()
    for iid in n["disagreements"]:
        assert iid in CLASSIFICATION, f"unclassified disagreement {iid}: read its certificates and classify it"
    n["classification"] = {k: list(v) for k, v in CLASSIFICATION.items()}
    meta = json.loads((HERE / "run_meta.json").read_text())
    objs = json.loads((HERE / "objects.json").read_text())
    seen = json.loads((HERE / "seen_report.json").read_text())
    files = ["benchmark/crosscheck_ls/items.jsonl", "benchmark/crosscheck_ls/make_items.py",
             "benchmark/crosscheck_ls/run.py", "benchmark/crosscheck_ls/results.jsonl", "physverify/typed_entry.py",
             "physverify/phi_box.py", "physverify/phi_box_recheck.py", "physverify/stencil_box.py",
             "physverify/stencil_box_recheck.py", "benchmark/crosscheck_ls/designed_after.json",
             "secondmethod/secondmethod_limiter.py",
             "secondmethod/secondmethod_stencil.py"]
    n["sha256"] = {f: sha(ROOT / f) for f in files}
    n["run_meta"] = meta
    (HERE / "numbers.json").write_text(json.dumps(n, indent=1, sort_keys=True) + "\n")

    L = ["# Cross-check: limiter and stencil doors vs the clean-room second methods", "",
         "**DEVELOPMENT, NOT A RESULT.** A measurement on a fixed development set before any round-2 harvest. "
         "Generated by `benchmark/crosscheck_ls/report.py` from `results.jsonl`; do not edit by hand.", "",
         "Checkers: ours = `physverify/phi_box.py` (limiters) and `physverify/stencil_box.py` (stencils), each "
         "certificate re-checked by `phi_box_recheck.py` / `stencil_box_recheck.py`. Second methods = "
         "`secondmethod/secondmethod_limiter.py` and `secondmethod/secondmethod_stencil.py`, run as subprocesses on "
         "a JSON file (wall time includes the interpreter start, ~0.15 s).", "",
         f"Items: `items.jsonl`, {n['items']} items on {objs['n_objects']} objects (seed {objs['seed']} in "
         f"`make_items.py`), committed with `items.sha256` in a commit of their own before `run.py` first ran. "
         f"Run: {n['results']} of {n['items']}.", "",
         "File hashes (sha256) at this report:", ""]
    L += [f"    {n['sha256'][f]}  {f}" for f in files]
    L += ["", f"Machine: {meta['machine']}, {meta['cpus']} CPUs, Python {meta['python']}; jobs "
          f"{meta['sessions'][-1]['jobs']}; wall time of the run(s): "
          f"{sum(s['wall_seconds'] for s in meta['sessions']):.0f} s; time limit per item per checker "
          f"{meta['time_limit_seconds']} s.", ""]
    L += ["## Common mode (said up front)", "",
          "* The TYPED run applies `physverify/typed_entry.py` (S = 6) once, upstream, and hands both checkers the "
          "same typed object: exact constants as `p/q`, box constants as their written decimal (each box asserted "
          "equal to typed_entry's and to the second method's own reading). An error in typed_entry reaches both "
          "checkers; the RAW run below is the only probe of it here.",
          "* Slope limiters: both checkers normalise L(a, b) to phi(r) = L(r, 1) under the same syntactic "
          "degree-1 rule (docs/limiters.md). An error in that rule would hit both.", ""]
    # disagreements first
    L += ["## Disagreements (one VERIFIED, the other REFUTED)", ""]
    if not n["disagreements"]:
        L += ["**None.** No item had one checker VERIFIED and the other REFUTED.", ""]
    else:
        dis = {r["id"]: r for r in load("DISAGREE.jsonl")}
        for iid in n["disagreements"]:
            who, why = CLASSIFICATION[iid]
            d = dis.get(iid, {})
            L += [f"### `{iid}`", "", f"ours {d.get('ours', {}).get('verdict')}: {d.get('ours', {}).get('text')}",
                  "", f"second {d.get('second', {}).get('verdict')}: {d.get('second', {}).get('reason')}", "",
                  f"Classification: **{who}**. {why}", "",
                  "Certificates (both, in full): `DISAGREE.jsonl`.", ""]
    pr = n.get("previous_run")
    if pr:
        L += ["## Before / after: the stencil door widened (2026-12-03)", "",
              "This run follows a change to `physverify/stencil_box.py` that was designed AFTER the previous run "
              "of this same item set had shown us 18 items the second method decided and our door left UNKNOWN "
              "(12 with an offset at -3, which the door refused; 6 TVD items whose weights do not sum to 1, which "
              "the door's convex-combination test could not verify). Those 18 items were the reason for the "
              "change: offsets -3..3 in every property, TVD decided by the exact criterion sum_k |c_k(nu)| <= 1 "
              "(sufficient and necessary for a linear stencil; proof in stencil_box.py and docs/limiters.md), and "
              "a `consistent` label on every TVD verdict. Their ids are in `designed_after.json`; they are not "
              "fresh evidence for the door. Only the stencil items were run again (`run.py --redo-type S`), on the "
              "same committed `items.jsonl` (sha256 checked against `items.sha256`).", "",
              f"Compared with the previous results.jsonl (sha256 `{pr['previous_sha256']}`), "
              f"{pr['items_compared']} items: {len(pr['changes'])} verdict(s) moved.", "",
              "| checker: before -> after | items |", "|---|---|"]
        L += [f"| {k} | {v} |" for k, v in pr["moves"].items()]
        L += ["", "| agreement cell: before -> after | items |", "|---|---|"]
        L += [f"| {k} | {v} |" for k, v in pr["cell_moves"].items()]
        L += ["", "Every verdict that moved:", "", "| item | checker | before | after |", "|---|---|---|---|"]
        L += [f"| `{x['id']}` | {x['who']} | {x['before']} | {x['after']} |" for x in pr["changes"]]
        da = n.get("designed_after") or {}
        L += ["", f"The {len(da)} designed-after items now (ours / second):", "", "| item | ours | second |",
              "|---|---|---|"]
        L += [f"| `{iid}` | {v['ours']} | {v['second']} |" for iid, v in da.items()]
        L += [""]
    L += ["## Item counts (type | variant | operator)", "", "| type | variant | operator | items |", "|---|---|---|---|"]
    for k, v in n["item_counts"].items():
        t, var, op = k.split("|")
        L.append(f"| {TYPES[t]} | {var} | {op} | {v} |")
    na = objs["not_applicable"]
    L += ["", f"Not applicable (never skipped silently; `objects.json`): {len(na)} records, "
          f"{sum(x.get('missing', 1) for x in na)} objects or mutants not generated (e.g. no non-integer constant to "
          "round, fewer than 3 eligible places, slope forms kept to exact/short/rounded copies).", ""]
    L += ["## Agreement (TYPED run)", "", "Per object type x property (rows 'all' sum the type):", ""]
    L += table_md(n["agreement"])
    L += ["", "Per object type x operator (or variant for the unmutated items):", ""]
    L += table_md(n["agreement_by_operator"])
    L += ["", "'other' rows (TIMEOUT, ERROR, MALFORMED; never folded into UNKNOWN): " +
          (", ".join(f"{k}: {v}" for k, v in n["other_rows"].items()) or "none") + ".", ""]
    L += ["### One-sided rows (one checker decided, the other UNKNOWN or TIMEOUT)", ""]
    L += [f"* {x}" for x in ONE_SIDED_NOTES]
    L += ["", f"All {len(n['one_sided'])} rows with both reasons: `numbers.json` `one_sided`.", ""]
    L += ["### Keys (textbook verdicts of the exact objects)", "",
          "Exact and short items carry the hand-derived key; a rounded copy carries it only when it is VERIFIED "
          "(the exact object lies in the box). Counts: " + ", ".join(f"{k} {v}" for k, v in n["keys"].items()) +
          ".", "", "Key misses (a decided verdict against the key, or an exact/short item not decided as its key): "
          + (", ".join(f"`{m}`" for m in n["key_misses"]) or "**none**") + ".", ""]
    rv = n["raw_vs_typed"]
    L += ["## RAW vs TYPED (the typed_entry probe)", "",
          f"The second method was run again on the RAW text for the {rv['items_with_different_raw_input']} items "
          "whose raw input differs from the typed one (a short decimal, fewer than 6 significant digits, that "
          "typed_entry reads as exact and the second method reads as its half-ulp box); for every other item the "
          "two inputs are byte-identical. Our door gets the typed object in both runs.", "",
          f"Second-method verdicts that change: **{rv['verdict_changes']}**; not explained by a short decimal: "
          f"**{len(rv['unexpected'])}**" + (" (" + ", ".join(f"`{x}`" for x in rv['unexpected']) + ")"
                                            if rv['unexpected'] else "") + ".", ""]
    if rv["changes"]:
        L += ["| item | typed | raw | short decimals made exact | why (raw reason) |", "|---|---|---|---|---|"]
        for d in rv["changes"]:
            L.append(f"| `{d['id']}` | {d['typed']} | {d['raw']} | {d['short_decimals_made_exact']} | "
                     f"{d['reason_raw'][:140].replace('|', '/')} |")
        L.append("")
    nm = n["normalisation"]
    L += ["## Normalisation rows (slope form vs its phi twin)", "",
          f"{nm['rows']} slope items; same verdict as the phi twin on both checkers: {nm['same_on_both_checkers']}.",
          ""]
    if nm["differ"]:
        L += ["| slope item | ours (slope, twin) | second (slope, twin) |", "|---|---|---|"]
        for x in nm["differ"]:
            L.append(f"| `{x['slope']}` | {x['ours'][0]}, {x['ours'][1]} | {x['second'][0]}, {x['second'][1]} |")
        L.append("")
    rc = n["rechecks"]
    L += ["## Re-checks of our certificates", "",
          f"VERIFIED: {rc.get('VERIFIED recheck ok', 0)} of {rc.get('VERIFIED rechecked', 0)} pass the re-checker "
          f"again here; REFUTED: {rc.get('REFUTED recheck ok', 0)} of {rc.get('REFUTED rechecked', 0)}. UNKNOWN "
          f"because a certificate failed the door's internal re-check: "
          f"{rc.get('UNKNOWN after a failed internal re-check', 0)}.", ""]
    L += ["## KERNEL-REACH (our UNKNOWNs by reason)", "", "| type | reason | items |", "|---|---|---|"]
    for t, v in n["kernel_reach"].items():
        for c, k in v.items():
            L.append(f"| {TYPES[t]} | {c} | {k} |")
    L += ["", "Examples per reason: `numbers.json` `kernel_reach_examples`.", ""]
    L += ["## Time", "", "| checker | type | items | total s | median s | max s |", "|---|---|---|---|---|---|"]
    for k, v in n["wall"].items():
        who, t = k.split("|")
        L.append(f"| {who} | {TYPES[t]} | {v['n']} | {v['total']} | {v['median']} | {v['max']} |")
    L += ["", f"Timeouts ({meta['time_limit_seconds']} s, not retried): ours {len(n['timeouts']['ours'])}, second "
          f"{len(n['timeouts']['second'])}, second on RAW text {len(n['timeouts']['second_raw'])}. Errors / MALFORMED: "
          + ", ".join(f"{k} {len(v)}" for k, v in n["errors"].items()) + ".", ""]
    L += ["## SEEN (for round 2)", "",
          f"`make_seen.py`: {seen['n_seen_rows']} SEEN rows (every non-mutant object: exact, short and rounded "
          f"copies; the Runge-Kutta rows' format) in `SEEN_append.jsonl`, and both digests of all "
          f"{seen['n_objects']} objects (mutants included) in `seen_report.json`. False matches between different "
          "families: " + ", ".join(f"{d}: {len(v['false_matches'])}" for d, v in seen["false_matches"].items()) +
          ". Mutants whose typed object equals a non-mutant's: "
          f"{len(seen['mutants_typed_equal_to_a_non_mutant'])}.", "",
          "The rows are NOT yet appended to `benchmark/artifacts/SEEN.jsonl`: that file is pinned by sha256 in "
          "`benchmark/ARTIFACT_PREREG.md` section 9 and checked by `tests/test_artifact_prereg.py`, so the append "
          "(`make_seen.py --append`) has to go in one commit with a dated PIN line, which this worker may not write.",
          ""]
    (HERE / "RESULTS.md").write_text("\n".join(L))
    print(f"RESULTS.md, numbers.json: {n['results']} results, {len(n['disagreements'])} disagreements")


if __name__ == "__main__":
    import sys
    if len(sys.argv) == 3 and sys.argv[1] == "--diff-from":
        diff_from(sys.argv[2])
    main()
