"""Agreement of the old and the new irk_recheck on every recorded exact stability verdict, plus one planted bug.

    uv run python benchmark/imex_s1/irk_recheck_agreement.py            # writes irk_recheck_agreement.json and .md
    uv run python benchmark/imex_s1/irk_recheck_agreement.py --check    # exit 1 if the files differ from a rerun

OLD = physverify/irk_recheck.py as it was on main before it stopped importing irk.py (2026-12-10), kept verbatim in
irk_recheck_main_f0dd9557.py next to this file (loaded as a module of the physverify package, so its `from . import
irk` is the live irk.py). NEW = physverify/irk_recheck.py now (its algebra is recheck_algebra.py).

SOURCES. Every recorded VERIFIED / REFUTED of an A- or L-stability claim in the repository:
- benchmark/imex_s1/results.json (run 1) and results_run2.json (run 2): irk.a_stable / irk.l_stable on the ladder's
  tables. The records keep key fields, not the verdict dict, so each table is rebuilt by run_ladder.py's own
  transcription (build, mutate, api) and irk.py is run again with its internal re-check switched off (so the dict
  is irk.py's alone); the recomputed verdict, code and key fields must equal the recorded row, else the script stops.
- benchmark/ikraw/out/run_1.json: rk_box.stable. Routes exact_witness / exact_table embed irk.py's verdict dict,
  which rk_box_recheck.recheck_stable hands to irk_recheck: OLD and NEW are run on that recorded dict as stored.
  Routes box_wide and krawczyk are re-checked by irk_box_recheck, not irk_recheck: listed, with no OLD / NEW
  column (irk_box_recheck changed only where its verdict strings come from).
- benchmark/imex_s2 and benchmark/imex_s3 record no stability verdict (IMEX order only); an all-exact IMEX pair's
  imex_order verdict goes through irk_recheck but is not a stability verdict, so it is not listed here.

PLANTED BUGS. A = [[3, -1/2], [4/3, 2]], b = [5, -4] (A-stability fails on the axis: F(t) = -8/3 t + 175/4 t^2)
with irk.p_count patched (1) to return 0, (2) to return 0 on Sturm sequences of degree >= 2 only: irk.py's verdict
with its internal re-check off, then OLD and NEW on that dict.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from physverify import irk, irk_recheck  # noqa: E402


def _load(name, path):
    """A script by path under its own module name (benchmark/ikraw has a run_ladder.py too)."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


run_ladder = _load("imex_s1_run_ladder", HERE / "run_ladder.py")

OLD_FILE = HERE / "irk_recheck_main_f0dd9557.py"
OLD_SHA256 = "2280572a1bdda445d469e8897a12a20daa4187aedee295837703ee4266805d0d"
JSON_OUT = HERE / "irk_recheck_agreement.json"
MD_OUT = HERE / "irk_recheck_agreement.md"
IMEX_S1 = (("benchmark/imex_s1/results.json", run_ladder.OUT),
           ("benchmark/imex_s1/results_run2.json", run_ladder.OUT.parent / "results_run2.json"))
IKRAW = ("benchmark/ikraw/out/run_1.json", ROOT / "benchmark" / "ikraw" / "out" / "run_1.json")
PLANTED = ([["3", "-1/2"], ["4/3", "2"]], ["5", "-4"])


def old_module():
    data = OLD_FILE.read_bytes()
    if hashlib.sha256(data).hexdigest() != OLD_SHA256:
        raise SystemExit(f"{OLD_FILE.name} is not the recorded copy of the old irk_recheck.py")
    spec = importlib.util.spec_from_file_location("physverify._irk_recheck_old", OLD_FILE)
    mod = importlib.util.module_from_spec(spec)
    mod.__package__ = "physverify"
    spec.loader.exec_module(mod)
    return mod


class _NoInternalRecheck:
    """irk._verdict imports irk_recheck and calls recheck; make that call pass so the dict is irk.py's alone."""
    def __enter__(self):
        self.saved = irk_recheck.recheck
        irk_recheck.recheck = lambda v: (True, "skipped")
        return self

    def __exit__(self, *exc):
        irk_recheck.recheck = self.saved


def _sha(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _outcome(fn, v) -> str:
    try:
        ok, why = fn(v)
    except Exception as e:      # a crash in a re-check is a failed re-check, recorded as such
        return f"failed (raised {type(e).__name__}: {e})"
    return "passed" if ok else f"failed ({why})"


def _verdict_after(v, outcome) -> str:
    """The verdict irk.py would print with this re-check: its own if the re-check passes, else UNKNOWN."""
    return v["verdict"] if outcome == "passed" else "UNKNOWN"


def imex_s1_rows(old) -> list[dict]:
    tables = {n: run_ladder.build(n) for n in run_ladder.TABLES}
    claims = {c["label"]: c for c in run_ladder.all_claims()}
    rows = []
    for src, path in IMEX_S1:
        rec = json.loads(path.read_text(encoding="utf-8"))
        for r in rec["rows"]:
            kind = r["claim"].split()[0]
            if kind not in ("a_stable", "l_stable") or r["actual"] not in ("VERIFIED", "REFUTED"):
                continue
            c = claims[r["label"]]
            t = tables[c["table"]] if c["table"] else None
            if c["mutation"]:
                t = run_ladder.mutate(t, c["mutation"])
            A, b = run_ladder.api(t, c["which"])
            field = t.get("field")
            with _NoInternalRecheck():
                v = run_ladder.run_claim(c, tables)
            got = (v["verdict"], v.get("code"), run_ladder.key_fields(c, v))
            want = (r["actual"], r["code"], r["key"])
            if json.loads(json.dumps(got)) != json.loads(json.dumps(want)):
                raise SystemExit(f"{src} {r['label']}: irk.py no longer gives the recorded verdict / key fields")
            rows.append(_row(src, r["label"], kind, {"A": A, "b": b, "field": field}, r["actual"],
                             r["recheck"], v, old))
    return rows


def _row(src, rid, kind, table, recorded, recorded_recheck, v, old) -> dict:
    o, n = _outcome(old.recheck, v), _outcome(irk_recheck.recheck, v)
    vo, vn = _verdict_after(v, o), _verdict_after(v, n)
    return {"source": src, "row": rid, "claim": kind, "via_irk_recheck": True, "tableau": table,
            "tableau_sha256": _sha(table), "recorded_verdict": recorded, "recorded_recheck": recorded_recheck,
            "old_recheck": o, "new_recheck": n, "old_verdict": vo, "new_verdict": vn,
            "agree": (o == "passed") == (n == "passed")}


def ikraw_rows(old) -> list[dict]:
    src, path = IKRAW
    rec = json.loads(path.read_text(encoding="utf-8"))
    rows = []
    for r in rec["claims"]:
        v = r["verdict"]
        if r["call"] != "stable" or not isinstance(v, dict) or v.get("verdict") not in ("VERIFIED", "REFUTED"):
            continue
        cert = v["certificate"]
        kind = {"A": "a_stable", "L": "l_stable"}[cert["claim_kind"]]
        if cert["route"] in ("exact_witness", "exact_table"):
            stab = cert["stability"]
            table = {"A": stab["certificate"]["A"], "b": stab["certificate"]["b"],
                     "field": stab["certificate"].get("field")}
            rows.append(_row(src, r["id"], kind, table, v["verdict"], "passed", stab, old))
        else:
            table = {"input": cert["input"], "route": cert["route"], "box": cert["box"]}
            rows.append({"source": src, "row": r["id"], "claim": kind, "via_irk_recheck": False, "tableau": table,
                         "tableau_sha256": _sha(table), "recorded_verdict": v["verdict"],
                         "recorded_recheck": "passed",
                         "old_recheck": None, "new_recheck": None, "old_verdict": None, "new_verdict": None,
                         "agree": None, "note": f"route {cert['route']}: re-checked by irk_box_recheck"})
    return rows


def _bugs():
    orig = irk.p_count
    return (("irk.p_count returns 0", lambda *a: 0),
            ("irk.p_count returns 0 on Sturm sequences of degree >= 2 (degree 1, used to build the field Q, "
             "unchanged)", lambda F, seq, a, b: 0 if len(seq[0]) > 2 else orig(F, seq, a, b)))


def planted_rows(old) -> list[dict]:
    with _NoInternalRecheck():
        truth = irk.a_stable(*PLANTED)
    out = []
    for name, bug in _bugs():
        saved = irk.p_count
        irk.p_count = bug
        try:
            with _NoInternalRecheck():
                v = irk.a_stable(*PLANTED)
            o, n = _outcome(old.recheck, v), _outcome(irk_recheck.recheck, v)
        finally:
            irk.p_count = saved
        vo, vn = _verdict_after(v, o), _verdict_after(v, n)
        out.append({"tableau": {"A": PLANTED[0], "b": PLANTED[1]}, "claim": "a_stable", "bug": name,
                    "correct_verdict": _shown(truth), "irk_verdict": _shown(v), "old_recheck": o, "new_recheck": n,
                    "old_verdict": vo, "new_verdict": vn,
                    "old_caught": vo != v["verdict"], "new_caught": vn != v["verdict"]})
    return out


def _shown(v) -> str:
    return f"{v['verdict']} ({v['code']})" if v.get("code") else v["verdict"]


def build() -> dict:
    old = old_module()
    rows = imex_s1_rows(old) + ikraw_rows(old)
    via = [r for r in rows if r["via_irk_recheck"]]
    per = {}
    for r in rows:
        p = per.setdefault(r["source"], {"rows": 0, "via_irk_recheck": 0, "agree": 0, "differ": 0})
        p["rows"] += 1
        if r["via_irk_recheck"]:
            p["via_irk_recheck"] += 1
            p["agree" if r["agree"] else "differ"] += 1
    return {"old": f"benchmark/imex_s1/{OLD_FILE.name} (sha256 {OLD_SHA256})",
            "new": "physverify/irk_recheck.py", "per_source": per,
            "no_stability_verdicts": ["benchmark/imex_s2", "benchmark/imex_s3"],
            "totals": {"rows": len(rows), "via_irk_recheck": len(via), "agree": sum(r["agree"] for r in via),
                       "differ": sum(not r["agree"] for r in via)},
            "planted": planted_rows(old), "rows": rows}


def render_md(d) -> str:
    t = d["totals"]
    differ = [r for r in d["rows"] if r["via_irk_recheck"] and not r["agree"]]
    lines = ["# irk_recheck: old (shared irk.py's algebra) against new (recheck_algebra.py)", "",
             f"No recorded stability verdict depended on the shared path: of the {t['rows']} recorded "
             f"VERIFIED / REFUTED stability verdicts, {t['via_irk_recheck']} go through irk_recheck and old and new "
             f"agree on {t['agree']} (differ on {t['differ']}); the other {t['rows'] - t['via_irk_recheck']} are "
             "re-checked by irk_box_recheck." if not differ else
             f"{len(differ)} of {t['via_irk_recheck']} recorded stability verdicts that go through irk_recheck get a "
             "different re-check outcome from old and new (listed first below).", "",
             f"Generated by `uv run python benchmark/imex_s1/irk_recheck_agreement.py` (see its docstring for how "
             "each source's tableaux are obtained); tests/test_irk_recheck_agreement.py checks the JSON against a "
             f"rerun. OLD = {d['old']}, NEW = {d['new']}. benchmark/imex_s2 and benchmark/imex_s3 record no "
             "stability verdict.", "", "## Per source", "",
             "| source | rows | via irk_recheck | agree | differ |", "|---|---|---|---|---|"]
    lines += [f"| {s} | {v['rows']} | {v['via_irk_recheck']} | {v['agree']} | {v['differ']} |"
              for s, v in d["per_source"].items()]
    lines += ["", "## Planted bugs", ""]
    for p in d["planted"]:
        lines += [f"- A = {p['tableau']['A']}, b = {p['tableau']['b']}, {p['claim']}, bug: {p['bug']}. Correct "
                  f"verdict {p['correct_verdict']}; irk.py with the bug: {p['irk_verdict']}. Old re-check: "
                  f"{p['old_recheck']} -> printed {p['old_verdict']} (caught: {'yes' if p['old_caught'] else 'no'}). "
                  f"New re-check: {p['new_recheck']} -> printed {p['new_verdict']} (caught: "
                  f"{'yes' if p['new_caught'] else 'no'})."]
    lines += ["The first bug is the one named in the task; the old re-check catches it only because building the "
              "field Q (m = x on (-1, 1]) also calls irk.p_count, which then finds no root of m. The second bug "
              "leaves that call alone, and the old re-check, sharing p_count, passes the wrong VERIFIED.",
              "", "## Rows", "", "| source | row | claim | tableau sha256 | recorded | old re-check | new re-check | "
              "agree |", "|---|---|---|---|---|---|---|---|"]
    order = differ + [r for r in d["rows"] if r not in differ]
    for r in order:
        if r["via_irk_recheck"]:
            lines.append(f"| {r['source']} | {r['row']} | {r['claim']} | `{r['tableau_sha256'][:12]}` | "
                         f"{r['recorded_verdict']} | {r['old_recheck']} | {r['new_recheck']} | "
                         f"{'yes' if r['agree'] else 'NO'} |")
        else:
            lines.append(f"| {r['source']} | {r['row']} | {r['claim']} | `{r['tableau_sha256'][:12]}` | "
                         f"{r['recorded_verdict']} | - | - | {r['note']} |")
    return "\n".join(lines) + "\n"


def main(argv) -> int:
    d = build()
    js, md = json.dumps(d, indent=1) + "\n", render_md(d)
    if "--check" in argv:
        ok = JSON_OUT.read_text(encoding="utf-8") == js and MD_OUT.read_text(encoding="utf-8") == md
        print("agreement files match a rerun" if ok else "agreement files differ from a rerun")
        return 0 if ok else 1
    JSON_OUT.write_text(js, encoding="utf-8")
    MD_OUT.write_text(md, encoding="utf-8")
    print(json.dumps(d["totals"]), json.dumps(d["per_source"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
