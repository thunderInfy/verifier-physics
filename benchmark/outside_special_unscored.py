"""Usage: uv run python benchmark/outside_special_unscored.py [--write]

Amendment (e) of 2026-12-02 (benchmark/READING_POLICY_PREREG.md, section 11) for the outside rounds: a verdict on a
statement narrower than the sentence (the 'on a special case' column) is never scored against the sentence's
expected value. It is reported only as the number of fields per verdict, and each such verdict is printed with
its narrowing, '<VERDICT> for <what was checked> only', generated, never written by hand.

In the outside rounds (held-out and development halves of outside set 1, outside sets 2 and 3) the special-case
column is each scorer's row with the narrowing rule off, the instance level of benchmark/tally.py: the verdict on
what the reader wrote, scored against the expected value of the whole sentence. This script re-renders every such
row of the tally (rule `off`) under (e), as a companion page. It runs no checker and changes no recorded page:
the verdicts are those the scorers read from the stored verdict files, through benchmark/tally.py's own loaders,
and HELDOUT_RESULTS.md, DEV_RESULTS.md, V2_RESULTS.md, V3_RESULTS.md and the verdict files keep their numbers.

What a row counts.
* before: the tally's row as scored (decided fields = MATCH + WRONG, fields expected TRUE or FALSE only).
* after, scored fields: the same fields, by the verdict on the special case (no MATCH, no WRONG).
* after, all fields: every field that a reading with a decisive verdict covers, whatever its expected value.
A field's verdict is the one decisive verdict of the readings that cover it ('VERIFIED and REFUTED' if they
differ). The label of a reading is generated from what the checker ran: each named claim (the kind) and the spec
it ran on (file name, with any override or parameters the reading gives), for v2 and v3 from the components the
verdict file stores, for outside set 1 from the reading's formalization, in order. A decisive reading that states
its sentence without narrowing it is not a special case; there is none in these rows (asserted).

--write writes benchmark/OUTSIDE_SPECIAL_UNSCORED.md; without it the page is printed.
tests/test_outside_special_unscored.py regenerates the page and compares it byte for byte.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PAGE = HERE / "OUTSIDE_SPECIAL_UNSCORED.md"
FIELDS = ("alone", "with_hypotheses")
DECIDED = ("VERIFIED", "REFUTED", "REFUTED_EMPIRICALLY")


def _tally():
    s = importlib.util.spec_from_file_location("special_unscored_tally", HERE / "tally.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


T = _tally()


def _cover(fields) -> list:
    return list(FIELDS) if fields == "both" else [fields] if isinstance(fields, str) else list(fields)


def _compact(d: dict) -> str:
    return ", ".join(f"{k} = {json.dumps(v, separators=(',', ':')) if not isinstance(v, str) else v}"
                     for k, v in d.items())


def _label_formalization(formalization: list) -> str:
    parts = []
    for c in formalization:
        if "unformalized" in c:
            continue
        s = f"{c['claim']} on {Path(c['spec']).name}"
        extra = {k: v for k, v in (c.get("params") or {}).items()}
        if c.get("override"):
            extra["override"] = c["override"]
        parts.append(s + (f" ({_compact(extra)})" if extra else ""))
    return "; ".join(parts)


def _label_components(components: list) -> str:
    parts = []
    for c in components:
        if "key" not in c:          # an unformalised part or a spec that did not run: nothing was checked
            continue
        key = json.loads(c["key"])
        s = f"{c['claim']} on {Path(key[0]).name}"
        extra = [_compact(k) for k in key[1:] if isinstance(k, dict) and k]
        parts.append(s + (f" ({'; '.join(extra)})" if extra else ""))
    return "; ".join(parts)


# ---------------------------------------------------------------- the scorers' rows, as the tally builds them

def _dev() -> list:
    _, _, rows = T.dev_scored(False)
    out = []
    for r in rows:
        reads = [{"fields": _cover(x["field"]), "verdict": a["verdict"], "narrowed": bool(x.get("narrowing")),
                  "label": _label_formalization(x["formalization"])}
                 for x, a in zip(r["_e"]["readings"], r["actual"], strict=True)]
        out.append({"id": r["id"], "score": r["score"], "reads": reads})
    return [(("v1", "dev", T._last_commit(T.V1 / "dev_readings.json"), "frozen", "all"), out)]


def _heldout() -> list:
    H = T._mod("run_heldout")
    v = json.loads((T.V1 / "heldout_verdicts.json").read_text())
    a1, items = H.load(), H.heldout_items()
    rows = H.evaluate(a1, items, T.heldout_verdicts(v, a1), False)
    entries = {e["id"]: e for e in a1["items"]}
    conv = []
    for r in rows:
        reads = [{"fields": _cover(x["fields"]), "verdict": x["verdict"], "narrowed": bool(src.get("narrowing")),
                  "label": _label_formalization(src["formalization"])}
                 for x, src in zip(r["readings"], entries[r["id"]]["readings"], strict=True)]
        conv.append({"id": r["id"], "source": r["source"], "score": r["score"], "reads": reads})
    out = []
    for s in T.HELDOUT_SETS:
        ids = {r["id"] for r in T._heldout_set(rows, s)}
        out.append((("v1", "heldout", v["pin"]["checker"], "frozen", s), [c for c in conv if c["id"] in ids]))
    return out


def _v2() -> list:
    R = T._mod("run_v2")
    its, a1 = R.items(), R.load("readings.json")
    checks = R.errata_confirmed()
    exp, _ = R.expected_rows(its, {r["id"]: r["confirmed"] for r in checks.values()})
    entries = {e["id"]: e for e in a1["items"]}
    out = []
    for pin in ("NEW", "OLD"):
        V = json.loads((T.V2 / f"verdicts_{pin.lower()}.json").read_text())
        for row in ("P", "E", "D"):
            rows = R.evaluate(a1, V["a1"], its, exp[row], narrowing_rule=False)
            conv = [{"id": r["id"], "source": r["source"], "score": r["score"],
                     "reads": [{"fields": _cover(x["fields"]), "verdict": x["verdict"],
                                "narrowed": bool(entries[r["id"]]["readings"][x["index"]].get("narrowing")),
                                "label": _label_components(x["components"])} for x in r["readings"]]}
                    for r in rows]
            for s in T.V2_SETS:
                sub = [c for c in conv if s == "all" or (c["source"] in R.CONTAMINATED) == (s == "contaminated")]
                out.append((("v2", "heldout", V["checker_commit"], row, s), sub))
    return out


def _v3() -> list:
    R = T._mod("run_v3")
    its, a1 = R.items(), R.load("readings.json")
    P = R.expected_P(its)
    out = []
    for pin, V in R.verdict_files().items():
        rows = R.evaluate(a1, V["a1"], its, P, narrowing_rule=False)
        conv = [{"id": r["id"], "score": r["score"],
                 "reads": [{"fields": _cover(x["fields"]), "verdict": x["verdict"],
                            "narrowed": not x["states_sentence"], "label": _label_components(x["components"])}
                           for x in r["readings"]]} for r in rows]
        out.append((("v3", "heldout", V["checker_commit"], "P", "all"), conv))
    return out


# ---------------------------------------------------------------- the special-case column under (e)

def _field_verdicts(rows: list) -> list:
    """(id, field, scored, verdict, labels) for every field that a decisive reading covers."""
    out = []
    for r in rows:
        for f in FIELDS:
            dec = [x for x in r["reads"] if f in x["fields"] and x["verdict"] in DECIDED]
            if not dec:
                assert r["score"][f] not in ("MATCH", "WRONG"), (r["id"], f)
                continue
            assert all(x["narrowed"] for x in dec), f"{r['id']} {f}: a decisive reading states its sentence"
            vs = sorted({x["verdict"] for x in dec})
            verdict = vs[0] if len(vs) == 1 else " and ".join(vs)
            labels = list(dict.fromkeys(f"{x['verdict']} for {x['label']} only" for x in dec))
            out.append((r["id"], f, r["score"][f] in ("MATCH", "WRONG"), verdict, labels))
    return out


def _per_verdict(fields: list) -> str:
    c = Counter(v for *_, v, _ in fields)
    return ", ".join(f"{v} {n}" for v, n in sorted(c.items())) or "none"


def compute() -> list[dict]:
    """One entry per rule-off row of benchmark/tally.py, in the tally's order (dev, held-out, v2, v3)."""
    tally_rows = {(r["bench"], r["split"], r["pin"], r["expected"], r["set"]): r
                  for r in T.all_rows() if r["rule"] == "off"}
    out = []
    for key, rows in _dev() + _heldout() + _v2() + _v3():
        t = tally_rows.pop(key)
        fv = _field_verdicts(rows)
        scored = [x for x in fv if x[2]]
        assert len(scored) == t["decided_fields"], (key, len(scored), t["decided_fields"])
        out.append({"key": key, "label": t["label"], "match": t["outcomes"]["MATCH"], "wrong": t["outcomes"]["WRONG"],
                    "decided": t["decided_fields"], "scored": scored, "all": fv})
    assert not tally_rows, f"a rule-off row of the tally is not re-rendered: {sorted(tally_rows)}"
    return out


NAMES = {("v1", "dev"): "outside set 1, development half", ("v1", "heldout"): "outside set 1, held-out half",
         ("v2", "heldout"): "outside set 2", ("v3", "heldout"): "outside set 3"}
SHORT = {"without henrick_aslam_powers_2005_mapped": "without henrick_aslam_powers_2005_mapped",
         "without both contaminated sources": "clean (without both contaminated sources)"}
# the rows whose every field label is listed: the rows of the paper's funnel figure (and its other set of v2)
LISTED = (("v1", "dev", "frozen", "all"), ("v1", "heldout", "frozen", "all"), ("v2", "heldout", "P", "all"),
          ("v3", "heldout", "P", "all"))


def summary(entries: list | None = None) -> dict:
    """What the paper reads: per funnel row (bench, split, expected, set) at the newer pin, the scored fields by
    verdict and all fields by verdict, and the label of every listed field."""
    entries = entries if entries is not None else compute()
    out = {}
    seen = set()
    for e in entries:
        b, sp, pin, exp, s = e["key"]
        k = (b, sp, exp, s)
        if k in seen:          # the first of the two pins in the tally's order is the newer one (NEW before OLD)
            continue
        seen.add(k)
        out[k] = {"scored": Counter(x[3] for x in e["scored"]), "all": Counter(x[3] for x in e["all"]),
                  "fields": {(x[0], x[1]): x[4] for x in e["all"]}, "match": e["match"], "wrong": e["wrong"]}
    return out


def _inputs() -> list[Path]:
    return [HERE / "tally.py", Path(__file__).resolve(), T.V1 / "dev_readings.json", T.V1 / "heldout_readings.json",
            T.V1 / "heldout_verdicts.json", T.V1 / "items.jsonl", T.V2 / "readings.json", T.V2 / "items.jsonl",
            T.V2 / "verdicts_new.json", T.V2 / "verdicts_old.json", T.V2 / "ERRATA.md",
            T.V2 / "standing_conditions.jsonl", T.V3 / "readings.json", T.V3 / "items.jsonl",
            T.V3 / "verdicts_new.json", T.V3 / "verdicts_old.json"]


def render(entries: list | None = None) -> str:
    entries = entries if entries is not None else compute()
    L = ["# The outside rounds' 'on a special case' column, unscored (amendment (e))", "",
         "Re-rendered under section 11 of `benchmark/READING_POLICY_PREREG.md`, the line of 2026-12-02 on amendment "
         "(e) (verdicts on a narrowed statement): a verdict on a statement narrower than the sentence is never scored "
         "against the sentence's expected value; it is reported only as the number of fields per verdict, each with "
         "its narrowing, '<VERDICT> for <what was checked> only', generated from what the checker ran (the named "
         "claims and their specs), never written by hand.", "",
         "Generated by `benchmark/outside_special_unscored.py` from the stored verdict and reading files through "
         "`benchmark/tally.py`; no checker, reader or scorer was run, and the recorded pages (`HELDOUT_RESULTS.md`, "
         "`DEV_RESULTS.md`, `V2_RESULTS.md`, `V3_RESULTS.md`), the verdict files and the tally are not changed. In "
         "these rounds the special-case column is each scorer's row with the narrowing rule off (the tally's level "
         "`instance`): every decisive reading in these rows narrows its sentence (asserted). The rows with the rule on "
         "(the sentence as printed) are not special cases and are not re-rendered. The development half was read "
         "with the expected values in view and is development, not a result.", "",
         "## Every rule-off row of the tally", "",
         "before: the row as scored (fields expected TRUE or FALSE with a decisive reading, MATCH / WRONG). after: "
         "unscored; the same fields by verdict, then every field a decisive reading covers (any expected value) by "
         "verdict.", "",
         "| round | pin | expected values | set | label | before: decided (MATCH / WRONG) | after: MATCH / WRONG "
         "| after: the same fields by verdict | after: all fields by verdict |",
         "|---|---|---|---|---|---|---|---|---|"]
    for e in entries:
        b, sp, pin, exp, s = e["key"]
        L.append(f"| {NAMES[b, sp]} | `{(pin or '-')[:7]}` | {exp} | {SHORT.get(s, s)} | {e['label']} | "
                 f"{e['decided']} ({e['match']} / {e['wrong']}) | unscored | {_per_verdict(e['scored'])} | "
                 f"{_per_verdict(e['all'])} |")
    L += ["", "## Every special-case verdict, with its narrowing", "",
          "Per round (the newer pin, frozen expected values, all items), every field a decisive reading covers. "
          "scored before: whether the field's expected value is TRUE or FALSE, so that it was counted in the "
          "column before (e); the expected value itself is not printed, because the verdict is not about the "
          "sentence.", "",
          "| round | item | field | scored before | on a special case (unscored) |", "|---|---|---|---|---|"]
    seen = set()
    for e in entries:
        b, sp, pin, exp, s = e["key"]
        if (b, sp, exp, s) not in LISTED or (b, sp, exp, s) in seen:
            continue
        seen.add((b, sp, exp, s))
        for i, f, sc, _, labels in e["all"]:
            L.append(f"| {NAMES[b, sp]} | `{i}` | {f} | {'yes' if sc else 'no'} | {' / '.join(labels)} |")
    L += ["", "## Inputs", "", "| file | sha256 |", "|---|---|"]
    L += [f"| `{p.relative_to(ROOT)}` | `{hashlib.sha256(p.read_bytes()).hexdigest()}` |" for p in _inputs()]
    return "\n".join(L) + "\n"


def main(argv: list[str]) -> int:
    text = render()
    if "--write" in argv:
        PAGE.write_text(text)
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
