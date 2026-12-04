"""Route (b), round 2 runner: adapter outputs (exec_r2/out/*.json) + v2 adjudicated records -> which of the 74 type-T
artifacts route (b) types, their COMPUTED verdicts, and the report beside route (a). benchmark/ARTIFACT_PREREG.md
section 12: 2026-12-04 DESIGN round 2 (b) EXECUTION, TABLE KIND, STAGE TIMES, CANDIDATE DEFECTS, and the
2026-12-04 AMENDMENT route (b). This docstring is the rule text. Written blind to every round-2 record: it was
tested on synthetic records only (tests/test_exec_r2_runner.py), and it is to be run only after the PIN line that
names its sha256.

    uv run python benchmark/artifact_harvest/exec_r2/run_route_b.py --dest DIR

INPUTS (defaults relative to benchmark/artifact_harvest/): exec_r2/out/*.json (adapter outputs), exec_r2/manifest.json,
extracted_v2/<chunk>/adjudicated.json, round1/loader_S6.jsonl (the 74, round-1 causes), round2_text/loader_v2.jsonl
(the v2 BLIND loader's rows: causes and route (a)'s typed rows).

MATCHING. Per chunk, the round-1 type-T artifacts are matched to the v2 adjudicated artifacts (every artifact of the
chunk's adjudicated.json) by extraction_agreement.mechanical_matching (pinned, imported: same file, overlapping lines,
one to one). The v2 loader row of an artifact is the loader_v2.jsonl row of its matched v2 artifact (chunk and id).
Route (a)'s typed set: the 74 whose matched v2 loader row is 'typed' (as run_round2_text.py counts them).

QUALIFYING (AMENDMENT (4)). An artifact qualifies iff, for the round-1 loader (loader_S6 row) OR the v2 blind loader
(the matched v2 loader row), `all_causes` is non-empty and EVERY cause in it is LEXICAL. The class table is LEXICAL /
NOT_LEXICAL below, equal to the AMENDMENT line's enumeration (a test parses the line and asserts it), plus the
standing rulings of that line written as exact names (EXTRA_*). A cause name in neither class STOPS the run
(UnknownCause), as the line says.

ACCEPTANCE (DESIGN (b), AMENDMENT (5)). Route (b) types an artifact iff ALL of:
  1. manifest status ACCEPTING and adapter output status ACCEPTING with positions_from 'code';
  2. it qualifies (above);
  3. a v2 adjudicated artifact is matched, holds no position twice, and EVERY one of its positions is reproduced;
  4. no extra non-c coefficient: no nonzero executed non-c coefficient at a position the v2 record does not hold,
     and the adapter's `unmapped` is empty.
Positions compared: if the record's form equals the adapter's form, the adapter's `positions` (and `c`); if the
record is in Butcher form and the adapter read Shu-Osher, the adapter's `butcher` reading; otherwise nothing is
comparable and the artifact is not typed. A non-c position the adapter does not list has executed value 0 (the probe
drops zero coefficients); a c position the adapter does not list is not reproduced.
ADJUDICATED VALUE of an entry: not comparable if `computed` or `outside`; else the product of its `factors` if any
("1" is 1, "/N" divides by N, any other factor is a literal), else its `text` ("1" with `implicit_unit` set is 1),
divided by `divisor.text` if a divisor is set. Each literal is read by physverify/typed_entry_v2.typed_literal (lang
from the cited file, loader_v2.parser_lang) as its exact rational; a literal it refuses makes the position not
comparable (so not reproduced).
EQUALITY (the pinned rule): an executed value of kind 'exact' (the code computed it exactly) must equal the
adjudicated rational exactly; an executed double must equal the nearest double of the adjudicated rational.

VERDICTS (TABLE KIND COMPUTED, STAGE TIMES). For every artifact route (b) types, the adapter's Butcher reading is the
item: A (s x s), b, and c where the adapter observed it (time argument of each right-hand-side call, or a
constructor's stored c). Each entry is a physverify/rk_round2 Entry of kind COMPUTED: an exact executed value with
radius 0; a double with rk_round2.computed's default radius ulp/2 (stated in each verdict; it assumes one correctly
rounded operation, which the adapter does not check). run_round2_text.verdicts_of (pinned, imported) gives the per-p
verdicts p = 1..5, stage_times and nonautonomous_order; run_round2_text.negatives (pinned) lists CANDIDATE defects
by the same rule as route (a) (p = 1, or NOT-CERTIFIED with inconsistent observed c where the autonomous verdict at
the same p is certified); none is called a defect.

REPORT (DEST/report.md, DEST/summary.json, DEST/route_b.jsonl, DEST/verdicts.jsonl): typed by (a), by (b), by either
(union of ids), per repository and in total, beside round 1's 3; seen_by_spike artifacts counted apart; the
qualifying table (round-1 / v2 causes and their classes); every non-typed ACCEPTING artifact with its reason;
candidates. The PRE-STATED INTERPRETATION was triggered by the AMENDMENT line before (b) ran; the report restates it
with the union count and the 35-not-executable-on-this-VM caveat.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
AH = HERE.parent
ROOT = AH.parent.parent
for _p in (str(ROOT), str(AH)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import extraction_agreement as EA                         # noqa: E402
import loader_v2 as L2                                    # noqa: E402
import run_round2_text as RT                              # noqa: E402
from physverify import rk_round2 as RR                    # noqa: E402
from physverify import typed_entry_v2 as TV               # noqa: E402

# ---------------------------------------------------------------- cause classes (AMENDMENT route (b) (4))

LEXICAL = frozenset({
    "G10 '/'", "G10 other", "G11 RHS subscript", "G11 other", "G13 name bound more than once",
    "G13 name not resolved in the file", "G2 verbatim", "G3 bare unit", "G8 incomplete", "arithmetic or other form",
    "computed", "divisor_refused", "factor hidden in name", "factor hidden in name: stage vector",
    "implicit_unit_refused", "literal inside call", "occurrence reused", "outside the given files",
    "quotient (box operand, zero or signed denominator)", "sign lost", "typed_entry refused the literal form: other",
    "typed_entry refused the literal form: trailing dot",
})
NOT_LEXICAL = frozenset({"G1 invented off-schema field", "G1 schema other"})
# standing rulings of the same line, for names that do not occur in the two loader files
EXTRA_LEXICAL = frozenset({
    "factor_source_refused", "scope_refused", "time_arg_refused", "step_coverage_unparsed", "step_term_unclaimed",
    "step_operand_mismatch", "computed via shared default",
})
EXTRA_NOT_LEXICAL = frozenset({"schema_unknown_field", "shu_osher_alpha_sum", "not_type_T", "no v2 artifact",
                               "mapping 'other'", "out-of-shape nonzero"})
# "every G1 variant" is not lexical; "typed_entry_v2 reasons" and "typed_entry literal-form refusals" are lexical
PREFIX_NOT_LEXICAL = ("G1 ",)
PREFIX_LEXICAL = ("typed_entry_v2: ", "typed_entry refused the literal form: ")
LEX, NOT_LEX = "lexical", "not lexical"


class UnknownCause(Exception):
    """A cause name the AMENDMENT line does not classify: route (b) stops."""


def classify(cause: str) -> str:
    if cause in LEXICAL or cause in EXTRA_LEXICAL:
        return LEX
    if cause in NOT_LEXICAL or cause in EXTRA_NOT_LEXICAL or cause.startswith(PREFIX_NOT_LEXICAL):
        return NOT_LEX
    if cause.startswith(PREFIX_LEXICAL):
        return LEX
    raise UnknownCause(f"cause {cause!r} is not classified by the AMENDMENT route (b) line: STOP")


def lexical_only(row: dict | None) -> bool:
    """True iff the loader row refuses and every cause in its all_causes is lexical (raises on an unknown cause)."""
    if row is None:
        return False
    causes = row.get("all_causes") or []
    classes = [classify(c) for c in causes]
    return bool(causes) and all(k == LEX for k in classes)


# ---------------------------------------------------------------- values and equality

class NotComparable(Exception):
    pass


def literal(text: str, lang) -> Fraction:
    try:
        return TV.typed_literal(str(text), lang).value
    except TV.Refused as x:
        raise NotComparable(f"literal {text!r}: {x.reason}") from x


def adjudicated_value(e: dict) -> Fraction:
    if e.get("computed") or e.get("outside"):
        raise NotComparable("computed or outside")
    lang = L2.parser_lang(e.get("file") or "")
    factors = e.get("factors")
    if factors:
        v = Fraction(1)
        for f in factors:
            f = str(f).strip()
            if f == "1":
                continue
            if f.startswith("/"):
                d = literal(f[1:], lang)
                if d == 0:
                    raise NotComparable("division by 0")
                v /= d
            else:
                v *= literal(f, lang)
    elif str(e.get("text", "")).strip() == "1" and e.get("implicit_unit"):
        v = Fraction(1)
    else:
        v = literal(e.get("text", ""), lang)
    d = e.get("divisor")
    if d:
        dv = literal(d.get("text", ""), L2.parser_lang(d.get("file") or e.get("file") or ""))
        if dv == 0:
            raise NotComparable("divisor 0")
        v /= dv
    return v


def executed_value(x: dict) -> Fraction:
    return Fraction(x["value"])


def equal(executed: dict, adjudicated: Fraction) -> bool:
    v = executed_value(executed)
    if executed["kind"] == "exact":
        return v == adjudicated
    if executed["kind"] != "double":
        raise ValueError(f"executed kind {executed['kind']!r}")
    return v == Fraction(float(adjudicated))


def compare(record_art: dict, out_art: dict) -> dict:
    """Position-by-position comparison of one adjudicated artifact with one adapter output (no verdict)."""
    res = {"reproduced": False, "positions": 0, "mismatch": [], "not_comparable": [], "missing_c": [],
           "extra": [], "problem": None}
    rform, aform = record_art.get("form"), out_art.get("form")
    if rform == aform:
        table = dict(out_art.get("positions") or {})
        table.update(out_art.get("c") or {})
    elif rform == "butcher" and aform == "shu_osher":
        table = dict(out_art.get("butcher") or {})
    else:
        res["problem"] = f"record form {rform!r}, adapter form {aform!r}: not comparable"
        return res
    seen = set()
    for e in record_art.get("entries") or []:
        p = e.get("pos")
        if p in seen:
            res["problem"] = f"position {p!r} recorded twice"
            return res
        seen.add(p)
    for e in record_art.get("entries") or []:
        p = e["pos"]
        res["positions"] += 1
        try:
            av = adjudicated_value(e)
        except NotComparable as x:
            res["not_comparable"].append({"pos": p, "why": str(x)})
            continue
        if p.startswith("c[") and p not in table:
            res["missing_c"].append(p)
            continue
        ex = table.get(p, {"value": "0", "kind": "exact"})
        if not equal(ex, av):
            res["mismatch"].append({"pos": p, "executed": ex, "adjudicated": f"{av.numerator}/{av.denominator}"})
    for p, ex in sorted(table.items()):
        if not p.startswith("c[") and p not in seen and executed_value(ex) != 0:
            res["extra"].append({"pos": p, "executed": ex})
    for p, ex in sorted((out_art.get("unmapped") or {}).items()):
        res["extra"].append({"pos": p, "executed": ex, "unmapped": True})
    res["reproduced"] = not (res["mismatch"] or res["not_comparable"] or res["missing_c"])
    return res


# ---------------------------------------------------------------- items and verdicts

def _entry(x: dict) -> RR.Entry:
    if x["kind"] == "exact":
        return RR.Entry(executed_value(x), RR.COMPUTED, Fraction(0))
    return RR.computed(float(executed_value(x)))


def _idx(k: str) -> list:
    return [int(t) for t in k[k.index("[") + 1:].replace("]", " ").replace("[", " ").split()]


def item_of(out_art: dict, iid: str) -> dict:
    bu = out_art.get("butcher") or {}
    s = 0
    for k in bu:
        s = max([s] + _idx(k))
    zero = {"value": "0", "kind": "exact"}
    A = [[_entry(bu.get(f"A[{i}][{j}]", zero)) for j in range(1, s + 1)] for i in range(1, s + 1)]
    b = [_entry(bu.get(f"b[{j}]", zero)) for j in range(1, s + 1)]
    cs = [bu.get(f"c[{i}]") for i in range(1, s + 1)]
    c = [_entry(x) for x in cs] if all(x is not None for x in cs) else None
    kinds = [x.kind for r in A for x in r] + [x.kind for x in b]
    return {"id": iid, "A": A, "b": b, "c": c, "table_kind": RR._kind([x for r in A for x in r] + b),
            "table_kind_with_c": RR._kind([x for r in A for x in r] + b + c) if c is not None else None,
            "c_status": f"observed ({out_art.get('c_source')})" if c is not None else "not observed",
            "kinds": sorted(set(kinds))}


# ---------------------------------------------------------------- inputs

def read_jsonl(p: Path) -> list:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]


def load_outs(outs: Path) -> dict:
    res = {}
    for f in sorted(outs.glob("*.json")):
        d = json.loads(f.read_text())
        for a in d["artifacts"]:
            res[(d["repository"], a["artifact_id"])] = dict(a, repository=d["repository"],
                                                            adapter_sha256=d.get("adapter_sha256"))
    return res


def match(r1_rows: list, records: Path) -> tuple:
    """({r1 key: (chunk, v2 id) or None}, {(chunk, v2 id): v2 artifact})."""
    by_chunk = defaultdict(dict)
    for r in r1_rows:
        by_chunk[r["chunk"]][r["artifact_id"]] = {"file": r["file"], "lines": r["lines"]}
    pairs, v2arts = {}, {}
    for chunk, r1 in sorted(by_chunk.items()):
        f = records / chunk / "adjudicated.json"
        arts = EA.artifacts(json.loads(f.read_text()), chunk) if f.exists() else {}
        for aid, a in arts.items():
            v2arts[(chunk, aid)] = a
        m = EA.mechanical_matching(r1, {k: a for k, a in arts.items() if a.get("file") and a.get("lines")})
        for aid, x in m.items():
            pairs[(chunk, aid)] = (chunk, x) if x is not None else None
    return pairs, v2arts


# ---------------------------------------------------------------- the run

def run(outs, manifest, records, r1_jsonl, v2_jsonl) -> dict:
    r1_rows = [r for r in read_jsonl(r1_jsonl) if r.get("type_T")]
    v2_rows = {(r["chunk"], r["artifact_id"]): r for r in read_jsonl(v2_jsonl)}
    man = {(m["repository"], m["artifact_id"]): m for m in json.loads(manifest.read_text())["artifacts"]}
    outs = load_outs(outs)
    pairs, v2arts = match(r1_rows, records)
    rows, vers, cands, others = [], [], [], []
    for r in r1_rows:
        key = (r["repository"], r["artifact_id"])
        m = man[key]
        v2key = pairs.get((r["chunk"], r["artifact_id"]))
        v2row = v2_rows.get(v2key) if v2key else None
        r1_lex, v2_lex = lexical_only(r), lexical_only(v2row)
        row = {"repository": r["repository"], "chunk": r["chunk"], "artifact_id": r["artifact_id"],
               "file": r["file"], "lines": r["lines"], "status": m["status"], "seen_by_spike": m["seen_by_spike"],
               "round1_row": r["row"], "round1_causes": r.get("all_causes") or [],
               "v2_artifact": v2key[1] if v2key else None, "v2_row": v2row.get("row") if v2row else None,
               "v2_causes": (v2row.get("all_causes") or []) if v2row else [],
               "qualifies_round1": r1_lex, "qualifies_v2": v2_lex,
               "typed_a": bool(v2row and v2row.get("row") == "typed"), "typed_b": False, "why_not_b": None}
        out = outs.get(key)
        if m["status"] != "ACCEPTING":
            row["why_not_b"] = f"manifest status {m['status']}"
        elif out is None or out.get("status") != "ACCEPTING" or out.get("positions_from") != "code":
            row["why_not_b"] = "no ACCEPTING adapter output with positions from the code"
        elif not (r1_lex or v2_lex):
            row["why_not_b"] = "not refused for lexical causes only under either loader"
        elif v2key is None:
            row["why_not_b"] = "no v2 artifact matched"
        else:
            cmp = compare(v2arts[v2key], out)
            row["comparison"] = cmp
            if cmp["problem"]:
                row["why_not_b"] = cmp["problem"]
            elif not cmp["reproduced"]:
                row["why_not_b"] = "an adjudicated position is not reproduced"
            elif cmp["extra"]:
                row["why_not_b"] = "extra non-c coefficient"
            else:
                row["typed_b"] = True
        if row["typed_b"]:
            it = item_of(out, f"{r['artifact_id']}.b")
            ver = RT.verdicts_of(it)
            ver.update({"repository": r["repository"], "chunk": r["chunk"], "artifact_id": r["artifact_id"],
                        "c_status": it["c_status"], "entry_kinds": it["kinds"]})
            vers.append(ver)
            c, o = RT.negatives(row, ver, f"{r['file']}:{r['lines'][0]}-{r['lines'][1]}")
            cands += c
            others += o
        rows.append(row)
    return {"rows": rows, "verdicts": vers, "candidates": cands, "other_negatives": others}


def summarize(res: dict) -> dict:
    rows = res["rows"]
    per = defaultdict(Counter)
    for r in rows:
        c = per[r["repository"]]
        c["artifacts"] += 1
        c["round1"] += r["round1_row"] == "typed"
        c["a"] += r["typed_a"]
        c["b"] += r["typed_b"]
        c["either"] += r["typed_a"] or r["typed_b"]
    tot = Counter()
    for c in per.values():
        tot.update(c)
    seen = Counter()
    for r in rows:
        k = "seen_by_spike" if r["seen_by_spike"] else "not_seen"
        seen[k + "_b"] += r["typed_b"]
        seen[k + "_either"] += r["typed_a"] or r["typed_b"]
        seen[k] += 1
    return {"n": len(rows), "total": dict(tot), "per_repository": {k: dict(v) for k, v in sorted(per.items())},
            "seen_by_spike": dict(seen), "status": dict(Counter(r["status"] for r in rows)),
            "typed_b_ids": sorted(f"{r['chunk']}:{r['artifact_id']}" for r in rows if r["typed_b"]),
            "typed_either_ids": sorted(f"{r['chunk']}:{r['artifact_id']}" for r in rows
                                       if r["typed_a"] or r["typed_b"]),
            "candidates": len(res["candidates"]), "threshold": 20}


def report(res: dict, summ: dict) -> str:
    t = summ["total"]
    md = ["# Route (b), round 2: execution as a guard-clearing second method", "",
          "Rules: exec_r2/run_route_b.py docstring; ARTIFACT_PREREG.md s12 (DESIGN round 2, AMENDMENT route (b)).", "",
          f"Of the {summ['n']} type-T artifacts: typed by (a) {t.get('a', 0)}, by (b) {t.get('b', 0)}, by either "
          f"(union of ids) {t.get('either', 0)}; round 1 typed {t.get('round1', 0)}.", "",
          "| repository | artifacts | round 1 | (a) | (b) | either |", "|---|---|---|---|---|---|"]
    for repo, c in summ["per_repository"].items():
        md.append(f"| {repo} | {c.get('artifacts', 0)} | {c.get('round1', 0)} | {c.get('a', 0)} | {c.get('b', 0)} | "
                  f"{c.get('either', 0)} |")
    s = summ["seen_by_spike"]
    md += ["", f"seen_by_spike (extracted by the EXPLORATORY spike): {s.get('seen_by_spike', 0)} artifacts, typed by (b) "
           f"{s.get('seen_by_spike_b', 0)}, by either {s.get('seen_by_spike_either', 0)}; the rest: "
           f"{s.get('not_seen', 0)} artifacts, (b) {s.get('not_seen_b', 0)}, either {s.get('not_seen_either', 0)}.", "",
           "Manifest status of the 74: " + ", ".join(f"{k} {v}" for k, v in sorted(summ["status"].items())) + ".", "",
           "PRE-STATED INTERPRETATION: triggered by the AMENDMENT route (b) line before (b) ran (ceiling 15 of 74 < 20): "
           f"the union here is {t.get('either', 0)} of 74. Text extraction into a fixed form is not the bottleneck to "
           "fix next; round 3 changes the unit of verification. Beside it: 35 of the 74 (Fortran, C, C++) are not "
           "executable on this VM (no C++ or Fortran compiler, no root), a toolchain limit, not a limit of the method.",
           "", "## ACCEPTING adapters", "",
           "| artifact | qualifies r1 / v2 | v2 row | typed (b) | why not |", "|---|---|---|---|---|"]
    for r in res["rows"]:
        if r["status"] == "ACCEPTING":
            md.append(f"| {r['chunk']}:{r['artifact_id']} | {r['qualifies_round1']} / {r['qualifies_v2']} | "
                      f"{r['v2_row']} | {r['typed_b']} | {r['why_not_b'] or ''} |")
    md += ["", "## Verdicts (table_kind COMPUTED)", ""]
    for v in res["verdicts"]:
        md.append(f"- {v['chunk']}:{v['artifact_id']} c {v['c_status']}; " + "; ".join(
            f"p={p}: {o['autonomous']['label']} / {o['nonautonomous']['label']}" for p, o in v["orders"].items()))
        if v.get("stage_times"):
            md.append("  stage times: " + ", ".join(f"row {x['row']} {x['label']}" for x in v["stage_times"]))
    md += ["", "## CANDIDATE defects (none is called a defect before an independent check)", ""]
    for c in res["candidates"]:
        md.append(f"- {c['chunk']}:{c['artifact_id']} {c['where']} p={c['p']} {c['which']}: {c['label']}: {c['text']}")
    if not res["candidates"]:
        md.append("none")
    return "\n".join(md) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--outs", default=str(HERE / "out"))
    ap.add_argument("--manifest", default=str(HERE / "manifest.json"))
    ap.add_argument("--records", default=str(AH / "extracted_v2"))
    ap.add_argument("--round1", default=str(AH / "round1" / "loader_S6.jsonl"))
    ap.add_argument("--v2-loader", default=str(AH / "round2_text" / "loader_v2.jsonl"))
    ap.add_argument("--dest", required=True)
    a = ap.parse_args(argv)
    try:
        res = run(Path(a.outs), Path(a.manifest), Path(a.records), Path(a.round1), Path(a.v2_loader))
    except UnknownCause as x:
        print(f"STOP: {x}", file=sys.stderr)
        return 3
    summ = summarize(res)
    dest = Path(a.dest)
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "route_b.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in res["rows"]))
    (dest / "verdicts.jsonl").write_text("".join(json.dumps(v, sort_keys=True, default=str) + "\n"
                                                 for v in res["verdicts"]))
    (dest / "summary.json").write_text(json.dumps(summ, indent=1, sort_keys=True) + "\n")
    (dest / "report.md").write_text(report(res, summ))
    print(json.dumps(summ["total"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
