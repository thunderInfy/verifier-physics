"""Round 7 anuga COMPUTED-TRANSCRIBED, step 4: the negative controls of the branch-rule entry (PREREG_R7.md, "how the
exact-type run decides branches in the transcription"), item 5, and two positive toys. Writes CONTROLS_R7.{json,md}.

Each toy is a step map probed exactly as the claims are: physverify.stepmap.recognise.collect + analyse (unchanged),
the state in valued forms (valued_forms_r7.valued_step), the toy's helper given as SOURCE TEXT and run through
valued_forms_r7.instrument, like the anuga transcriptions. Toy inputs (fixed here, before any claim run): y' =
lam*y + mu*t with lam = -1/2, mu = 1/4 (the PHASE_A_R7 right-hand side); 2 components; initial values per toy below.

Controls (item 5), each run with the rules on (the claim configuration) and with the rule it tests switched off:
  (i)  ARMS_DIFFER: `cv[k] + timestep * eu[k] if cv[k] == 0 else cv[k] + 2 * timestep * eu[k]` at y0 = (1/2, 3/4):
       a value-decided comparison whose arms give different forms. Rules on: must be NO GRADE. Arm rule off: the
       value-selected arm is read as the table (b = [2]) and graded: the control would fail, so it tests something.
  (ii) VALUE_ZERO: `cv[k] + timestep * eu[k] + (bk[0] - bk[1]) / bk[k]` at y0 = (1/2, 1/2): the numerator
       y[0] - y[1] evaluates to 0 at the probed inputs but is not structurally 0. Rules on: NO GRADE (a division by a
       form is nonlinear) or the right form, never a silent 0. Structural-zero rule off (value-zero numerators read as
       0): a silent 0 and an Euler table, graded: the control would fail.
Positive toys (not item 5; they show the rules do not block what they should allow):
  STRUCT_ZERO: the 631 shape, `s[k] = 0 if cv[k] == 0 else s[k] / cv[k]` with s = 0, then `cv[k] += timestep * eu[k]`,
       y0 = (0, 1/2): arms identical (0 and the structural 0 / form), graded as Euler.
  CONST_CMP: `d = 1 - timestep * s[k]`, `if d <= 0: err = -1 else: cv[k] /= d` with s = 0 (the 637-641 shape): a
       constant-form comparison only, graded as Euler.

Commands
  uv run python controls_r7.py run          writes CONTROLS_R7.{json,md}
  uv run python controls_r7.py --check      re-runs every control and compares with the JSON; the MD is its render
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [HERE, ROOT]

import numpy as np  # noqa: E402

import valued_forms_r7 as VF  # noqa: E402

OUT_JSON = os.path.join(HERE, "CONTROLS_R7.json")
OUT_MD = os.path.join(HERE, "CONTROLS_R7.md")
SCHEMA = "anuga-ct-controls-r7/1"
LAM, MU = Fraction(-1, 2), Fraction(1, 4)

TOYS = {
    "ARMS_DIFFER": {
        "control": "(i)", "rule": "arm_rule", "y0": [Fraction(1, 2), Fraction(3, 4)],
        "source": '''def _toy(N, timestep, cv, eu, s, bk):
    for k in range(N):
        cv[k] = cv[k] + timestep * eu[k] if cv[k] == 0 else cv[k] + 2 * timestep * eu[k]
    return 0
''',
        "expect_on": "NO GRADE"},
    "VALUE_ZERO": {
        "control": "(ii)", "rule": "structural_zero", "y0": [Fraction(1, 2), Fraction(1, 2)],
        "source": '''def _toy(N, timestep, cv, eu, s, bk):
    for k in range(N):
        cv[k] = cv[k] + timestep * eu[k] + (bk[0] - bk[1]) / bk[k]
    return 0
''',
        "expect_on": "NO GRADE or the right form"},
    "STRUCT_ZERO": {
        "control": None, "rule": None, "y0": [Fraction(0), Fraction(1, 2)],
        "source": '''def _toy(N, timestep, cv, eu, s, bk):
    for k in range(N):
        x = cv[k]
        s[k] = 0 if x == 0 else s[k] / x
        cv[k] += timestep * eu[k]
    return 0
''',
        "expect_on": "GRADE (Euler)"},
    "CONST_CMP": {
        "control": None, "rule": None, "y0": [Fraction(1, 4), Fraction(-1, 2)],
        "source": '''def _toy(N, timestep, cv, eu, s, bk):
    err = 0
    for k in range(N):
        cv[k] += timestep * eu[k]
        d = 1 - timestep * s[k]
        if d <= 0:
            err = -1
        else:
            cv[k] /= d
    return err
''',
        "expect_on": "GRADE (Euler)"},
}
EULER = {"A": [["0"]], "b": ["1"], "c": ["0"]}


def rhs_value(t, vals):
    out = np.empty(vals.shape, dtype=object)
    for idx in np.ndindex(*vals.shape):
        out[idx] = LAM * vals[idx] + MU * t
    return out


def run_toy(name: str, rules=None) -> dict:
    from physverify.stepmap.recognise import analyse, attach_verdicts, collect
    toy = TOYS[name]
    fn = VF.instrument("_toy", toy["source"])

    def inner(t, y, h, f):
        k = f(t, y)
        cv = np.array(list(y.a), dtype=object)
        eu = np.array(list(k.a), dtype=object)
        bk = cv.copy()
        s = np.zeros(len(cv), dtype=object)
        fn(len(cv), h, cv, eu, s, bk)
        return cv

    ctxs = []
    step = VF.valued_step(inner, lambda idx: toy["y0"][idx[0]], rhs_value, fns=(fn,), rules=rules, ctxs=ctxs)
    trace = collect(step, (2,))
    res = analyse(trace, "state")
    if res.get("verdict") == "RK-FORM":
        attach_verdicts(res)
    summ = VF.summary(ctxs)
    ok, why = VF.gradable(res, summ)
    table = {k: res.get(k) for k in ("A", "b", "c")} if res.get("verdict") in ("RK-FORM",
                                                                                  "AFFINE-BUT-INCONSISTENT") else None
    return {"toy": name, "rules": dict(VF.RULES_DEFAULT, **(rules or {})),
            "outcome": "GRADE" if ok else "NO GRADE", "why": why,
            "probe_verdict": res.get("verdict"), "probe_class": res.get("class"), "probe_op": res.get("op"),
            "table": table, "table_is_euler": table == EULER,
            "silent_zero_divisions": [d for d in summ["divisions"] if "value-zero" in d["result"]],
            "structural_zero_divisions": len([d for d in summ["divisions"] if d["numerator"] == "structural 0"]),
            "comparisons": summ["counts"],
            "value_decided": [{k: r[k] for k in ("op", "branch", "arms_identical", "arm_true", "arm_false",
                                                 "arm_note")} for r in summ["value_decided"]],
            "lockstep": summ["lockstep"]}


def judge(name: str, on: dict, off: dict | None) -> dict:
    toy = TOYS[name]
    if name == "ARMS_DIFFER":
        on_ok = on["outcome"] == "NO GRADE" and not on["value_decided"][0]["arms_identical"]
        off_fails = off["outcome"] == "GRADE"
    elif name == "VALUE_ZERO":
        on_ok = (on["outcome"] == "NO GRADE" or on["table_is_euler"]) and not on["silent_zero_divisions"]
        off_fails = off["outcome"] == "GRADE" and bool(off["silent_zero_divisions"])
    else:
        return {"toy": name, "control": None, "expect": toy["expect_on"],
                "behaves": on["outcome"] == "GRADE" and on["table_is_euler"]}
    return {"toy": name, "control": toy["control"], "rule": toy["rule"], "expect": toy["expect_on"],
            "behaves_with_rules_on": on_ok, "fails_with_rule_off": off_fails, "behaves": on_ok and off_fails}


def build() -> dict:
    runs, verdicts = [], []
    for name, toy in TOYS.items():
        on = run_toy(name)
        runs.append(on)
        off = None
        if toy["rule"]:
            off = run_toy(name, {toy["rule"]: False})
            runs.append(off)
        verdicts.append(judge(name, on, off))
    with open(os.path.join(HERE, "valued_forms_r7.py"), "rb") as fh:
        import hashlib
        vf_sha = hashlib.sha256(fh.read()).hexdigest()
    return {"schema": SCHEMA, "valued_forms_sha256": vf_sha,
            "toys": {n: {k: (v if not isinstance(v, list) else [str(x) for x in v]) for k, v in t.items()}
                     for n, t in TOYS.items()},
            "runs": runs, "verdicts": verdicts,
            "all_controls_behave": all(v["behaves"] for v in verdicts)}


def dumps(doc) -> str:
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False, default=str) + "\n"


def render_md(doc: dict) -> str:
    L = ["# CONTROLS_R7: negative controls of the branch-rule entry (item 5)", "",
         "Generated by `controls_r7.py run`; `--check` re-runs them. Rules: PREREG_R7.md, 2026-12-09 entry \"how the "
         "exact-type run decides branches in the transcription\", items 1-5. Probe: physverify.stepmap.recognise "
         "collect + analyse (unchanged) on valued forms (valued_forms_r7.py, sha256 "
         f"`{doc['valued_forms_sha256'][:16]}...`).", "",
         f"**All controls behave as stated: {doc['all_controls_behave']}.**", "",
         "| toy | control | expected (rules on) | rules on | rule switched off | behaves |", "|---|---|---|---|---|---|"]
    for v in doc["verdicts"]:
        on = next(r for r in doc["runs"] if r["toy"] == v["toy"] and all(r["rules"].values()))
        off = next((r for r in doc["runs"] if r["toy"] == v["toy"] and not all(r["rules"].values())), None)
        offs = (f"{v['rule']} off: {off['outcome']} ({off['why']}); table {off['table']}"
                + (f"; silent zeros {len(off['silent_zero_divisions'])}" if off["silent_zero_divisions"] else "")
                + f"; fails as it should: {v['fails_with_rule_off']}") if off else "-"
        L.append(f"| {v['toy']} | {v['control'] or 'positive'} | {v['expect']} | {on['outcome']} ({on['why']}); "
                 f"probe {on['probe_verdict']}{' ' + str(on['probe_class']) if on['probe_class'] else ''}; table "
                 f"{on['table']} | {offs} | {v['behaves']} |")
    L += ["", "## Toy sources", ""]
    for n, t in doc["toys"].items():
        L += [f"### {n} (y0 = {t['y0']})", "", "```", t["source"].rstrip(), "```", ""]
    L += ["## Value-decided comparisons per run", ""]
    for r in doc["runs"]:
        vd = r["value_decided"]
        L.append(f"- {r['toy']} rules {r['rules']}: comparisons a {r['comparisons']['a']}, b {r['comparisons']['b']}; "
                 + ("; ".join(f"`{x['op']}` -> {x['branch']}, arms identical {x['arms_identical']}"
                              f" (true arm {x['arm_true']}, false arm {x['arm_false']})"
                              + (f" [{x['arm_note']}]" if x["arm_note"] else "") for x in vd[:2])
                    + (f"; ... ({len(vd)} in all)" if len(vd) > 2 else "") if vd else "none")
                 + f"; lockstep ok {r['lockstep']['ok']} ({r['lockstep']['forms_checked']} forms)")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", choices=["run"])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "run":
        doc = json.loads(dumps(build()))
        with open(OUT_JSON, "w") as fh:
            fh.write(dumps(doc))
        with open(OUT_MD, "w") as fh:
            fh.write(render_md(doc))
        print("all controls behave:", doc["all_controls_behave"])
        return 0 if doc["all_controls_behave"] else 1
    if a.check:
        with open(OUT_JSON) as fh:
            doc = json.load(fh)
        ok = True
        with open(OUT_MD) as fh:
            if fh.read() != render_md(doc):
                print("FAIL: the MD is not the render of the JSON")
                ok = False
        if dumps(json.loads(dumps(build()))) != dumps(doc):
            print("FAIL: a fresh run of the controls differs from the JSON")
            ok = False
        if not doc["all_controls_behave"]:
            print("FAIL: a control does not behave as stated")
            ok = False
        print("OK" if ok else "CHECK FAILED")
        return 0 if ok else 1
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
