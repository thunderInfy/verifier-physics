"""Round 6: the probe of the 23 round 5 claims, first run against the rerun (PREREG_R6_SAMPLE.md, 2026-12-08 entry
"interpreter deviation found after the round 5 claims probe").

    uv run python benchmark/claims_r6/rerun_compare_r6.py [--first DIR] [--rerun DIR]

The first run (venv-py on CPython 3.12.15) is archived in benchmark/claims_r6/run_r6_first/, the rerun (the result
of record, venv-py on 3.12.3) in benchmark/claims_r6/run_r6/. Each is read by m3_r6.build (unchanged, imported), and
per claim the fields the entry fixes are compared: verdict, cause, reached (run_r5.outcome_of), probe-ran reached.
Writes RERUN_COMPARE_R6.{json,md}: "agree on all 23" or every differing claim with both outcomes.

The entry fixes in advance that a disagreement is stated in the first paragraph of REPORT_R6_M3.md. m3_r6.py is
frozen, so this is the hook: when any claim differs, `--report` (run after m3_r6.py) puts one sentence naming the
differing claims and pointing to RERUN_COMPARE_R6.md at the start of the report's first paragraph; no number of
the generated report is touched. When all agree, the report is left as m3_r6.py wrote it.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FIRST = os.path.join(HERE, "run_r6_first")
RERUN = os.path.join(HERE, "run_r6")
OUT_JSON = os.path.join(HERE, "RERUN_COMPARE_R6.json")
OUT_MD = os.path.join(HERE, "RERUN_COMPARE_R6.md")
REPORT_MD = os.path.join(HERE, "REPORT_R6_M3.md")
FIELDS = ("verdict", "cause", "reached", "probe_ran_reached")


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def measures(run):
    """m3_r6.build on the RUN's state.json, the committed manifest and baseline."""
    m3 = _load("m3_r6_for_rerun_compare", os.path.join(HERE, "m3_r6.py"))
    D = m3.D
    state = json.load(open(os.path.join(run, "state.json")))
    doc = m3.build(state, json.load(open(D.MANIFEST_RUN)), json.load(open(D.BASELINE)), run)
    return doc


def compare(first_claims, rerun_claims):
    """[(claim, {field: (first, rerun)})] for every claim whose FIELDS differ; raises if the claim lists differ."""
    a = {c["claim"]: c for c in first_claims}
    b = {c["claim"]: c for c in rerun_claims}
    if list(a) != list(b):
        raise SystemExit(f"the two runs list different claims: {sorted(set(a) ^ set(b))}")
    out = []
    for ck in a:
        d = {f: (a[ck][f], b[ck][f]) for f in FIELDS if a[ck][f] != b[ck][f]}
        if d:
            out.append((ck, d))
    return out


def trace_compare(first, rerun):
    """{trace path under w/: [record fields that differ]} for the probe traces of both runs (line by line); the
    path set and line counts must agree. Paths of files ('file') name the worktree a run was made from."""
    def traces(run):
        out = {}
        for base, _, files in os.walk(os.path.join(run, "w")):
            for n in files:
                if n == "trace.jsonl":
                    out[os.path.relpath(os.path.join(base, n), run)] = open(os.path.join(base, n)).read().splitlines()
        return out
    a, b = traces(first), traces(rerun)
    if sorted(a) != sorted(b):
        raise SystemExit(f"the two runs have different trace files: {sorted(set(a) ^ set(b))}")
    out = {}
    for k in sorted(a):
        if len(a[k]) != len(b[k]):
            out[k] = [f"(lines {len(a[k])} / {len(b[k])})"]
            continue
        fields = set()
        for x, y in zip(a[k], b[k]):
            if x != y:
                X, Y = json.loads(x), json.loads(y)
                fields |= {f for f in set(X) | set(Y) if X.get(f) != Y.get(f)}
        out[k] = sorted(fields)
    return out


def disagreement_sentence(diffs, n):
    names = ", ".join(ck for ck, _ in diffs)
    return (f"The rerun on the corrected environment (the result of record) and the first run differ on "
            f"{len(diffs)} of {n} claims ({names}); both outcomes are listed in RERUN_COMPARE_R6.md. ")


def build(first=FIRST, rerun=RERUN):
    a, b = measures(first), measures(rerun)
    diffs = compare(a["claims"], b["claims"])
    n = len(b["claims"])
    rows = []
    for ca, cb in zip(a["claims"], b["claims"]):
        rows.append({"claim": ca["claim"], "key": ca["key"],
                     "first": {f: ca[f] for f in FIELDS}, "rerun": {f: cb[f] for f in FIELDS},
                     "agree": all(ca[f] == cb[f] for f in FIELDS)})
    tot = lambda d: {"m3": d["m3"]["k"], "m3p_a": d["m3p_a"]["k"], "m3p_b": d["m3p_b"]["k"],  # noqa: E731
                     "gate_a": d["gate_a"]["passes"], "gate_b": d["gate_b"]["passes"]}
    gates = {}
    for label, run in (("first", first), ("rerun", rerun)):
        g = json.load(open(os.path.join(run, "gate_r6.json")))
        gates[label] = {k: g.get(k) for k in ("ok", "items", "verdict_changes", "differences")}
    return {"what": "round 6 probe of the 23 round 5 claims: first run (venv-py on 3.12.15) against the rerun on the "
                    "corrected environment (venv-py on 3.12.3), per claim (benchmark/claims_r6/rerun_compare_r6.py)",
            "fields": list(FIELDS), "n": n, "agree_all": not diffs,
            "differences": [{"claim": ck, **{f: {"first": x, "rerun": y} for f, (x, y) in d.items()}}
                            for ck, d in diffs],
            "totals": {"first": tot(a), "rerun": tot(b)}, "gates": gates, "claims": rows,
            "traces": trace_compare(first, rerun),
            "inputs": {os.path.relpath(p, ROOT): _sha(p) for p in (
                os.path.join(first, "state.json"), os.path.join(rerun, "state.json"),
                os.path.join(first, "gate_r6.json"), os.path.join(rerun, "gate_r6.json"),
                os.path.join(HERE, "m3_r6.py"), os.path.abspath(__file__))}}


def _yn(x):
    return "yes" if x is True else "no" if x is False else ("-" if x is None else str(x).replace("|", "\\|"))


def markdown(doc):
    t = doc["totals"]
    L = ["# Round 6: first probe run against the rerun (RERUN_COMPARE_R6)", "",
         "Generated by `benchmark/claims_r6/rerun_compare_r6.py`; do not edit by hand. PREREG_R6_SAMPLE.md, entry of "
         "2026-12-08 \"interpreter deviation found after the round 5 claims probe\": the rerun is the result of "
         "record; the first run is kept in `run_r6_first/`.", ""]
    if doc["agree_all"]:
        L.append(f"**Agree on all {doc['n']}** claims (verdict, cause, reached, probe-ran reached).")
    else:
        L.append(f"**Differ on {len(doc['differences'])} of {doc['n']}** claims; the rerun stands:")
        L += [""] + [f"- {d['claim']}: " + "; ".join(f"{f} first {_yn(d[f]['first'])}, rerun {_yn(d[f]['rerun'])}"
                                                  for f in doc["fields"] if f in d) for d in doc["differences"]]
    L += ["", "| run | 13.5 gate | M3 | M3p (a) | M3p (b) | gate on (a) | gate on (b) |", "|---|---|---|---|---|---|---|"]
    for k in ("first", "rerun"):
        g = doc["gates"][k]
        L.append(f"| {k} | {'ok' if g['ok'] else 'DIFFERENCES'} {g['items']} / {g['verdict_changes']} | "
                 f"{t[k]['m3']} | {t[k]['m3p_a']} | {t[k]['m3p_b']} | {_yn(t[k]['gate_a'])} | {_yn(t[k]['gate_b'])} |")
    tr = doc["traces"]
    only_file = sum(1 for v in tr.values() if set(v) <= {"file"})
    L += ["", f"Probe traces (`w/*/0/trace.jsonl`, record by record): {only_file} of {len(tr)} equal apart from the "
          "'file' field (the adapter's path, which names the worktree each run was made from)."]
    L += [f"- `{k}`: differs in {', '.join(v)}" for k, v in tr.items() if not set(v) <= {"file"}]
    L += ["", "## Claim by claim", "",
          "| claim | verdict (first / rerun) | cause (first / rerun) | reached | probe-ran reached | agree |",
          "|---|---|---|---|---|---|"]
    for r in doc["claims"]:
        a, b = r["first"], r["rerun"]
        L.append(f"| {r['claim']} | {_yn(a['verdict'])} / {_yn(b['verdict'])} | {_yn(a['cause'])} / {_yn(b['cause'])} | "
                 f"{_yn(a['reached'])} / {_yn(b['reached'])} | {_yn(a['probe_ran_reached'])} / "
                 f"{_yn(b['probe_ran_reached'])} | {'yes' if r['agree'] else 'NO'} |")
    L += ["", "## Inputs (sha256)", ""] + [f"- `{p}` `{s}`" for p, s in doc["inputs"].items()]
    return "\n".join(L) + "\n"


def mark_report(doc, report=REPORT_MD):
    """The hook (module docstring): with any difference, the disagreement opens the report's first paragraph."""
    if doc["agree_all"]:
        return False
    text = open(report, encoding="utf-8").read()
    lines = text.split("\n")
    i = next(i for i, l in enumerate(lines) if l.startswith("PIN: ")) + 2     # the first paragraph (render_md)
    s = disagreement_sentence([(d["claim"], None) for d in doc["differences"]], doc["n"])
    if not lines[i].startswith(s):
        lines[i] = s + lines[i]
    with open(report, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--first", default=FIRST)
    ap.add_argument("--rerun", default=RERUN)
    ap.add_argument("--report", action="store_true", help="mark REPORT_R6_M3.md when any claim differs")
    a = ap.parse_args(argv)
    doc = build(a.first, a.rerun)
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    with open(OUT_MD, "w", encoding="utf-8") as fh:
        fh.write(markdown(doc))
    print(markdown(doc))
    if a.report:
        print("REPORT_R6_M3.md marked" if mark_report(doc) else "REPORT_R6_M3.md left as generated (all agree)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
