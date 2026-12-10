"""IMEX stage 3, prereg addendum (t) item (4): rerun the stage 2 keys under the tie rule (t)(1) and diff against run 1.

    uv run python benchmark/imex_s3/rerun_tie.py            # writes out/RERUN_TIE.json and out/RERUN_TIE.md
    uv run python benchmark/imex_s3/rerun_tie.py --check    # recompute; exit 1 if the committed files differ

GOVERNING TEXT. benchmark/prereg/*-imex-s3-addendum-t.md, items (1) (the rule) and (4) (this rerun). Not the ladder of
addendum (u): no Krawczyk variant, no c-tie (T2), no exact-rational rung here.

KEYS. Every key of benchmark/imex_s2/out/INPUTS.json (the 59 graded stage 2 keys), each with the readings run 1 ran
for it (INPUTS "runs": exact; exact + a; a + b; none for class X), with the same calls and parameters as
benchmark/imex_s2/run_s2.py (the readers' defaults: limits, seconds, witness search), except that readings (a) and
(b) run with tie="text" and `unnamed` = the key's listed names flagged named: false in INPUTS "variables" (the
unnamed source literals; physverify/literal_expr.py, TIE MODE T1). The exact reading (irk_imex.imex_order on the
exact pair) does not read literals; it is rerun unchanged as a control. The 4 LIMIT keys (IMEX order > 3) are listed
in INPUTS.json "limit" and in the stage 2 predictions entry (h) with no table: stage 2 never harvested or read them
and run 1 has no record of them, so there is nothing to rerun or diff; they are listed with that status.

PER KEY AND READING, run 1 vs rerun: n, m (reading (b): n = its certificate's n_variables, m not defined), the
route, the verdict, the certificate hash and, rerun only, the tie classes. Certificate hash = sha256 of the
certificate as canonical JSON (json.dumps(sort_keys=True, separators=(",", ":"), ensure_ascii=False)) after the JSON
round trip the run file used (default=str) and with the timing fields removed at any depth: TIMING_FIELDS below,
the set benchmark/imex_s2/regress_run1.py removes ("seconds", "elapsed", "wall_seconds", "time"; no certificate of
run 1 holds any of them). When a hash changes, "cert_fields_changed" names the certificate's top-level fields that
differ. Tie classes are the classes with two or more occurrences, {variable: [[position, sign], ...]}; a class is
"fold_only" when its occurrences have both signs (with -x and x left untied it would split in two). Reading (a)'s
certificate is re-checked by imex_box_recheck (the view is a stage 2 input, so the unchanged re-check applies).

THE RECORD. sha256 of INPUTS.json, run_1.json, the addendum (t) file and every module the readings use. No commit id
is written. No wall times are written, so the JSON is a pure function of the inputs and the code.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
S2 = ROOT / "benchmark" / "imex_s2"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(S2))

from physverify import identify, imex_box, imex_box_recheck, irk_imex, literal_expr  # noqa: E402

import regress_run1  # noqa: E402
import run_s2  # noqa: E402

INPUTS = S2 / "out" / "INPUTS.json"
RUN1 = S2 / "out" / "run_1.json"
OUT = HERE / "out"
OUT_JSON = OUT / "RERUN_TIE.json"
OUT_MD = OUT / "RERUN_TIE.md"
TIMING_FIELDS = sorted(regress_run1.TIMING)
MODULES = tuple(run_s2.MODULES) + ("literal_expr.py",)
DBM453 = "DBM453"


def _rel(p: Path) -> str:
    return str(p.resolve().relative_to(ROOT))


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def prereg_t() -> Path:
    (p,) = sorted((ROOT / "benchmark" / "prereg").glob("*-imex-s3-addendum-t.md"))
    return p


def canonical(cert) -> str:
    return json.dumps(regress_run1._clean(cert), sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def cert_sha(cert) -> str | None:
    return None if cert is None else hashlib.sha256(canonical(cert).encode("utf-8")).hexdigest()


def fields_changed(c1, c2) -> list[str]:
    a, b = regress_run1._clean(c1 or {}), regress_run1._clean(c2 or {})
    return sorted(k for k in set(a) | set(b) if a.get(k, KeyError) != b.get(k, KeyError))


def unnamed_of(lit: dict) -> list[str]:
    return [v["name"] for v in lit["variables"] if not v["named"]]


def tie_classes(classes: dict) -> tuple[dict, list[str]]:
    multi = {v: [[m["position"], m["sign"]] for m in ms] for v, ms in classes.items() if len(ms) > 1}
    fold = [v for v, ms in multi.items() if len({s for _p, s in ms}) > 1]
    return multi, fold


# ---------------------------------------------------------------- one reading, run 1 vs rerun

def _summary(reading: str, raw: dict | None) -> dict | None:
    if raw is None:
        return None
    cert = raw.get("certificate")
    if reading == "a":
        out = {"n": raw.get("n"), "m": raw.get("m"), "route": "refused" if raw.get("refused") else raw.get("route"),
               "n_in_conditions": raw.get("n_in_conditions"), "jacobian_rank": raw.get("jacobian_rank")}
    elif reading == "b":
        out = {"n": (cert or {}).get("n_variables"), "m": None,
               "route": "refused" if (raw.get("reason") or "").startswith("input:") else "b"}
    else:
        out = {"n": None, "m": None, "route": None}
    return {**out, "verdict": raw.get("verdict"), "reason": raw.get("reason"), "cert_sha256": cert_sha(cert)}


def compare(reading: str, raw1: dict | None, raw2: dict) -> dict:
    was, now = _summary(reading, raw1), _summary(reading, raw2)
    keys = ("n", "m", "route", "verdict", "cert_sha256")
    changed = [k for k in keys if was is None or was[k] != now[k]]
    out = {"run1": was, "rerun": now, "changed": changed}
    if "cert_sha256" in changed and raw1 is not None:
        out["cert_fields_changed"] = fields_changed(raw1.get("certificate"), raw2.get("certificate"))
    return out


# ---------------------------------------------------------------- one key

def rerun_key(k: dict, r1: dict) -> dict:
    rec = {"key": k["key"], "scheme": k["scheme"], "class": k["class"], "p": k["p"], "runs": k["runs"]}
    if k["class"] == "X":
        rec["note"] = "class X (no coefficient table): not read in run 1, not read now"
        return rec
    lit = k.get("literal")
    un = []
    if lit is not None:
        un = unnamed_of(lit)
        tv = literal_expr.tie_text(lit["literals"], lit["A_E"], lit["b_E"], lit["A_I"], lit["b_I"], unnamed=un)
        multi, fold = tie_classes(tv["classes"])
        view = {x: tv[x] for x in ("literals", "A_E", "b_E", "A_I", "b_I")}
        va, how = run_s2.variables_a(view, k["p"])
        vb = run_s2.variables_b(view)
        rec["tie"] = {"unnamed_listed": len(un), "classes": multi, "fold_only": fold,
                      "class_texts_identical": all(len({m["text"].lstrip("+-") for m in ms}) == 1
                                                   for ms in tv["classes"].values()),
                      "variables_a": [n for n, _t in va], "variables_agree": va == vb, "a_read_by": how}
    rd = {}
    if "exact" in k["runs"]:
        ex = k["exact"]
        v = irk_imex.imex_order(ex["A_E"], ex["b_E"], ex["A_I"], ex["b_I"], k["p"], field=ex["field"],
                                check_c=False)
        rd["exact"] = compare("exact", r1["exact"]["raw"], v)
    if "a" in k["runs"]:
        v = imex_box.imex_order_box_lit(lit["literals"], lit["A_E"], lit["b_E"], lit["A_I"], lit["b_I"], k["p"],
                                        tie="text", unnamed=un)
        rd["a"] = compare("a", r1["a"]["raw"], v)
        ok, why = imex_box_recheck.recheck(v) if v.get("certificate") else (None, "no certificate")
        rd["a"]["recheck"] = {"ok": ok, "why": why}
        rd["a"]["tagged"] = v["text"].endswith(literal_expr.TIE_TAG) and "[T]" not in v["text"]
    if "b" in k["runs"]:
        v = identify.decide_imex_b(lit["literals"], lit["A_E"], lit["b_E"], lit["A_I"], lit["b_I"], k["p"],
                                   tie="text", unnamed=un)
        rd["b"] = compare("b", r1["b"]["raw"], v)
        rd["b"]["tagged"] = v["text"].endswith(literal_expr.TIE_TAG)
    rec["readings"] = rd
    return rec


# ---------------------------------------------------------------- the rerun

def forms_in_inputs(doc) -> dict:
    """(t)(1)'s statement: exponent, Float32 and digit-group underscore forms in the literal inputs (none expected)."""
    found = {"exponent": [], "float32": [], "underscore": []}
    for k in doc["keys"]:
        lit = k.get("literal")
        if not lit:
            continue
        cells = [x for A in (lit["A_E"], lit["A_I"]) for r in A for x in r] + lit["b_E"] + lit["b_I"]
        for txt in list(lit["literals"].values()) + [x for x in cells if isinstance(x, str)]:
            for tok in re.findall(r"(?<!\w)[0-9][0-9_.]*(?:[eEfF][+-]?[0-9]+)?", txt):
                if "_" in tok:
                    found["underscore"].append([k["key"], txt])
                if re.search(r"[eE][+-]?[0-9]", tok):
                    found["exponent"].append([k["key"], txt])
                if re.search(r"[fF][+-]?[0-9]", tok):
                    found["float32"].append([k["key"], txt])
    return found


def summarise(keys: list[dict]) -> dict:
    n_changed, verdict_changed, route_changed, hash_only, unchanged, recheck_failed = [], [], [], [], [], []
    for rec in keys:
        for name, c in (rec.get("readings") or {}).items():
            tag = [rec["key"], rec["scheme"], name]
            if "n" in c["changed"]:
                n_changed.append(tag + [c["run1"]["n"], c["rerun"]["n"]])
            if "verdict" in c["changed"]:
                verdict_changed.append(tag + [c["run1"]["verdict"], c["rerun"]["verdict"],
                                              "DBM453 (expected possible)" if rec["scheme"] == DBM453 else
                                              "FINDING AGAINST THE RULE"])
            if "route" in c["changed"]:
                route_changed.append(tag + [c["run1"]["route"], c["rerun"]["route"]])
            if c["changed"] == ["cert_sha256"]:
                hash_only.append(tag + [c.get("cert_fields_changed")])
            if not c["changed"]:
                unchanged.append(tag)
            if name == "a" and c.get("recheck", {}).get("ok") is False:
                recheck_failed.append(tag + [c["recheck"]["why"]])
    dbm = {rec["key"] for rec in keys if rec["scheme"] == DBM453}
    n_keys = {x[0] for x in n_changed}
    return {"n_changed": n_changed, "verdict_changed": verdict_changed, "route_changed": route_changed,
            "hash_only": hash_only, "unchanged": unchanged, "recheck_failed": recheck_failed,
            "expectation_t4": {"text": "only DBM453 (#21, #69) changes n; no verdict changes except possibly DBM453's",
                               "n_changes_only_dbm453": n_keys <= dbm, "dbm453_n_changed": n_keys >= dbm,
                               "no_other_verdict_change": all(x[1] == DBM453 for x in verdict_changed)}}


def build() -> dict:
    doc = json.loads(INPUTS.read_text(encoding="utf-8"))
    run1 = {k["key"]: k for k in json.loads(RUN1.read_text(encoding="utf-8"))["keys"]}
    keys = []
    for k in doc["keys"]:
        rec = rerun_key(k, run1[k["key"]])
        keys.append(json.loads(json.dumps(rec, ensure_ascii=False, default=str)))
        print(f"{k['key']:36} {k['scheme']:10} " + " ".join(
            f"{r}:{c['rerun']['verdict']}{'' if not c['changed'] else '*' + ','.join(c['changed'])}"
            for r, c in (rec.get("readings") or {}).items()), flush=True)
    limit = [{"key": x["key"], "stated_order": x["stated_order"],
              "status": "LIMIT (IMEX order > 3): listed in INPUTS.json 'limit' with no table; not harvested or read "
                        "in stage 2, absent from run_1.json: nothing to rerun"} for x in doc["limit"]]
    return {"what": "IMEX stage 3: rerun of the stage 2 keys under the tie rule (prereg addendum (t)(1)), diffed "
                    "against run 1 per (t)(4)",
            "tie_mode": "text", "tag": literal_expr.TIE_TAG,
            "record": {"inputs": {_rel(INPUTS): _sha(INPUTS), _rel(RUN1): _sha(RUN1), _rel(prereg_t()): _sha(prereg_t())},
                       "modules_sha256": {m: _sha(ROOT / "physverify" / m) for m in MODULES},
                       "rerun_tie.py": _sha(Path(__file__))},
            "timing_fields_removed": TIMING_FIELDS,
            "forms_in_inputs": forms_in_inputs(doc),
            "keys": keys, "limit": limit, "summary": summarise(keys)}


# ---------------------------------------------------------------- the report

def _h(x):
    return "-" if x is None else x[:12]


def _cls(multi: dict) -> str:
    return "; ".join(f"{v}: " + ", ".join(f"{s}{p}" for p, s in ms) for v, ms in multi.items()) or "none"


def render(out: dict) -> str:
    S = out["summary"]
    L = ["# IMEX stage 3: rerun under the tie rule, diffed against run 1", "",
         "Generated by `benchmark/imex_s3/rerun_tie.py` (prereg addendum (t) items (1) and (4)); the data is "
         "`RERUN_TIE.json`. Readings (a) and (b) ran with `tie=\"text\"`; the exact reading is a control (it reads no "
         "literals). Same calls, limits and parameters as run 1 (`benchmark/imex_s2/run_s2.py`). Not the ladder of "
         "addendum (u).", "",
         "## Inputs", ""]
    L += [f"- `{p}` sha256 `{h}`" for p, h in out["record"]["inputs"].items()]
    L += [f"- `physverify/{m}` sha256 `{h}`" for m, h in out["record"]["modules_sha256"].items()]
    L += [f"- `benchmark/imex_s3/rerun_tie.py` sha256 `{out['record']['rerun_tie.py']}`", ""]
    f = out["forms_in_inputs"]
    L += ["## How the rule was applied", "",
          "- The tie covers the unnamed decimal literals of the source. In INPUTS.json every unnamed source literal is "
          "bound to a listed name flagged `named: false` (e.g. DBM453's `b_E_1`, `A_I_5_1`); those names, and any "
          "unnamed literal written inside an entry (none in INPUTS.json), are tied by normalised unsigned text. "
          "Literals the source names (`named: true`: γ, a42, α, β, η) are outside the tie, as (t)(1) says.",
          "- Named literals printed as zero stay outside the tie; reading (b)'s `_NAMED_ZERO` switch keeps them as "
          "variables (unchanged, as is `_ALWAYS_INDEX`). INPUTS.json has no zero literal (every key's "
          "`zero_literals` is empty), so this does not arise here.",
          f"- Exponent, Float32 and digit-group underscore forms in the literal inputs: exponent "
          f"{len(f['exponent'])}, Float32 {len(f['float32'])}, underscore {len(f['underscore'])}. Only the "
          "trailing-zero and sign clauses of (t)(1) could apply; in fact every tie class below has identical texts "
          "(`class_texts_identical`).",
          f"- Certificate hash: sha256 of the canonical JSON (sorted keys, compact separators, ensure_ascii off) "
          f"after the run file's JSON round trip, timing fields removed: {', '.join(TIMING_FIELDS)} (none occurs in a "
          "run 1 certificate).",
          "- Every tied certificate carries the tie classes and the tag `[tie:text]` (`tie` field); none carries "
          "`[T]`. Reading (a)'s certificate input is the tied view, re-checked by the unchanged `imex_box_recheck`.",
          "- LIMIT keys: identified from INPUTS.json `limit` (the same 4 keys as the stage 2 predictions entry, "
          "section (h), and HARVEST.json `excluded.limit`). They have no table and no run 1 record, so there is "
          "nothing to rerun: " + ", ".join(f"{x['key']} (order {x['stated_order']})" for x in out["limit"]) + ".", ""]
    e = S["expectation_t4"]
    L += ["## Summary", "",
          f"- Keys where n changed: {len(S['n_changed'])} key-readings"
          + ("" if not S["n_changed"] else ": " + "; ".join(f"{k} ({sc}) ({r}) {a} -> {b}"
                                                           for k, sc, r, a, b in S["n_changed"])),
          f"- Keys where a verdict changed: {len(S['verdict_changed'])}"
          + ("" if not S["verdict_changed"] else ": " + "; ".join(f"{k} ({r}) {a} -> {b}: {w}"
                                                                 for k, _s, r, a, b, w in S["verdict_changed"])),
          f"- Keys where the route changed: {len(S['route_changed'])}"
          + ("" if not S["route_changed"] else ": " + "; ".join(f"{k} ({r}) {a} -> {b}"
                                                               for k, _s, r, a, b in S["route_changed"])),
          f"- Key-readings where only the certificate hash changed: {len(S['hash_only'])}; certificate fields that "
          "differ: " + "; ".join(sorted({", ".join(x[3]) for x in S["hash_only"]})) + ".",
          f"- Key-readings with no change at all: {len(S['unchanged'])} (by reading: "
          + ", ".join(f"{r} {sum(1 for x in S['unchanged'] if x[2] == r)}" for r in ("exact", "a", "b")) + ").",
          f"- Reading (a) re-check failures: {len(S['recheck_failed'])}.",
          f"- Expectation of (t)(4) ({e['text']}): n changes only for DBM453: {e['n_changes_only_dbm453']}; DBM453's "
          f"n changed: {e['dbm453_n_changed']}; no other key's verdict changed: {e['no_other_verdict_change']}.", "",
          "Why the hash-only changes: under the tie mode every certificate gains the `tie` field (the tag, the "
          "classes, the source input); where no class has two members the view is the input itself, so nothing else "
          "in the certificate moves. For DBM453 the input (the view), the variables, the printed box and the counts "
          "move with n.", ""]
    L += ["## Per key (run 1 -> rerun)", "",
          "`=` unchanged. Hashes are the first 12 hex digits (full ones in the JSON). Tie classes: variable: signed "
          "positions; fold-only classes would split if `-x` and `x` were left untied.", "",
          "| key | scheme | class | reading | n | m | route | verdict | cert sha256 | tie classes | fold-only |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]

    def arrow(a, b):
        return f"{a} =" if a == b else f"{a} -> {b}"
    for rec in out["keys"]:
        rd = rec.get("readings") or {}
        if not rd:
            L.append(f"| {rec['key']} | {rec['scheme']} | {rec['class']} | none | | | | | | | |")
            continue
        t = rec.get("tie") or {}
        for name, c in rd.items():
            a, b = c["run1"], c["rerun"]
            tc = _cls(t.get("classes") or {}) if name != "exact" else "-"
            fo = (", ".join(t.get("fold_only") or []) or "none") if name != "exact" else "-"
            L.append(f"| {rec['key']} | {rec['scheme']} | {rec['class']} | {name} | {arrow(a['n'], b['n'])} | "
                     f"{arrow(a['m'], b['m'])} | {arrow(a['route'], b['route'])} | {arrow(a['verdict'], b['verdict'])}"
                     f" | {arrow(_h(a['cert_sha256']), _h(b['cert_sha256']))} | {tc} | {fo} |")
    L += ["", "## Reading (a) and (b) reasons where they changed", ""]
    for rec in out["keys"]:
        for name, c in (rec.get("readings") or {}).items():
            if c["run1"]["reason"] != c["rerun"]["reason"]:
                L += [f"- {rec['key']} ({rec['scheme']}) ({name}):", f"  - run 1: {c['run1']['reason']}",
                      f"  - rerun: {c['rerun']['reason']}"]
    return "\n".join(L) + "\n"


def write(out: dict) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_MD.write_text(render(out), encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    out = build()
    if a.check:
        old = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        bad = [k for k in ("keys", "limit", "summary", "forms_in_inputs") if old[k] != out[k]]
        bad += ["RERUN_TIE.md"] if OUT_MD.read_text(encoding="utf-8") != render(old) else []
        print("DIFFERENT: " + ", ".join(bad) if bad else "same")
        return 1 if bad else 0
    write(out)
    print(OUT_JSON)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
