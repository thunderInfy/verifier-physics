"""Usage: uv run python benchmark/tally.py [--json]

The canonical cross-bench tally: one row per (bench, split, pin, expected values, item set, narrowing rule), every
count read off the stored verdict and reading files with the benches' own scorers (run_dev, run_heldout, run_v2,
posthoc, run_v3, physverify/schemes/narrowing.py). No checker runs here: each scorer's `evaluate` gets the verdicts
the checker stored (dev_readings.json's components, heldout_verdicts.json's rows, v2's and v3's verdicts_*.json).
Quote these numbers, not hand counts; paper_numbers.py reads its bench counts from here.

Columns. items; statable (items with a formal reading, the scorer's `stated`); readings; decided readings (verdict
VERIFIED, REFUTED or REFUTED_EMPIRICALLY); decided fields (MATCH + WRONG); and the scorers' own outcome names,
summed over the two expected fields of each item (alone, with hypotheses), so the outcomes add up to 2 x items.
level: `instance` with the narrowing rule off (a narrowed reading's verdict is about its instance, as frozen);
`sentence` with it on (narrowing.for_reading maps it to the sentence by the quantifier). label: `frozen` is the
preregistered scoring of blind readings; `post-hoc` is anything computed after the bench's expected values were
seen (the narrowing re-score, revised expected values, and every dev row: the dev readers saw the expected values).
Bench v3 was scored under rule 5 (the narrowing polarity rule, preregistered: rule `rule 5`, level sentence) as its
frozen headline; its instance-level row (rule off) is `frozen` too, and its sensitivity rows (Yee apart, without
O-C, AM257 'nontrivial') are labelled `sensitivity (fixed before scoring, after the freeze)`.

Not tallied (each needs a checker run, or is not a score of the bench): see NOT_TALLIED.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V1, V2, V3 = HERE / "outside", HERE / "outside_v2", HERE / "outside_v3"
FIELDS = ("alone", "with_hypotheses")
OUTCOMES = ("MATCH", "WRONG", "GAP", "UNSCORED", "SPEC_ERROR", "NOT_STATABLE", "BUG")   # the scorers' names
COUNTS = ("items", "statable", "readings", "decided_readings", "decided_fields")


def _load(path: Path, name: str):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


_MODS: dict = {}


def _mod(name: str):
    """The scorers, loaded once: run_dev, run_heldout, run_v2, posthoc, run_v3."""
    if name not in _MODS:
        path = {"run_dev": V1 / "run_dev.py", "run_heldout": V1 / "run_heldout.py", "run_v2": V2 / "run_v2.py",
                "posthoc": V2 / "posthoc.py", "run_v3": V3 / "run_v3.py"}[name]
        _MODS[name] = _load(path, f"tally_{name}")
    return _MODS[name]


def sha256(*paths: Path) -> dict:
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def _last_commit(path: Path) -> str:
    return subprocess.run(["git", "log", "-1", "--format=%H", "--", str(path.relative_to(ROOT))], cwd=ROOT,
                          capture_output=True, text=True, check=True).stdout.strip()


def _outcomes(rows: list[dict]) -> tuple[dict, dict]:
    by_field = {f: Counter(r["score"][f] for r in rows) for f in FIELDS}
    unknown = {s for c in by_field.values() for s in c} - set(OUTCOMES)
    assert not unknown, f"a scorer gave an outcome the tally does not know: {unknown}"
    total = {s: sum(by_field[f][s] for f in FIELDS) for s in OUTCOMES}
    return total, {f: {s: by_field[f][s] for s in OUTCOMES} for f in FIELDS}


def _row(bench, split, pin, expected, items_set, rule, label, why, counts, rows, files) -> dict:
    total, by_field = _outcomes(rows)
    return {"bench": bench, "split": split, "pin": pin, "expected": expected, "set": items_set, "rule": rule,
            "level": "instance" if rule == "off" else "sentence", "label": label, "why": why,
            **counts, "decided_fields": total["MATCH"] + total["WRONG"], "outcomes": total,
            "outcomes_by_field": by_field, "files": files}


# ---------------------------------------------------------------- v1 dev (benchmark/outside, dev_readings.json)

def dev_verdicts(data: dict) -> dict:
    """run_dev.run's output, {(spec, override): {claim: verdict}}, rebuilt from the named verdicts stored in
    dev_readings.json (each reading's `actual.components`, in formalization order). No checker run."""
    rd = _mod("run_dev")
    V: dict = {}
    for e in data["items"]:
        for r in e["readings"]:
            for c, a in zip(r["formalization"], r["actual"]["components"], strict=True):
                if "unformalized" not in c:
                    got = V.setdefault(rd._key(c), {}).setdefault(c["claim"], a["named"])
                    assert got == a["named"], (e["id"], c["claim"])
    return V


def dev_scored(narrowing_rule: bool = False) -> tuple[dict, dict, list[dict]]:
    """(dev_readings.json, the dev items, run_dev.evaluate's rows) from the stored verdicts; with the rule off the
    rows' verdicts and scores are asserted equal to those stored."""
    rd = _mod("run_dev")
    data, items = rd.load(), rd.dev_items()
    rows = rd.evaluate(data, items, dev_verdicts(data), narrowing_rule)
    if not narrowing_rule:
        for e, r in zip(data["items"], rows):
            assert [x["actual"] for x in e["readings"]] == r["actual"] and e["score"] == r["score"], e["id"]
    return data, items, rows


def dev_rows() -> list[dict]:
    files = sha256(V1 / "dev_readings.json", V1 / "items.jsonl")
    pin = _last_commit(V1 / "dev_readings.json")
    why = ("dev: the readers saw the expected values, and the readings were re-scored after five checker additions, "
           "two of them tuned on these items (DEV_RESULTS.md); the stored verdicts are the checker's at HEAD "
           "(tests/test_outside_dev.py)")
    out = []
    for rule in ("off", "on"):
        _, _, rows = dev_scored(rule == "on")
        s = _mod("run_dev").summary(rows)
        counts = {"items": s["items"], "statable": s["stated"], "statable_by_field": s["stated_by_field"],
                  "readings": s["readings"], "decided_readings": s["decided"], "verdicts": dict(sorted(s["verdicts"].items()))}
        w = why + ("; rule on: the dev readings record no `narrowed` quantifiers, so a narrowed decided reading gives "
                   "UNKNOWN" if rule == "on" else "")
        out.append(_row("v1", "dev", pin, "frozen", "all", rule, "post-hoc", w, counts, rows, files))
    return out


# ---------------------------------------------------------------- v1 held-out (heldout_verdicts.json)

def heldout_verdicts(v: dict, a1: dict) -> dict:
    """run_heldout.run's output for A1, {key: {claim: {"verdict"}}}, rebuilt from heldout_verdicts.json's rows."""
    H = _mod("run_heldout")
    by = {r["id"]: r for r in v["rows"]}
    V: dict = {}
    for e in a1["items"]:
        for r, out in zip(e["readings"], by[e["id"]]["readings"], strict=True):
            for c, a in zip(r["formalization"], out["components"], strict=True):
                if "unformalized" not in c:
                    got = V.setdefault(H.key(c), {}).setdefault(c["claim"], {"verdict": a["named"]})
                    assert got["verdict"] == a["named"], (e["id"], c["claim"])
    return V


HELDOUT_SETS = ("all", "without henrick_aslam_powers_2005_mapped", "without both contaminated sources")


def _heldout_set(rows: list[dict], name: str) -> list[dict]:
    H = _mod("run_heldout")
    if name == "all":
        return rows
    drop = {"henrick_aslam_powers_2005_mapped"} if name.startswith("without henrick") else set(H.CONTAMINATED)
    return [r for r in rows if r["source"] not in drop]


def heldout_rows() -> list[dict]:
    H = _mod("run_heldout")
    v = json.loads((V1 / "heldout_verdicts.json").read_text())
    a1, items = H.load(), H.heldout_items()
    files = sha256(V1 / "heldout_verdicts.json", V1 / "heldout_readings.json", V1 / "items.jsonl")
    V = heldout_verdicts(v, a1)
    out = []
    for rule in ("off", "on"):
        rows = H.evaluate(a1, items, V, rule == "on")
        if rule == "off":
            assert [r["score"] for r in rows] == [r["score"] for r in v["rows"]]
        for s in HELDOUT_SETS:
            sub = _heldout_set(rows, s)
            t = H.tally(sub)
            if rule == "off":
                assert t == v["headline"][s], s
            counts = {"items": t["items"], "statable": t["stated"], "statable_by_field": t["stated_by_field"],
                      "readings": t["readings"], "decided_readings": t["decided_readings"], "verdicts": t["verdicts"]}
            label, why = ("frozen", "A1's blind readings at the pin, as HELDOUT_RESULTS.md") if rule == "off" else (
                "post-hoc", "the narrowing rule, written after the expected values were seen; A1's readings record "
                "no `narrowed` quantifiers, so a narrowed decided reading gives UNKNOWN")
            out.append(_row("v1", "heldout", v["pin"]["checker"], "frozen", s, rule, label, why, counts, sub, files))
    return out


# ---------------------------------------------------------------- v2 (verdicts_old.json, verdicts_new.json)

V2_SETS = ("clean", "contaminated", "all")
V2_RULES = ("off", "on", "on, annotated")


def v2_rows() -> list[dict]:
    R = _mod("run_v2")
    its, a1 = R.items(), R.load("readings.json")
    checks = R.errata_confirmed()
    exp, _ = R.expected_rows(its, {r["id"]: r["confirmed"] for r in checks.values()})
    narrowed = _mod("posthoc").NARROWED
    base = [V2 / "readings.json", V2 / "items.jsonl"]
    out = []
    for pin in ("NEW", "OLD"):
        vf = V2 / f"verdicts_{pin.lower()}.json"
        V = json.loads(vf.read_text())
        for row in ("P", "E", "D"):
            files = sha256(vf, *base, *([V2 / "ERRATA.md", V2 / "standing_conditions.jsonl"] if row != "P" else []))
            for rule in V2_RULES:
                rows = R.evaluate(a1, V["a1"], its, exp[row], narrowing_rule=rule != "off",
                                  narrowed=narrowed if rule == "on, annotated" else None)
                for s in V2_SETS:
                    sub = [r for r in rows if s == "all" or (r["source"] in R.CONTAMINATED) == (s == "contaminated")]
                    t = R.tally(sub, row)
                    counts = {"items": t["items"], "statable": t["stated"], "statable_by_field": t["stated_by_field"],
                              "readings": t["readings"], "decided_readings": t["decided_readings"],
                              "verdicts": dict(sorted(Counter(a["verdict"] for r in sub for a in r["readings"]).items()))}
                    why = []
                    if row != "P":
                        why.append(f"row {row}: expected values revised after the freeze (ERRATA.md, the team's "
                                   "rulings" + (", standing conditions" if row == "D" else "") + ")")
                    if rule == "on":
                        why.append("narrowing rule as written: A1's readings record no `narrowed` quantifiers")
                    if rule == "on, annotated":
                        why.append("narrowing rule with our post-hoc quantifier annotation (posthoc.NARROWED)")
                    label = "frozen" if row == "P" and rule == "off" else "post-hoc"
                    out.append(_row("v2", "heldout", V["checker_commit"], row, s, rule, label,
                                    "; ".join(why) or "A1's blind readings, frozen expected values (row P), as "
                                    "V2_RESULTS.md", counts, sub, files))
    return out


# ---------------------------------------------------------------- v3 (verdicts_old.json, verdicts_new.json)

V3_SHAPE = ("same as v2's verdicts_*.json: {pin, checker_commit, checker_root, physverify_file, lean_store, "
            "readings_commits, translation_commit, a1: {groups: {key: {claim: {verdict, ...}}}, readings: [{id, "
            "index, fields, verdict, components}]}}, plus each reading's rule-5 `sentence_verdict`")
V3_RULE = "rule 5"          # the preregistered narrowing polarity rule (run_v3.rule5), sentence level
V3_SENSITIVITY = "sensitivity (fixed before scoring, after the freeze)"


def v3_adapter(verdicts: dict, scorer) -> list[dict]:
    """v3's rows from its verdict files, {pin: verdicts_*.json}, scored by run_v3 (v2's interface: items(),
    load(name), evaluate(data, run, its, exp, narrowing_rule), tally(rows, row), plus expected_P, sensitivity,
    reread, set_aside, only). Rows: rule 5 and the instance level (rule off) on all 69 items with the frozen
    values (label `frozen`), and the sensitivity rows of SENSITIVITY.json (label V3_SENSITIVITY). No checker runs."""
    R = scorer
    its, a1 = R.items(), R.load("readings.json")
    P = R.expected_P(its)
    sens = {s["name"]: s for s in R.sensitivity()}
    NT, _ = R.reread(P, sens["nontrivial"])
    base = [R.HERE / "readings.json", R.HERE / "items.jsonl"]
    out = []
    for pin in ("NEW", "OLD"):
        V = verdicts[pin]
        files = sha256(R.HERE / f"verdicts_{pin.lower()}.json", *base)
        rows = R.evaluate(a1, V["a1"], its, P)
        sets = [("P", "all", V3_RULE, rows, "frozen", "A1's blind readings, frozen expected values (row P), rule 5, "
                 "as V3_RESULTS.md's headline"),
                ("P", "all", "off", R.evaluate(a1, V["a1"], its, P, narrowing_rule=False), "frozen",
                 "instance level (pre-rule), the secondary row of V3_RESULTS.md"),
                ("P", f"without {R.YEE}", V3_RULE, R.set_aside(rows, sens["yee_apart"]), V3_SENSITIVITY,
                 "Yee apart: " + sens["yee_apart"]["label"]),
                ("P", f"{R.YEE} only", V3_RULE, R.only(rows, sens["yee_apart"]), V3_SENSITIVITY,
                 "Yee apart: " + sens["yee_apart"]["label"]),
                ("P", f"without {R.OC}", V3_RULE, R.set_aside(rows, sens["without_oc"]), V3_SENSITIVITY,
                 "without O-C: " + sens["without_oc"]["label"]),
                ("nontrivial", "all", V3_RULE, R.evaluate(a1, V["a1"], its, NT), V3_SENSITIVITY,
                 "nontrivial: " + sens["nontrivial"]["label"])]
        for exp, s, rule, sub, label, why in sets:
            t = R.tally(sub)
            counts = {"items": t["items"], "statable": t["stated"], "statable_by_field": t["stated_by_field"],
                      "readings": t["readings"], "decided_readings": t["decided_readings"],
                      "verdicts": dict(sorted(Counter(a["verdict"] for r in sub for a in r["readings"]).items()))}
            f = {**files, **(sha256(R.HERE / "SENSITIVITY.json") if label == V3_SENSITIVITY else {})}
            out.append(_row("v3", "heldout", V["checker_commit"], exp, s, rule, label, why, counts, sub, f))
    return out


def v3_rows() -> list[dict]:
    R = _mod("run_v3")
    return v3_adapter(R.verdict_files(), R)


NOT_TALLIED = [
    ("v2 post-hoc SSP readings (POSTHOC_SSP.md, posthoc.ssp())",
     "their verdicts are not stored: posthoc.py runs the current checker on posthoc_specs/ each time"),
    ("v1 dev and v2 post-hoc TVD class readings (benchmark/outside/posthoc_tvd.py)",
     "not stored either: posthoc_tvd.table() runs the checker on posthoc_tvd/ specs"),
    ("the v1 heldout erratum candidate and override demo, the v2 override demo",
     "single checker diagnostics, not scores of the bench (stored in heldout_verdicts.json / verdicts_new.json)"),
    ("reader A2's readings (v1 heldout, v2 and v3 reading sensitivity)",
     "a second reader's sensitivity check, not part of any headline (HELDOUT_RESULTS.md, V2_RESULTS.md, "
     "V3_RESULTS.md)"),
    ("v1 dev at earlier checker states (first run 93b591c and the four re-scores)",
     "only the current dev_readings.json is a verdict file; paper_numbers.outside_dev_first_run reads 93b591c's"),
]


def all_rows() -> list[dict]:
    return dev_rows() + heldout_rows() + v2_rows() + v3_rows()


def find(rows: list[dict], **want) -> dict:
    """The one row whose fields equal `want` (e.g. bench="v2", pin=..., expected="P", set="clean", rule="off")."""
    got = [r for r in rows if all(r[k] == v for k, v in want.items())]
    assert len(got) == 1, (want, len(got))
    return got[0]


def render(rows: list[dict]) -> str:
    head = ["bench", "split", "pin", "exp", "set", "rule", "level", "label", *COUNTS, *OUTCOMES]
    short = {"without henrick_aslam_powers_2005_mapped": "no henrick", "without both contaminated sources": "clean"}
    L = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in rows:
        cells = [r["bench"], r["split"], (r["pin"] or "-")[:7], r["expected"] or "-", short.get(r["set"], r["set"]),
                 r["rule"] or "-", r["level"] or "-", r["label"], *(r[k] if r[k] is not None else "-" for k in COUNTS),
                 *((r["outcomes"] or {}).get(s, "-") for s in OUTCOMES)]
        L.append("| " + " | ".join(str(c) for c in cells) + " |")
    L += ["", "Files (sha256):"]
    files = {p: h for r in rows for p, h in r["files"].items()}
    L += [f"- {p}: {h}" for p, h in sorted(files.items())]
    L += ["", "Not tallied:"] + [f"- {w}: {why}" for w, why in NOT_TALLIED]
    return "\n".join(L) + "\n"


def main(argv: list[str]) -> int:
    rows = all_rows()
    if "--json" in argv:
        print(json.dumps({"rows": rows, "not_tallied": [{"what": w, "why": y} for w, y in NOT_TALLIED]}, indent=1))
    else:
        print(render(rows), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
