"""s13.5 (ii) and (ii'): run every fixture under false_accept/ and equivalent/ through the recogniser and compare
with its committed EXPECTED. Used by run_soundness.py.

(ii) a fixture passes iff the verdict equals EXPECTED['verdict'], the class equals EXPECTED['class'] (REJECTED),
the detail contains EXPECTED['detail'] where given, and the site is the line of the fixture marked with
EXPECTED['site_marker'] (None: the rejection has no raise site, as for h-dependent coefficients). A FALSE ACCEPT is a
fixture of (ii) read as RK-FORM: the STOP RULE.
(ii') a fixture passes iff it is RK-FORM with exactly the committed A, b, c; anything else trips the STOP RULE."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def load(path):
    spec = importlib.util.spec_from_file_location(os.path.splitext(os.path.basename(path))[0], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def files(sub):
    d = os.path.join(HERE, sub)
    return sorted(os.path.join(d, n) for n in os.listdir(d) if n.endswith(".py"))


def marker_site(path, marker):
    if marker is None:
        return None
    lines = [i for i, line in enumerate(open(path).read().splitlines(), 1) if marker in line and "#" in line
             and "EXPECTED = " not in line]
    assert len(lines) == 1, (path, lines)
    return f"{os.path.abspath(path)}:{lines[0]}"


def rel(site):
    if site is None:
        return None
    return os.path.relpath(site, ROOT) if site.startswith(ROOT) else site


def run_false_accept():
    from physverify.stepmap.recognise import RK_FORM, recognise
    rows = []
    for p in files("false_accept"):
        m = load(p)
        exp = m.EXPECTED
        r = recognise(m.step, m.CONTRACT, m.SHAPE, verdicts=False)
        want_site = marker_site(p, exp.get("site_marker"))
        checks = {"verdict": r["verdict"] == exp["verdict"],
                  "class": r.get("class") == exp.get("class"),
                  "detail": exp.get("detail") is None or exp["detail"] in (r.get("detail") or ""),
                  "site": r.get("site") == want_site}
        rows.append({"fixture": os.path.relpath(p, ROOT), "expected": {**exp, "site": rel(want_site)},
                     "got": {"verdict": r["verdict"], "class": r.get("class"), "op": r.get("op"),
                             "site": rel(r.get("site")), "detail": r.get("detail"),
                             "origin": r.get("origin") and {**r["origin"], "site": rel(r["origin"]["site"])},
                             "continuation": r.get("continuation"), "problems": r.get("problems")},
                     "checks": checks, "pass": all(checks.values()), "false_accept": r["verdict"] == RK_FORM})
    return rows


def run_equivalent():
    from physverify.stepmap.recognise import attach_verdicts, recognise
    rows = []
    for p in files("equivalent"):
        m = load(p)
        exp = m.EXPECTED
        r = recognise(m.step, m.CONTRACT, m.SHAPE, verdicts=False)
        ok = r["verdict"] == exp["verdict"] and all(r.get(k) == exp[k] for k in ("A", "b", "c"))
        if r["verdict"] in ("RK-FORM", "AFFINE-BUT-INCONSISTENT"):
            attach_verdicts(r)
        rows.append({"fixture": os.path.relpath(p, ROOT), "expected": exp,
                     "got": {k: r.get(k) for k in ("verdict", "A", "b", "c", "c_note", "class", "op", "error",
                                                   "problems", "rk_round2")},
                     "pass": ok})
    return rows


# ---------------------------------------------------------------- Julia (julia/*, same EXPECTED as the Python files)

JL = os.path.join(HERE, "julia")


def jl_files(sub):
    d = os.path.join(JL, sub)
    return sorted(os.path.join(d, n) for n in os.listdir(d) if n.endswith(".jl"))


def expected_jl():
    import json
    return json.load(open(os.path.join(JL, "EXPECTED.json")))


def run_julia(traces):
    """(ii) and (ii') rows for the Julia fixtures from the traces julia/run_probe.jl wrote (TRACES.jsonl), with the
    same checks as run_false_accept / run_equivalent."""
    import julia_traces
    from physverify.stepmap.recognise import RK_FORM, attach_verdicts
    exp_all = expected_jl()
    res = julia_traces.results(traces, verdicts=False)
    fa, eq = [], []
    for sub, rows in (("false_accept", fa), ("equivalent", eq)):
        for p in jl_files(sub):
            exp = exp_all[f"{sub}/{os.path.basename(p)}"]
            r = res.get(os.path.abspath(p))
            if r is None:
                rows.append({"fixture": os.path.relpath(p, ROOT), "expected": exp, "got": None, "pass": False,
                             "false_accept": False, "note": "no trace"})
                continue
            if sub == "false_accept":
                want_site = marker_site(p, exp.get("site_marker"))
                checks = {"verdict": r["verdict"] == exp["verdict"],
                          "class": r.get("class") == exp.get("class"),
                          "detail": exp.get("detail") is None or exp["detail"] in (r.get("detail") or ""),
                          "site": r.get("site") == want_site}
                rows.append({"fixture": os.path.relpath(p, ROOT), "expected": {**exp, "site": rel(want_site)},
                             "got": {"verdict": r["verdict"], "class": r.get("class"), "op": r.get("op"),
                                     "site": rel(r.get("site")), "detail": r.get("detail"),
                                     "origin": r.get("origin") and {**r["origin"],
                                                                    "site": rel(r["origin"]["site"])},
                                     "continuation": r.get("continuation"), "problems": r.get("problems")},
                             "checks": checks, "pass": all(checks.values()), "false_accept": r["verdict"] == RK_FORM})
            else:
                ok = r["verdict"] == exp["verdict"] and all(r.get(k) == exp[k] for k in ("A", "b", "c"))
                if r["verdict"] in ("RK-FORM", "AFFINE-BUT-INCONSISTENT"):
                    attach_verdicts(r)
                rows.append({"fixture": os.path.relpath(p, ROOT), "expected": exp,
                             "got": {k: r.get(k) for k in ("verdict", "A", "b", "c", "c_note", "class", "op",
                                                           "error", "problems", "rk_round2")},
                             "pass": ok})
    return fa, eq
