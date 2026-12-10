"""Attribution of every VERIFIED / REFUTED mismatch of the first differential run to one of the two causes REPORT.md
names (written after REPORT.md; changes no count, no reader, no first-run output).

    JULIA_BIN=... uv run python benchmark/ec_s4/differential/diff_attribution.py --work DIR [--markdown OUT]

--work: the first run's working directory (reader_<B>.jsonl with the readings, julia_<B>.txt). Each check is run,
not inferred from the source text:

  cause 1 (inv of an Int literal read exactly):
    (1a) reading side: the reading with every `inv(N)` (N an Int literal of the toy) taken as the nearest Float64 of
         1/N, through the same D6 literal-rounding step a `[lit:text]` literal gets, compared with the first run's
         Julia output by the registered rule: every evaluation agrees;
    (1b) Julia side: the toy text with every `inv(N)` replaced by the exact rational `(1//N)`, run in Julia
         (BigFloat 256/1024): agrees with the unchanged reading by the registered rule.
  cause 2 (number-type-specialised dispatch, Float64 method chosen by the reader):
    (2a) static: the toy defines a helper with a `::Float64` method and a `::Real` method of the same arity;
    (2b) Julia side: the toy text with the generic (`::Real`) method of that helper deleted and the `::Float64`
         method's annotations widened to `::Real` (so BigFloat inputs take the Float64 formula), run in Julia:
         agrees with the unchanged reading by the registered rule;
    (2c) the first run's Julia Float64 evaluation against the reading: max relative difference (reported).
A toy is attributed to a cause when that cause's checks pass and the other cause's edit does not apply (no
`inv(Int)` literal / no type-specialised pair). Otherwise it is listed as unattributed.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

import mpmath

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import diff_core as D  # noqa: E402
import diff_run as R  # noqa: E402

INV_INT = re.compile(r"\binv\((\d+)\)")
METHOD = re.compile(r"^(?P<pre>[ \t]*(?:@inline[ \t]+)?)(?P<name>[A-Za-z_]\w*)\((?P<args>[^()]*)\)\s*=", re.M)


def inv_literals(src):
    return sorted({int(n) for n in INV_INT.findall(src)})


def dispatch_pairs(src):
    """(name, float64 method line, real method line) for each helper with a ::Float64 and a ::Real method of the same
    arity (one-line definitions, the form the round-2 printer writes)."""
    by = {}
    for m in METHOD.finditer(src):
        args = [a.strip() for a in m.group("args").split(",") if a.strip()]
        types = tuple(a.split("::", 1)[1].strip() if "::" in a else None for a in args)
        line = src[m.start():src.index("\n", m.start())]
        by.setdefault((m.group("name"), len(args)), []).append((types, line))
    out = []
    for (name, _n), defs in by.items():
        f64 = [ln for t, ln in defs if t and all(x == "Float64" for x in t)]
        real = [ln for t, ln in defs if t and all(x == "Real" for x in t)]
        if f64 and real:
            out.append((name, f64[0], real[0]))
    return out


def edit_inv(src):
    return INV_INT.sub(lambda m: f"(1//{m.group(1)})", src)


def edit_dispatch(src, pairs):
    for _name, f64, real in pairs:
        src = src.replace(real + "\n", "", 1).replace(f64, f64.replace("::Float64", "::Real"), 1)
    return src


def reading_with_inv_rounded(reading, ns):
    """The reading with each div(const 1, const N), N in ns, folded to the constant 1/N, and 1/N added to the D6
    literal map (its nearest Float64), as L2 does for an Int / Int division."""
    rd = json.loads(json.dumps(reading))
    nodes = rd["nodes"]
    hit = 0
    for i, n in enumerate(nodes):
        if n[0] == "div" and nodes[n[1]][0] == "const" and nodes[n[2]][0] == "const":
            a, b = Fraction(nodes[n[1]][1]), Fraction(nodes[n[2]][1])
            if a == 1 and b.denominator == 1 and int(b) in ns:
                nodes[i] = ["const", str(a / b)]
                hit += 1
    for nn in ns:
        q = Fraction(1, nn)
        if D.round_binary(q, 53) != q:
            rd["litmap"][str(q)] = str(D.round_binary(q, 53))
    return rd, hit


def run_julia(julia, recs, work: Path, tag):
    by_batch = {}
    for r in recs:
        by_batch.setdefault(r["_batch"], []).append(r)
    res = {}
    for b, rs in by_batch.items():
        jb, ob = work / f"jobs_{tag}_{b}.txt", work / f"julia_{tag}_{b}.txt"
        if ob.exists():
            ob.unlink()
        R.write_jobs(b, rs, jb)
        subprocess.run([julia, "--startup-file=no", "--history-file=no", str(R.JULIA_SCRIPT), str(jb), str(ob)],
                       check=True, stdout=subprocess.DEVNULL)
        res[b] = R.parse_julia(ob)
    return res


def classify(batch, rec, reading, j):
    r = dict(rec, reading=reading)
    cmp = R.compare_toy(batch, r, j)
    return R.toy_class(r, cmp, j), cmp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True, help="the first run's working directory")
    ap.add_argument("--scratch", default=str(Path(tempfile.gettempdir()) / "ec-s4-attribution"))
    ap.add_argument("--json", default=str(HERE / "ATTRIBUTION.jsonl"))
    ap.add_argument("--markdown", default=str(HERE / "ATTRIBUTION.md"))
    ap.add_argument("--from-json", action="store_true", help="only rewrite the markdown from --json")
    a = ap.parse_args()
    if a.from_json:
        Path(a.markdown).write_text(markdown(R.load_jsonl(a.json)))
        return
    julia = os.environ.get("JULIA_BIN", "julia")
    mpmath.mp.dps = D.DPS
    work, scratch = Path(a.work), Path(a.scratch)
    scratch.mkdir(parents=True, exist_ok=True)
    toys = []
    for b in ("A", "B", "C"):
        rows = [r for r in R.load_jsonl(HERE / "out" / f"{b}.jsonl")
                if r["class"] == "mismatch" and r["verdict"] in ("VERIFIED", "REFUTED")]
        recs = {r["id"]: r for r in R.load_jsonl(work / f"reader_{b}.jsonl")}
        jl = R.parse_julia(work / f"julia_{b}.txt")
        for row in rows:
            rec = dict(recs[row["id"]], _batch=b)
            toys.append((b, row, rec, jl[row["id"]]))
    print(f"{len(toys)} VERIFIED/REFUTED mismatch toys", flush=True)

    inv_recs, disp_recs = [], []
    for b, row, rec, _j in toys:
        if inv_literals(rec["src"]):
            inv_recs.append(dict(rec, src=edit_inv(rec["src"])))
        pairs = dispatch_pairs(rec["src"])
        if pairs:
            disp_recs.append(dict(rec, src=edit_dispatch(rec["src"], pairs)))
    jinv = run_julia(julia, inv_recs, scratch, "inv") if inv_recs else {}
    jdisp = run_julia(julia, disp_recs, scratch, "disp") if disp_recs else {}

    out = []
    for b, row, rec, j in toys:
        ns, pairs = inv_literals(rec["src"]), dispatch_pairs(rec["src"])
        e = {"batch": b, "id": row["id"], "verdict": row["verdict"], "ops": row["ops"], "inv_literals": ns,
             "dispatch_pairs": [p[0] for p in pairs], "f64_max_rel_diff": row["f64_max_rel_diff"]}
        if ns:
            rd, hit = reading_with_inv_rounded(rec["reading"], set(ns))
            e["1a_folded_nodes"] = hit
            e["1a_class"] = classify(b, rec, rd, j)[0]
            e["1b_class"] = classify(b, rec, rec["reading"], jinv.get(b, {}).get(rec["id"]))[0]
        if pairs:
            e["2b_class"] = classify(b, rec, rec["reading"], jdisp.get(b, {}).get(rec["id"]))[0]
        c1 = bool(ns) and e.get("1a_class") == "agree" and e.get("1b_class") == "agree" and not pairs
        c2 = bool(pairs) and e.get("2b_class") == "agree" and not ns
        e["cause"] = 1 if c1 else (2 if c2 else None)
        out.append(e)
    Path(a.json).write_text("\n".join(json.dumps(x) for x in out) + "\n")
    un = [x for x in out if x["cause"] is None]
    print(f"cause 1: {sum(x['cause'] == 1 for x in out)}, cause 2: {sum(x['cause'] == 2 for x in out)}, "
          f"unattributed: {len(un)}")
    for x in un:
        print("UNATTRIBUTED", x)
    Path(a.markdown).write_text(markdown(out))


def reason(x):
    if x["cause"] == 1:
        ns = ", ".join(f"inv({n})" for n in x["inv_literals"])
        return (f"{ns} taken as its nearest Float64 makes the reading agree with Julia (1a: {x['1a_class']}); "
                f"Julia with {ns} -> 1//N agrees with the unchanged reading (1b: {x['1b_class']})")
    if x["cause"] == 2:
        return (f"methods avg(::Float64, ::Float64) and avg(::Real, ::Real); Julia BigFloat with only the Float64 "
                f"formula (widened to ::Real) agrees with the reading (2b: {x['2b_class']}); first-run Julia "
                f"Float64 vs reading: max rel. diff {x['f64_max_rel_diff']:.2g}")
    return "UNATTRIBUTED: " + json.dumps({k: v for k, v in x.items() if k not in ("batch", "id", "verdict")})


def markdown(out):
    n1 = sum(x["cause"] == 1 for x in out)
    n2 = sum(x["cause"] == 2 for x in out)
    un = [x for x in out if x["cause"] is None]
    L = ["# EC s4 Julia differential: attribution of the VERIFIED / REFUTED mismatches", "",
         "Written after REPORT.md, before any reader change. Generated by `diff_attribution.py` (see its docstring for",
         "the checks) from the first run's outputs (`out/<batch>.jsonl` and its working files: readings and Julia",
         "values), with the office's Julia 1.10.14 (Base only) run again on edited copies of the toys. Every claim",
         "below is a check that was run, not a match on the source text: an edit of one construct in the toy (Julia",
         "side) or in the reading must turn the mismatch into agreement under the registered rule (D5 / D6).", "",
         "- Cause 1: `inv` of an Int literal read as exact 1/N, untagged. Checks 1a (reading with inv(N) -> nearest",
         "  Float64 of 1/N through D6, vs the first run's Julia values) and 1b (toy with inv(N) -> (1//N), run in",
         "  Julia, vs the unchanged reading) both 'agree'; the toy has no type-specialised helper.",
         "- Cause 2: number-type-specialised dispatch. The toy defines `avg(a::Float64, b::Float64) = (a + b) / 3`",
         "  and `avg(a::Real, b::Real) = 0.5 * (a + b)`; check 2b (toy with the ::Real method deleted and the",
         "  ::Float64 method widened to ::Real, so BigFloat inputs take the formula the reader read, run in Julia,",
         "  vs the unchanged reading) 'agree'; the toy has no inv(Int) literal.", "",
         f"**Result: {len(out)} toys, cause 1: {n1}, cause 2: {n2}, unattributed: {len(un)}.**", ""]
    if un:
        L += ["## Unattributed (a third cause: stop)", ""] + [f"- {x['batch']} {x['id']}: {reason(x)}" for x in un]
        L.append("")
    L += ["| batch | toy | reader verdict | variant ops | cause | evidence |", "|---|---|---|---|---|---|"]
    for x in out:
        L.append(f"| {x['batch']} | {x['id']} | {x['verdict']} | {' + '.join(x['ops'])} | "
                 f"{x['cause'] if x['cause'] else '?'} | {reason(x)} |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
