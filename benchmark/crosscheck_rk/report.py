"""Generate benchmark/crosscheck_rk/RESULTS.md from items.jsonl, results_S{6,4,10}.jsonl and seen_report.json.

    uv run python benchmark/crosscheck_rk/report.py           # writes RESULTS.md and numbers.json
    uv run python benchmark/crosscheck_rk/report.py --diff-from OLD_results_S6.jsonl   # writes previous_run.json
The second form records, once, how the verdicts at S = 6 moved from an earlier results file (named by its sha256,
never by a commit): previous_run.json, shown on the page.
Every number on the page comes from `numbers()` (also written to numbers.json; tests/test_crosscheck_rk.py checks
that the page and numbers.json agree with a recomputation).
"""

from __future__ import annotations

import hashlib
import json
import statistics
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
V3 = ("VERIFIED", "REFUTED", "UNKNOWN")
DECIDED = ("VERIFIED", "REFUTED")


def load(name):
    p = HERE / name
    if not p.exists():
        return {}
    return {r["id"]: r for r in map(json.loads, p.read_text().splitlines()) if r}


def items():
    return [json.loads(x) for x in (HERE / "items.jsonl").read_text().splitlines()]


def _table(pairs):
    t = {o: {s: 0 for s in V3} for o in V3}
    for o, s in pairs:
        if o in V3 and s in V3:
            t[o][s] += 1
    return t


def _group(it):
    if it["form"] == "shu_osher":
        return f"shu_osher ({it['variant']})"
    return {"exact": "exact", "i": "(i) every entry decimal", "ii": "(ii) structural entries exact"}[it["variant"]]


def numbers():
    its = items()
    res = load("results_S6.jsonl")
    out = {"n_items": len(its), "n_run": sum(it["id"] in res for it in its)}
    rows = [(it, res[it["id"]]) for it in its if it["id"] in res]
    vo = lambda r: r["ours"]["verdict"]          # noqa: E731
    vs = lambda r: r["second"]["verdict"]        # noqa: E731
    in3 = [(it, r) for it, r in rows if vo(r) in V3 and vs(r) in V3]
    out["table_overall"] = _table((vo(r), vs(r)) for _, r in in3)
    groups = sorted({_group(it) for it, _ in rows})
    out["table_by_variant"] = {g: _table((vo(r), vs(r)) for it, r in in3 if _group(it) == g) for g in groups}
    ops = sorted({it["operator"] for it, _ in rows})
    out["table_by_operator"] = {o: _table((vo(r), vs(r)) for it, r in in3 if it["operator"] == o) for o in ops}
    out["outside_3x3"] = sorted(f"{vo(r)} / {vs(r)}" for _, r in rows if not (vo(r) in V3 and vs(r) in V3))
    out["outside_3x3_counts"] = dict(Counter(out["outside_3x3"]))
    out["kernel_reach"] = sorted(it["id"] for it, r in rows if vo(r) == "KERNEL-REACH")
    so = [(it, r) for it, r in rows if it["form"] == "shu_osher"]
    out["front_door_refusals"] = sorted(it["id"] for it, r in so if r.get("shu_osher_K", "").startswith("REFUSES"))
    out["front_door_accepts_decimals"] = sorted(it["id"] for it, r in so
                                                if r.get("shu_osher_K", "").startswith("accepts (reads"))
    out["n_shu_osher"] = len(so)
    out["disagreements"] = sorted(it["id"] for it, r in rows if vo(r) in DECIDED and vs(r) in DECIDED
                                  and vo(r) != vs(r))
    out["ours_decides_second_unknown"] = {v: sorted(it["id"] for it, r in in3 if vo(r) == v and vs(r) == "UNKNOWN")
                                          for v in DECIDED}
    out["second_decides_ours_unknown"] = {v: sorted(it["id"] for it, r in in3 if vs(r) == v and vo(r) == "UNKNOWN")
                                          for v in DECIDED}
    out["unkeyed_by_variant"] = {}
    for g in groups:
        gr = [(it, r) for it, r in rows if _group(it) == g and "order" in it["property"]]
        out["unkeyed_by_variant"][g] = {"order_items": len(gr), "second_unknown": sum(vs(r) == "UNKNOWN" for _, r in gr),
                                        "ours_decided_second_unknown":
                                            sum(vs(r) == "UNKNOWN" and vo(r) in DECIDED for _, r in gr)}
    out["zero_rule_items"] = sum(bool(r.get("zero_rule")) for _, r in rows)
    # keys
    keyed = [(it, r) for it, r in rows if r.get("key")]
    out["keyed"] = {"items": len(keyed),
                    "exact_items": sum(it["variant"] == "exact" for it, _ in keyed),
                    "exact_both_match": sum(it["variant"] == "exact" and vo(r) == r["key"] and vs(r) == r["key"]
                                            for it, r in keyed),
                    "ours": dict(Counter("match" if vo(r) == r["key"] else ("UNKNOWN" if vo(r) == "UNKNOWN" else "MISS")
                                         for _, r in keyed)),
                    "second": dict(Counter("match" if vs(r) == r["key"] else ("UNKNOWN" if vs(r) == "UNKNOWN"
                                                                               else "MISS") for _, r in keyed)),
                    "ours_unknown_on_key": sorted(it["id"] for it, r in keyed if vo(r) == "UNKNOWN"),
                    "second_unknown_on_key": sorted(it["id"] for it, r in keyed if vs(r) == "UNKNOWN")}
    # semantics
    sem = {}
    for who in ("ours", "second"):
        diff = [(it, r) for it, r in rows if r["semantics"][who]]
        flips = sorted(f"{it['id']}: typed {r[who]['verdict']}, raw {r[who + '_raw']['verdict']}" for it, r in diff
                       if r.get(who + "_raw") and r[who + "_raw"]["verdict"] != r[who]["verdict"])
        sem[who] = {"items_reading_differs": len(diff), "verdict_differs": len(flips), "flips": flips}
    out["semantics"] = sem
    # labels
    lab = Counter()
    for _, r in rows:
        lab[_label_class(r["label"])] += 1
    out["labels"] = dict(lab)
    out["labels_printed_method"] = sorted(it["id"] for it, r in rows if "printed method" in r["label"]
                                          or "the printed tableau has order" in r["label"])
    # the exact-witness step
    ver = [(it, r) for it, r in rows if vo(r) == "VERIFIED" and r["label"] != "VERIFIED (exact as written)"
           and "order" in it["property"]]
    ws = [r["ours"].get("witness_search") for _, r in rows if r["ours"].get("witness_search")]
    out["witness"] = {
        "box_verified_by": dict(Counter(r["ours"].get("method") or "?" for _, r in ver)),
        "search_ran": len(ws), "found": sum(w["found"] for w in ws),
        "bound": ws[0]["bound"] if ws else None, "bound_hit": sum(w["bound_hit"] for w in ws),
        "bound_hit_then_krawczyk_verified": sum(bool(r["ours"].get("witness_search")) and
                                                r["ours"]["witness_search"]["bound_hit"] and vo(r) == "VERIFIED"
                                                for _, r in rows),
        "bound_hit_then_unknown": sorted(it["id"] for it, r in rows if r["ours"].get("witness_search")
                                         and r["ours"]["witness_search"]["bound_hit"] and vo(r) == "UNKNOWN"),
        "points_when_found": dict(Counter(str(w["points_tried"]) for w in ws if w["found"]))}
    pr = HERE / "previous_run.json"
    out["previous_run"] = json.loads(pr.read_text()) if pr.exists() else None
    zb = HERE / "zero_boxes.json"
    if zb.exists():
        z = json.loads(zb.read_text())
        out["zero_boxes"] = {k: v for k, v in z.items() if k != "runs"}
        out["zero_boxes"]["rerun_verdicts"] = dict(Counter(f"ours {x['ours_typed']}->{x['ours']}, second "
                                                           f"{x['second_typed']}->{x['second']}"
                                                           for x in z["runs"].values()))
    else:
        out["zero_boxes"] = None
    # covers
    out["cover_rechecks"] = {it["id"]: r["cover_recheck"] for it, r in rows if r.get("cover_recheck")}
    cr = HERE / "covers_raw.json"
    out["cover_rechecks_raw"] = json.loads(cr.read_text()) if cr.exists() else {}
    # timing
    out["seconds"] = {}
    for who in ("ours", "second"):
        ts = [r[who]["seconds"] for _, r in rows]
        out["seconds"][who] = {"median": round(statistics.median(ts), 3) if ts else None,
                               "max": round(max(ts), 1) if ts else None, "total": round(sum(ts), 1)}
    # sensitivity
    out["sensitivity"] = {}
    for S in (4, 10):
        rs = load(f"results_S{S}.jsonl")
        if not rs:
            continue
        both = [(it, res[it["id"]], rs[it["id"]]) for it in its if it["id"] in rs and it["id"] in res]
        out["sensitivity"][str(S)] = {
            "items": len(both), "typed_input_changed": sum(not r2.get("reused_from_S6") for _, _, r2 in both),
            "ours_flips": sum(vo(r1) != vo(r2) for _, r1, r2 in both),
            "second_flips": sum(vs(r1) != vs(r2) for _, r1, r2 in both),
            "disagreements": sorted(it["id"] for it, _, r2 in both if vo(r2) in DECIDED and vs(r2) in DECIDED
                                    and vo(r2) != vs(r2)),
            "flip_kinds": dict(Counter(f"ours {vo(r1)}->{vo(r2)}" for _, r1, r2 in both if vo(r1) != vo(r2))
                               + Counter(f"second {vs(r1)}->{vs(r2)}" for _, r1, r2 in both if vs(r1) != vs(r2)))}
    meta = json.loads((HERE / "tableaux.json").read_text())
    out["not_applicable"] = sum(x.get("missing", 1) for x in meta["not_applicable"])
    out["typed_entry_sha256"] = hashlib.sha256((ROOT / "physverify" / "typed_entry.py").read_bytes()).hexdigest()
    out["seen"] = json.loads((HERE / "seen_report.json").read_text()) if (HERE / "seen_report.json").exists() else None
    out["stops"] = sorted(p.name for p in HERE.glob("STOP_S*.json"))
    return out


def _label_class(l):
    """A label with its per-item part (witness, widths) folded, for the count table."""
    if l.startswith("VERIFIED: a method in the box has order"):
        if "(witness: a unique exact root" in l:
            return "VERIFIED: a method in the box has order p (witness: a Krawczyk sub-box, per item)"
        if "(witness: the certificate's 'fixed'" in l:
            return "VERIFIED: a method in the box has order p (witness: fixed values, per item)"
        return "VERIFIED: a method in the box has order p (witness: an exact rational point, per item)"
    if l.startswith("REFUTED for every method in the box"):
        return "REFUTED for every method in the box (box per entry: width classes, per item)"
    return l


def diff_from(old_path):
    """previous_run.json: verdict moves at S = 6 between an earlier results file and the current one."""
    old_bytes = Path(old_path).read_bytes()
    old = {r["id"]: r for r in map(json.loads, old_bytes.decode().splitlines()) if r}
    new = load("results_S6.jsonl")
    ch = []
    for iid in sorted(set(old) & set(new)):
        for who in ("ours", "second"):
            a, b = old[iid][who]["verdict"], new[iid][who]["verdict"]
            if a != b:
                ch.append({"id": iid, "who": who, "before": a, "after": b})
    one_sided = sorted(iid for iid, r in old.items() if r["second"]["verdict"] in DECIDED
                       and r["ours"]["verdict"] == "UNKNOWN")
    out = {"previous_sha256": hashlib.sha256(old_bytes).hexdigest(), "items_compared": len(set(old) & set(new)),
           "changes": ch, "kinds": dict(Counter(f"{c['who']} {c['before']}->{c['after']}" for c in ch)),
           "decided_flips": [c for c in ch if c["before"] in DECIDED and c["after"] in DECIDED],
           "previous_second_decides_ours_unknown": {iid: {"before": "UNKNOWN", "after": new[iid]["ours"]["verdict"]}
                                                    for iid in one_sided}}
    (HERE / "previous_run.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "changes"}, indent=1))


def _md_table(t):
    lines = ["| ours \\ second | VERIFIED | REFUTED | UNKNOWN |", "|---|---|---|---|"]
    for o in V3:
        lines.append(f"| {o} | " + " | ".join(str(t[o][s]) for s in V3) + " |")
    return lines


def _diag(t):
    return sum(t[v][v] for v in V3), sum(t[o][s] for o in V3 for s in V3)


def render(n):
    its = {it["id"]: it for it in items()}
    res = load("results_S6.jsonl")
    L = ["# Cross-check: box kernel vs second method on one shared tableau set", "",
         "**DEVELOPMENT, NOT A RESULT.** A measurement before the prereg freeze. Generated by "
         "`benchmark/crosscheck_rk/report.py`; do not edit by hand.", "",
         "Checkers: ours = `physverify/rk_box.py` (orders; certificates re-checked by `rk_box_recheck.py`), plus "
         "`physverify/schemes/ssp.py` `coefficient` for SSP claims on all-exact Shu-Osher input. Second method = "
         "`secondmethod/secondmethod_rk.py`, run as a subprocess on a JSON file (wall time includes the interpreter "
         "start, ~0.15 s). Both get the typed input of the agreed reading rule (below). Items: "
         f"`items.jsonl` ({n['n_items']} items, seed in `make_items.py`; committed before the run). "
         f"Run: {n['n_run']} of {n['n_items']}.", "",
         "## The reading rule", "",
         "`physverify/typed_entry.py` (decimal with fewer than S = 6 significant digits: the exact written decimal; "
         "S or more: the half-ulp box; integers and fractions exact). sha256 of the file:", "",
         f"    {n['typed_entry_sha256']}", "",
         "Decisions beyond the agreed text (each tested in `tests/test_typed_entry.py`): surrounding whitespace "
         "stripped; one leading + or - allowed (not a significant digit); a decimal whose digits are all zero has 0 "
         "significant digits, so it is an exact 0; refused with ValueError: exponents, a bare point ('.5', '5.'), "
         "zero / signed / decimal denominators, decimal numerators, double signs, underscores, non-ASCII digits, "
         "inf/nan, hex, empty text; a non-str entry (float, int, Fraction) raises TypeError.", "",
         "How the typed form reaches the kernels: an exact entry as \"p/q\"; a box as the written decimal itself. "
         "For a decimal with d places both kernels read [v - 5*10^-(d+1), v + 5*10^-(d+1)], which is exactly "
         "typed_entry's box (asserted for every entry against each kernel's own parser). Neither kernel has another "
         "interval input, and none was needed: the typed form only changes WHICH decimals are boxes.", "",
         "## Stop rule", ""]
    if n["disagreements"] or n["stops"]:
        L += [f"**STOPPED.** Disagreements where both decide: {n['disagreements']}; stop files: {n['stops']}.", ""]
    else:
        miss = n["keyed"]["ours"].get("MISS", 0) + n["keyed"]["second"].get("MISS", 0)
        covers = list(n["cover_rechecks"].values()) + list(n["cover_rechecks_raw"].values())
        L += [f"Disagreements where both checkers decide: **{len(n['disagreements'])}** (the run was not stopped). "
              f"Key misses (a decided verdict against a known key, or an exact item not decided as its key): {miss}. "
              f"Cover certificates of the second method confirmed by our re-check: "
              f"{sum(c['ok'] for c in covers)} of {len(covers)}.", ""]
    d, tot = _diag(n["table_overall"])
    L += ["## Agreement (S = 6)", "",
          f"Items with both verdicts in VERIFIED/REFUTED/UNKNOWN: {tot}; same verdict: {d}.", ""]
    L += _md_table(n["table_overall"])
    L += ["", "Rows outside the 3x3 (never folded into UNKNOWN):", "",
          "| ours / second | items |", "|---|---|"]
    for k, v in sorted(n["outside_3x3_counts"].items()):
        L.append(f"| {k} | {v} |")
    L += [f"| front-door refusals: `ssp.shu_osher_K` refuses the raw Shu-Osher text (own column of every Shu-Osher "
          f"item; the order verdicts above still come from rk_box) | {len(n['front_door_refusals'])} of "
          f"{n['n_shu_osher']} Shu-Osher items |",
          f"| KERNEL-REACH: SSP coefficient of a printed (box) Shu-Osher table: rk_box decides orders only, "
          f"ssp.coefficient needs shu_osher_K (points); the second method says 'ssp on box not implemented'. "
          f"LP-dual certificate planned after the freeze | {len(n['kernel_reach'])} |", ""]
    L += ["### Per variant", ""]
    for g, t in n["table_by_variant"].items():
        d, tot = _diag(t)
        L += [f"**{g}** ({tot} items, {d} same)", ""] + _md_table(t) + [""]
    L += ["### Per operator", ""]
    for g, t in n["table_by_operator"].items():
        d, tot = _diag(t)
        L += [f"**{g}** ({tot} items, {d} same)", ""] + _md_table(t) + [""]
    L += ["## One-sided decisions", "",
          "These are not agreement. A VERIFIED of ours where the second method says UNKNOWN has NO independent key.",
          "", "| | VERIFIED | REFUTED |", "|---|---|---|",
          f"| ours decides, second UNKNOWN | {len(n['ours_decides_second_unknown']['VERIFIED'])} | "
          f"{len(n['ours_decides_second_unknown']['REFUTED'])} |",
          f"| second decides, ours UNKNOWN | {len(n['second_decides_ours_unknown']['VERIFIED'])} | "
          f"{len(n['second_decides_ours_unknown']['REFUTED'])} |", ""]
    for title, dd in (("ours decides, second UNKNOWN", n["ours_decides_second_unknown"]),
                      ("second decides, ours UNKNOWN", n["second_decides_ours_unknown"])):
        for v in DECIDED:
            if dd[v]:
                L.append(f"* {title}, {v}: " + ", ".join(f"`{x}`" for x in dd[v][:40])
                         + (f" ... ({len(dd[v])} in all)" if len(dd[v]) > 40 else ""))
    L += ["", "## Unkeyed share (order items where the second method says UNKNOWN)", "",
          "| variant | order items | second UNKNOWN | of which ours decides (no independent key) |", "|---|---|---|---|"]
    for g, u in n["unkeyed_by_variant"].items():
        L.append(f"| {g} | {u['order_items']} | {u['second_unknown']} | {u['ours_decided_second_unknown']} |")
    L += ["", "Keyed items over-represent fully decimal tableaux: when short or structural entries are exact, the "
          "box has fewer free entries than conditions and the second method's Miranda step (and our Krawczyk step) "
          "cannot start, so those items fall to UNKNOWN unless an exact rational witness is found (both checkers "
          "now try the simplest rationals of the box first; here: "
          "variant (i) " + str(n["unkeyed_by_variant"].get("(i) every entry decimal", {}).get("second_unknown"))
          + " unkeyed, variant (ii) " + str(n["unkeyed_by_variant"].get("(ii) structural entries exact", {})
                                            .get("second_unknown")) + " unkeyed).", "",
          f"Items whose raw text uses the second method's structural rule ('0.000 on/above the diagonal = exact "
          f"zero'): {n['zero_rule_items']} (all of variant (i)). The typed input writes those zeros as \"0/1\", so the "
          "rule is not exercised in the counted runs; our kernel applies the same rule to the raw text.", "",
          "## Known truth", "",
          f"Items with a key: {n['keyed']['items']} (exact tableaux: key = the known order; rounded copies: VERIFIED "
          "when p <= the known order and the exact method lies in the typed box, REFUTED when p exceeds the "
          "stage-count barrier; mutants and SSPRK(5,4): no key).", "",
          f"* exact items: {n['keyed']['exact_items']}, both checkers match the key on "
          f"{n['keyed']['exact_both_match']}.",
          f"* ours on keyed items: {n['keyed']['ours']}; second: {n['keyed']['second']}.",
          "* UNKNOWN on a keyed item (not a miss, but reach): ours " + str(len(n["keyed"]["ours_unknown_on_key"]))
          + ", second " + str(len(n["keyed"]["second_unknown_on_key"])) + ".", ""]
    if n["keyed"]["ours_unknown_on_key"]:
        L.append("  ours UNKNOWN on: " + ", ".join(f"`{x}`" for x in n["keyed"]["ours_unknown_on_key"][:30]))
    if n["keyed"]["second_unknown_on_key"]:
        L.append("  second UNKNOWN on: " + ", ".join(f"`{x}`" for x in n["keyed"]["second_unknown_on_key"][:30]))
    L += ["", "## SEMANTICS rows (each kernel's own reading of the raw text vs typed_entry)", "",
          "| kernel | items where its raw reading differs from typed_entry | of those, verdict on raw text differs |",
          "|---|---|---|"]
    for who in ("ours", "second"):
        s = n["semantics"][who]
        L.append(f"| {who} | {s['items_reading_differs']} | {s['verdict_differs']} |")
    L.append("")
    for who in ("ours", "second"):
        for f in n["semantics"][who]["flips"][:60]:
            L.append(f"* {who}: {f}")
    L += ["", "The difference is always the same kind: both kernels read every decimal literal as a box, so a short "
          "decimal (\"0.75\", \"1.0\", \"0.0\", \"0.000000\" below the diagonal) is a box for them and a point under "
          "the agreed rule. These raw-text verdicts are reported only here; they are not counted above.", "",
          "## Shu-Osher items", "",
          "| item | ours (typed) | s | second (typed) | s | shu_osher_K on raw text | ours raw | second raw | label |",
          "|---|---|---|---|---|---|---|---|---|"]
    for iid, it in its.items():
        if it["form"] != "shu_osher" or iid not in res:
            continue
        r = res[iid]
        L.append(f"| `{iid}` | {r['ours']['verdict']} | {r['ours']['seconds']} | {r['second']['verdict']} | "
                 f"{r['second']['seconds']} | {r.get('shu_osher_K', '')[:70]} | "
                 f"{(r.get('ours_raw') or {}).get('verdict', '-')} | {(r.get('second_raw') or {}).get('verdict', '-')} "
                 f"| {r['label']} |")
    L += ["", "Notes (read from the rows above and their reasons):", "",
          "* The printed SSPRK(5,4) row sum (alpha row 5 sums to 1 + 1e-15): only `ssp.shu_osher_K` refuses it. "
          "rk_box treats sum_k alpha[5][k] = 1 as a box condition (the box contains row sums equal to 1), and so "
          "does the second method (its consistency rows); neither refuses the printed table. Order 4 stays UNKNOWN "
          "in ours (the linearized shift of 1.351 half-widths, as in benchmark/ssp54_source_check.md); the second "
          "method gives UNKNOWN or TIMEOUT there.",
          "* The second method's Newton step on SSPRK(5,4) reports 'J W J^T singular': its system keeps the "
          "consistency row 1 (alpha[1][0] = 1 exactly, a condition with no box variable and a zero Jacobian row), "
          "which makes J W J^T singular whatever the point. This is our reading of its code, not a fix; rk_box drops "
          "conditions without a box variable after checking them exactly.",
          "* The required item `so/ssprk33_d12w_typo/p3` (beta typo, integers written '1.0'/'0.0') is REFUTED by "
          "both checkers on the typed input: '1.0', '0.0', '0.75', '0.25' are short and exact, so the order-1 "
          "condition sum b = 1 already fails over the box. On the raw text (wide '1.0' boxes) both kernels say "
          "VERIFIED, as the second method's self-test documents.",
          "* Under the typed rule short entries become exact, which can leave fewer box entries than conditions: "
          "no square system for Krawczyk. Our exact-witness step (rk_box, run before Krawczyk: the simplest "
          "rationals of each entry's box, then its written decimal, every condition evaluated exactly) covers "
          "those items when a simple rational point of the box has the order; see 'The exact-witness step' below.",
          ""]
    L += ["Reasons of the UNKNOWNs and refusals on these items:", ""]
    for iid, it in its.items():
        if it["form"] == "shu_osher" and iid in res:
            r = res[iid]
            for who in ("ours", "second"):
                if r[who]["verdict"] not in DECIDED:
                    L.append(f"* `{iid}` {who}: {r[who]['reason'][:220]}")
            if r.get("shu_osher_K", "").startswith("REFUSES"):
                L.append(f"* `{iid}` shu_osher_K: {r['shu_osher_K'][:200]}")
    L += ["", "### Cover certificates of the second method, re-checked with our code", "",
          "For each second-method REFUTED by a cover of the box (`try_refute_cover`): the pieces must tile B (each "
          "inside B, interiors pairwise disjoint, total volume = volume of B) and, on each piece, the named "
          "condition, rebuilt as rk_box's expanded polynomial and enclosed with rk_box's interval code (natural "
          "form, then mean-value form, then bisection of the piece if needed), must exclude its required value.", "",
          "| item | pieces | tile B | excluded on pieces | our extra bisections | confirmed |", "|---|---|---|---|---|---|"]
    for iid, c in n["cover_rechecks"].items():
        L.append(f"| `{iid}` | {c['pieces']} | {c['tile_B']} | {c['excluded_on_pieces']} | {c['our_bisections']} | "
                 f"{c['ok']} |")
    if not n["cover_rechecks"]:
        L.append("| (none: on the typed input every second-method REFUTED came from a single condition over B) "
                 "| | | | | |")
    L += ["", "On the RAW text (SEMANTICS runs; `run.py --covers`, covers_raw.json):", "",
          "| item | pieces | tile B | excluded on pieces | our extra bisections | confirmed |", "|---|---|---|---|---|---|"]
    for iid, c in n["cover_rechecks_raw"].items():
        L.append(f"| `{iid}` (raw) | {c['pieces']} | {c['tile_B']} | {c['excluded_on_pieces']} | "
                 f"{c['our_bisections']} | {c['ok']} |")
    w = n["witness"]
    L += ["", "## The exact-witness step (rk_box)", "",
          f"Before Krawczyk, rk_box tries candidate points of the box: per box entry the "
          f"MAX_WITNESS_CANDIDATES = 3 rationals of its box with the smallest denominators, then its written decimal; "
          f"points in order of increasing rank sum, at most MAX_WITNESS_POINTS = {w['bound']}; every condition is "
          "evaluated exactly at each point, and a witness is re-checked by `rk_box_recheck.py` (in its box, every "
          "condition exactly 0) before the verdict.", "",
          "| | items |", "|---|---|",
          f"| the step ran (a box, no condition excluded) | {w['search_ran']} |",
          f"| a witness found | {w['found']} |",
          f"| the bound of {w['bound']} points reached without a witness | {w['bound_hit']} |",
          f"| ... of which Krawczyk then VERIFIED | {w['bound_hit_then_krawczyk_verified']} |",
          f"| ... of which UNKNOWN | {len(w['bound_hit_then_unknown'])} |", "",
          "Our box VERIFIEDs by certificate kind: " + ", ".join(f"{k}: {v}" for k, v in
                                                                sorted(w["box_verified_by"].items()))
          + ". Points tried when a witness was found: " + ", ".join(f"{k} point(s): {v} items" for k, v in
                                                                    sorted(w["points_when_found"].items())) + "."]
    if w["bound_hit_then_unknown"]:
        L.append("UNKNOWN after the bound: " + ", ".join(f"`{x}`" for x in w["bound_hit_then_unknown"]) + ".")
    pr = n["previous_run"]
    if pr:
        L += ["", "### Verdicts moved from the run before this step", "",
              f"Compared with the earlier results_S6.jsonl (sha256 `{pr['previous_sha256']}`), "
              f"{pr['items_compared']} items: " + (", ".join(f"{k}: {v}" for k, v in sorted(pr["kinds"].items()))
                                                    or "no verdict moved") + ". VERIFIED <-> REFUTED moves: "
              + str(len(pr["decided_flips"])) + ".", "",
              "| item (second decided, ours UNKNOWN before) | ours before | ours now |", "|---|---|---|"]
        for iid, x in sorted(pr["previous_second_decides_ours_unknown"].items()):
            L.append(f"| `{iid}` | {x['before']} | {x['after']} |")
    z = n["zero_boxes"]
    if z:
        L += ["", "## All-zero decimals with S or more places", "",
              f"typed_entry reads a decimal whose digits are all zero (e.g. '0.000000000000000') as an exact 0 at any "
              f"length (0 significant digits). At S = {z['S']}:", "",
              "| all-zero entries with >= S places | on/above the diagonal (structural, exact in both kernels) | "
              "elsewhere (re-run as half-ulp boxes) | items containing any | items re-run | verdicts that change |",
              "|---|---|---|---|---|---|",
              f"| {z['entries']} | {z['entries_structural']} | {z['entries_boxed']} | {z['items_with_any']} | "
              f"{len(z['items_rerun'])} | {len(z['changed'])} |", "",
              "Re-run (`run.py --zero-boxes`, zero_boxes.json): each such entry off the structural zeros given as its "
              "written text, i.e. the box [-h, h], the rest typed as before; both kernels. Verdict pairs, typed -> "
              "zeros boxed: " + "; ".join(f"{k}: {v}" for k, v in sorted(z["rerun_verdicts"].items())) + "."]
        if z["changed"]:
            L += [""] + [f"* {c}" for c in z["changed"]]
        else:
            L += ["", "No verdict depends on reading these zeros exactly."]
        L += ["", "Items re-run: " + ", ".join(f"`{x}`" for x in z["items_rerun"][:30])
              + (f" ... ({len(z['items_rerun'])} in all, listed in zero_boxes.json)" if len(z["items_rerun"]) > 30
                 else "")]
    L += ["", "## Labels of the agreed rule (from our verdict on the typed input)", "",
          "Agreed labels (2026-12-02): 'VERIFIED (exact as written)'; for a box, rk_box's own sentence 'VERIFIED: a "
          "method in the box has order p (witness: ...)', which names the witness (an exact rational point, printed "
          "when it has at most 8 box entries, else a pointer to the certificate; or the Krawczyk sub-box) and never "
          "speaks of the printed method; 'REFUTED as written; box at k digits: VERDICT' (every entry short and the "
          "exact check refutes; k = the fewest written places, VERDICT = our kernel on the raw half-ulp boxes); "
          "'REFUTED for every method in the box (box per entry: +-5e-16 on A[2][1], b[1]; ...; every other entry "
          "exact)', the half-width of every box entry by width class, never one +-h for all. Ours, not in the agreed "
          "list: 'REFUTED (exact as written)' (an all-integer/fraction input). Full labels per item in "
          "results_S6.jsonl; below, the per-item part is folded.", "",
          f"Labels that speak of the printed method having the order: {len(n['labels_printed_method'])}.", "",
          "| label | items |", "|---|---|"]
    for k, v in sorted(n["labels"].items()):
        L.append(f"| {k} | {v} |")
    L += ["", "## Sensitivity: S = 4 and S = 10 (reported, not used)", "",
          "Items whose typed input is the same as at S = 6 are not re-run (same input, same deterministic kernels); "
          "the rest are run again.", "",
          "| S | items | typed input changed | ours flips | second flips | disagreements (both decide) |",
          "|---|---|---|---|---|---|"]
    for S, s in n["sensitivity"].items():
        L.append(f"| {S} | {s['items']} | {s['typed_input_changed']} | {s['ours_flips']} | {s['second_flips']} | "
                 f"{len(s['disagreements'])} |")
    for S, s in n["sensitivity"].items():
        if s["flip_kinds"]:
            L.append(f"* S = {S}: " + ", ".join(f"{k}: {v}" for k, v in sorted(s["flip_kinds"].items())))
        if s["disagreements"]:
            L.append(f"* S = {S} DISAGREEMENTS: {s['disagreements']}")
    L += ["", "## Wall time (seconds per item, S = 6, typed input)", "",
          "| checker | median | max | total |", "|---|---|---|---|"]
    for who, s in n["seconds"].items():
        L.append(f"| {who} | {s['median']} | {s['max']} | {s['total']} |")
    L += ["", f"Not-applicable mutants and items (counted, not skipped): {n['not_applicable']} "
          "(details in tableaux.json: tableaux with fewer than 3 eligible decimal entries for an operator; Gill and "
          "the sqrt(2) method have no exact item). SSPRK(5,4) has no exact Butcher definition here and is in the set "
          "only as its two Shu-Osher printings.", ""]
    s = n["seen"]
    if s:
        L += ["## Seen list", "",
              f"`benchmark/artifacts/SEEN.jsonl`: {s['n_tableaux']} tableaux (normalized Butcher form, enclosures, "
              "canonical stage order, sha256), written by `make_seen.py`; matching in `tools/seen_match.py` "
              "(enclosures intersect, entry by entry; every decimal read as its half-ulp box, a superset of the "
              "typed_entry reading, so the matching errs toward 'seen').", "",
              "| digits | copies | pairs of different methods | false matches |", "|---|---|---|---|"]
        for d in ("6", "10", "15"):
            f = s["false_matches"][d]
            L.append(f"| {d} | {f['copies']} | {f['pairs_of_different_methods']} | {len(f['false_matches'])} |")
        L.append(f"| whole list | {s['false_matches']['all']['copies']} | | "
                 f"{len(s['false_matches']['all']['false_matches'])} |")
        L += ["", "Copies of one method at different digit counts (and its exact original) match each other:", ""]
        for fam, c in s["copies_match"].items():
            miss = c["non_matching_pairs"]
            L.append(f"* {fam}: {c['copies']} copies, {c['pairs'] - len(miss)} of {c['pairs']} pairs match"
                     + (f"; NOT matching: {miss}" if miss else ""))
        L += ["", "SSPRK(5,4): the 15-digit printed and stored tables do not match NodePy's 30-digit method or its "
              "correct 15-place rounding (the printed entries are off by up to ~20 half-units of the last place; "
              "benchmark/ssp54_source_check.md). So a correct rounding of the optimal method would NOT be set aside as "
              "seen given only the printed table; the seen list therefore carries both.", ""]
    return "\n".join(L) + "\n"


def main():
    import sys
    if len(sys.argv) == 3 and sys.argv[1] == "--diff-from":
        diff_from(sys.argv[2])
        return
    n = numbers()
    (HERE / "numbers.json").write_text(json.dumps(n, indent=1, sort_keys=True) + "\n")
    (HERE / "RESULTS.md").write_text(render(n))
    print("RESULTS.md written;", n["n_run"], "of", n["n_items"], "items")


if __name__ == "__main__":
    main()
