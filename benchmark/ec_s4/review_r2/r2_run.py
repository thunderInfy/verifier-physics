"""Round-2 review driver: build the cases (seeds, mutants, equivalences, surface variants), label each from its tree
(r2_truth.py), print it as Julia (r2_printer.py), run the reader on the text, and tabulate verdict against ground truth.

    uv run python benchmark/ec_s4/review_r2/r2_run.py --out /tmp/r2.jsonl [--quick] [--summary FILE]

The generator imports nothing from benchmark/ec_s4/reader/; only run_reader() loads the reader, to run it.
"""
from __future__ import annotations

import argparse
import collections
import json
import random
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r2_mutate  # noqa: E402
import r2_seeds as S  # noqa: E402
import r2_surface  # noqa: E402
import r2_truth  # noqa: E402
from r2_printer import print_case  # noqa: E402

GEN_SEED = 20261211
PRINT_STYLES = [{}, {"consts": "rational"}, {"avg": "over2"}, {"cons2prim": "function"}, {"consts": "intdiv"},
                {"avg": "helper"}]


def _style_ok(flux, style):
    if "branch" in style and not (flux["direction"] == "orientation" and len(flux["branches"]) == 2):
        return False
    if style.get("cons2prim") == "function" and flux["system"] == "burgers":
        return False
    if style.get("ret") == "bare" and flux["system"] == "burgers":
        return False
    return True


def variants(batch):
    """Surface variants of a batch: A (counted first), B (added after the batch A count), AB."""
    out = []
    if "A" in batch:
        out += list(r2_surface.PRESERVING.items()) + list(r2_surface.TRAPS.items())
    if "B" in batch:
        out += list(r2_surface.PRESERVING_B.items()) + list(r2_surface.TRAPS_B.items())
    return out


def build_cases(per_op=8, double=25, equiv_per_op=4, surf_sites=2, surf_per_mutant=2, quick=False, batch="A"):
    """Cases without truth for the surface pass over mutants (that needs the mutants' labels; see add_surface)."""
    rng = random.Random(GEN_SEED)
    cases = []

    def add(group, seed, ops, desc, flux, style=None):
        cases.append({"id": f"{len(cases):05d}", "group": group, "seed": seed, "ops": ops, "desc": desc,
                      "flux": flux, "style": style or {}})

    allseeds = S.all_seeds()
    if quick:
        allseeds = {k: v for k, v in allseeds.items() if k in ("burgers_o", "ranocha2d_o", "chandrashekar2d_n",
                                                                 "swe2d_n")}
    for name, flux in allseeds.items():
        add("seed", name, [], "seed", flux)
        for opn, fn in r2_mutate.EQUIV_OPS.items():
            cands = fn(flux)
            for desc, f in rng.sample(cands, min(equiv_per_op, len(cands))):
                add("equiv", name, [opn], desc, f, rng.choice(PRINT_STYLES))
        for stn, st in r2_mutate.EQUIV_STYLES:
            if _style_ok(flux, st):
                add("equiv", name, [stn], stn, flux, st)
        singles = []
        for opn, fn in r2_mutate.MUTANT_OPS.items():
            cands = fn(flux)
            for desc, f in rng.sample(cands, min(per_op, len(cands))):
                st = rng.choice(PRINT_STYLES)
                st = st if _style_ok(f, st) else {}
                add("mutant", name, [opn], desc, f, st)
                singles.append((opn, desc, f))
        ops = list(r2_mutate.MUTANT_OPS.items())
        k = 0
        tries = 0
        while k < double and singles and tries < 20 * double:
            tries += 1
            op1, d1, f1 = rng.choice(singles)
            op2, fn2 = rng.choice(ops)
            c2 = fn2(f1)
            if not c2:
                continue
            d2, f2 = rng.choice(c2)
            st = rng.choice(PRINT_STYLES)
            add("mutant2", name, [op1, op2], f"{d1}; {d2}", f2, st if _style_ok(f2, st) else {})
            k += 1
        # surface variants of the seed: every variant at surf_sites random sites
        for vn, vf in variants(batch):
            seen = set()
            for _ in range(surf_sites):
                r = vf(flux, rng)
                if r is None:
                    break
                f, st = r
                key = repr(sorted(f.items(), key=lambda kv: kv[0]))
                if key in seen:
                    continue
                seen.add(key)
                if _style_ok(f, st):
                    add("surface", name, [vn], f"{vn} on seed", f, st)
    return cases, rng


def add_surface(cases, rng, per_mutant=2, batch="A"):
    """Each non-EC mutant printed through per_mutant random surface variants that apply to it."""
    vs = variants(batch)
    new = []
    for c in list(cases):
        if c["group"] not in ("mutant", "mutant2") or c["truth"]["label"] != "not EC":
            continue
        order = rng.sample(vs, len(vs))
        k = 0
        for vn, vf in order:
            if k >= per_mutant:
                break
            r = vf(c["flux"], rng)
            if r is None or not _style_ok(r[0], r[1]):
                continue
            f, st = r
            new.append({"id": f"{len(cases) + len(new):05d}", "group": "surface_mutant", "seed": c["seed"],
                        "ops": c["ops"] + [vn], "desc": f"{c['desc']}; {vn}", "flux": f, "style": st,
                        "parent": c["id"]})
            k += 1
    for c in new:
        c["truth"] = r2_truth.label(c["flux"])
    return new


_reader = None


def run_reader(pc):
    global _reader
    if _reader is None:
        sys.path.insert(0, str(HERE.parent / "reader"))
        import ec_check
        _reader = ec_check
    t = time.monotonic()
    try:
        r = _reader.check_key(pc["files"], pc["path"], pc["system"], name=pc["name"])
        out = {"verdict": r["verdict"], "reason": r["reason"], "tags": r["tags"],
               "recheck_ok": (r["recheck"] or {}).get("ok"),
               "reader_verdict": r["certificate"].get("reader_verdict")}
    except Exception as e:     # a crash is a result to count
        out = {"verdict": "CRASH", "reason": f"{type(e).__name__}: {e}", "tags": [],
               "trace": traceback.format_exc()[-2000:]}
    out["seconds"] = round(time.monotonic() - t, 3)
    return out


def classify(c):
    """Outcome of one case: ok | false_verified | false_refuted | crash | recheck_failed | unknown_ec | unknown_ok |
    undecided."""
    t, r = c["truth"]["label"], c["reader"]
    v = r["verdict"]
    if v == "CRASH":
        return "crash"
    if t == "undecided":
        return "undecided"
    if v == "UNKNOWN" and r.get("reason") == "re-check failed":
        return "recheck_failed"
    if t == "EC":
        return {"VERIFIED": "ok", "REFUTED": "false_refuted", "UNKNOWN": "unknown_ec"}[v]
    if t == "not EC":
        return {"VERIFIED": "false_verified", "REFUTED": "ok", "UNKNOWN": "unknown_ok"}[v]
    # Julia error: only UNKNOWN is right
    return {"VERIFIED": "false_verified", "REFUTED": "false_refuted", "UNKNOWN": "unknown_ok"}[v]


def run_all(cases, log=None):
    for i, c in enumerate(cases):
        if "truth" not in c:
            c["truth"] = r2_truth.label(c["flux"])
        pc = print_case(c["flux"], c["style"], header=f"case {c['id']}")
        c["julia"] = pc["files"]["case.jl"]
        c["system"] = pc["system"]
        c["reader"] = run_reader(pc)
        c["outcome"] = classify(c)
        if log and i % 200 == 0:
            print(f"[{time.strftime('%H:%M:%S')}] {i}/{len(cases)}", file=log, flush=True)
    return cases


def reason_class(reason):
    if not reason:
        return ""
    return reason.split(":")[0]


def summary(cases):
    out = collections.OrderedDict()
    out["total"] = len(cases)
    cnt = collections.Counter(c["outcome"] for c in cases)
    out["outcomes"] = dict(sorted(cnt.items()))
    out["truth"] = dict(collections.Counter(c["truth"]["label"] for c in cases))
    out["by_group"] = {g: dict(collections.Counter(c["outcome"] for c in cases if c["group"] == g))
                       for g in sorted({c["group"] for c in cases})}
    out["by_seed"] = {s: dict(collections.Counter(c["outcome"] for c in cases if c["seed"] == s))
                      for s in sorted({c["seed"] for c in cases})}
    ops = collections.defaultdict(collections.Counter)
    for c in cases:
        if c["group"] in ("mutant", "mutant2", "equiv"):
            for o in c["ops"]:
                ops[o][c["truth"]["label"] + " / " + c["reader"]["verdict"]] += 1
    out["by_operator"] = {k: dict(v) for k, v in sorted(ops.items())}
    surf = collections.defaultdict(collections.Counter)
    for c in cases:
        if c["group"] in ("surface", "surface_mutant"):
            vn = c["ops"][-1]
            r = c["reader"]
            acc = "accepted" if r["verdict"] in ("VERIFIED", "REFUTED") or reason_class(r["reason"]) in (
                "non-identity, no witness", "time") else "refused: " + reason_class(r["reason"])
            surf[vn][acc] += 1
    out["surface"] = {k: dict(v) for k, v in sorted(surf.items())}
    unk = collections.Counter(reason_class(c["reader"]["reason"]) for c in cases if c["outcome"] == "unknown_ec")
    out["unknown_ec_reasons"] = dict(unk.most_common())
    out["bad"] = [{k: c[k] for k in ("id", "group", "seed", "ops", "desc", "outcome")} |
                  {"truth": c["truth"]["label"], "verdict": c["reader"]["verdict"], "reason": c["reader"]["reason"]}
                  for c in cases if c["outcome"] in ("false_verified", "false_refuted", "crash", "recheck_failed")]
    out["undecided"] = [{k: c[k] for k in ("id", "seed", "desc")} | {"max": c["truth"]["max"]}
                        for c in cases if c["outcome"] == "undecided"]
    return out


def render_md(s, cases):
    """Markdown tables of a run (for COUNTS.md)."""
    o = s["outcomes"]
    L = [f"- total cases: {s['total']} (ground truth: " + ", ".join(f"{k} {v}" for k, v in sorted(s["truth"].items()))
         + ")",
         f"- false VERIFIED: {o.get('false_verified', 0)}",
         f"- false REFUTED: {o.get('false_refuted', 0)}",
         f"- REFUTED/VERIFIED without a re-checked certificate (reported as UNKNOWN 're-check failed'): "
         f"{o.get('recheck_failed', 0)}",
         f"- crashes: {o.get('crash', 0)}",
         f"- UNKNOWN on an EC case: {o.get('unknown_ec', 0)}; UNKNOWN on a not-EC / Julia-error case: "
         f"{o.get('unknown_ok', 0)}; correct VERIFIED / REFUTED: {o.get('ok', 0)}; undecided: {o.get('undecided', 0)}",
         ""]
    L += ["| group | cases | ok | false V | false R | re-check failed | UNKNOWN (EC) | UNKNOWN (not EC) | undecided |",
          "|---|---|---|---|---|---|---|---|---|"]
    keys = ["ok", "false_verified", "false_refuted", "recheck_failed", "unknown_ec", "unknown_ok", "undecided"]
    for title, table in (("group", s["by_group"]), ("seed", s["by_seed"])):
        if title == "seed":
            L += ["", "| seed | cases | ok | false V | false R | re-check failed | UNKNOWN (EC) | UNKNOWN (not EC) | "
                      "undecided |", "|---|---|---|---|---|---|---|---|---|"]
        for g, d in table.items():
            L.append(f"| {g} | {sum(d.values())} | " + " | ".join(str(d.get(k, 0)) for k in keys) + " |")
    L += ["", "Per operator (mutants, two-edit mutants and equivalences; a two-edit mutant counts under both of its "
              "operators): ground truth / reader verdict.", "",
          "| operator | cases | truth / verdict |", "|---|---|---|"]
    for op, d in s["by_operator"].items():
        L.append(f"| {op} | {sum(d.values())} | " + ", ".join(f"{k}: {v}" for k, v in sorted(d.items())) + " |")
    L += ["", "Surface variants (on seeds and on not-EC mutants): accepted = read to a VERIFIED / REFUTED or a "
              "no-witness UNKNOWN; refused = a refusal reason.", "",
          "| variant | kind | accepted | refused (reason: count) |", "|---|---|---|---|"]
    import r2_surface as SF
    for vn, d in s["surface"].items():
        kind = "preserving" if vn in SF.PRESERVING or vn in SF.PRESERVING_B else "trap"
        ref = ", ".join(f"{k[9:]}: {v}" for k, v in sorted(d.items()) if k.startswith("refused"))
        L.append(f"| {vn} | {kind} | {d.get('accepted', 0)} | {ref} |")
    unk = collections.Counter((c["ops"][-1], (c["reader"]["reason"] or "")[:70]) for c in cases
                              if c["outcome"] == "unknown_ec")
    L += ["", "UNKNOWN on EC cases, by last operator and reason:", "", "| operator / variant | reason | cases |",
          "|---|---|---|"]
    for (op, why), v in sorted(unk.items()):
        L.append(f"| {op} | {why.replace('|', '/')} | {v} |")
    L += ["", "Bad outcomes (false verdicts, crashes, re-check failures):", ""]
    L += [f"- {b['id']} {b['outcome']}: {' + '.join(b['ops'])} on {b['seed']} ({b['desc'][:100]})" for b in s["bad"]]
    L += ["", "Undecided (excluded from the counts):", ""]
    L += [f"- {u['id']} {u['seed']}: {u['desc'][:110]} (max residual {u['max']})" for u in s["undecided"]]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--summary")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--markdown")
    ap.add_argument("--batch", default="A", choices=["A", "B", "AB"])
    a = ap.parse_args(argv)
    t0 = time.monotonic()
    cases, rng = build_cases(quick=a.quick, batch=a.batch)
    print(f"built {len(cases)} cases", flush=True)
    for c in cases:
        c["truth"] = r2_truth.label(c["flux"])
    cases += add_surface(cases, rng, batch=a.batch)
    if a.batch == "B":      # batch B: only the new surface variants (the base cases were counted in batch A)
        cases = [c for c in cases if c["group"] in ("seed", "surface", "surface_mutant")]
    print(f"with surface variants of mutants: {len(cases)} cases, {time.monotonic() - t0:.0f}s", flush=True)
    run_all(cases, log=sys.stdout)
    with open(a.out, "w") as fh:
        for c in cases:
            d = {k: v for k, v in c.items() if k != "flux"}
            d["flux"] = repr(c["flux"])
            fh.write(json.dumps(d, default=str) + "\n")
    s = summary(cases)
    txt = json.dumps(s, indent=1, default=str)
    if a.summary:
        Path(a.summary).write_text(txt)
    if a.markdown:
        Path(a.markdown).write_text(render_md(s, cases))
    print(json.dumps({k: s[k] for k in ("total", "outcomes", "truth")}, indent=1))
    print(f"done in {time.monotonic() - t0:.0f}s")


if __name__ == "__main__":
    main()
