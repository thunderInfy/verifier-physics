"""What rule (d) of the amendment of 2026-12-02 (two pipelines must agree) would have cost on past scored runs.
DEVELOPMENT, NOT A RESULT: a report on old data, after the fact; nothing here is a preregistered number.

    uv run python tools/d_rule_cost.py            # print benchmark/later_readings/d-rule-cost.md
    uv run python tools/d_rule_cost.py --write    # write benchmark/later_readings/d-rule-cost.md

Every run counted here has two readers whose fields were scored by the run's own runner. The per-field outcome of
each pipeline is taken from the run's verdict file through the run's own scoring code, and reader 1's counts are
checked against that runner's tally before anything else is computed (an assertion; a mismatch stops the script).

Per pipeline and field the status is one of
  VERIFIED / REFUTED  the field is decided with that verdict (the runner's field verdict);
  NOT_PASSED          the pipeline ran a spec for the field and it was not decided because the carry rule refused
                      the checker's verdict (later readings: a claim of the field printed NOT_PASSED). For the older
                      rounds, which had no carry rule, the analogue is: the reader stated the field (a reading
                      covering it ran and returned neither NOT_STATABLE nor SPEC_ERROR) and its verdict is not
                      decided (UNKNOWN, NOT_REFUTED, ...);
  NONE                anything else (no reading, no kind, no spec, a spec error, an unrun claim).

The three variants of (d), for a field with statuses s1 (reader r1 / A1) and s2 (reader r2 / A2):
  STRICT            decided iff s1 == s2 and both are VERIFIED or REFUTED;
  VETO_ON_CONFLICT  decided iff at least one is decided and no pipeline decides the opposite verdict;
  MIXED             as VETO_ON_CONFLICT, and also NOT decided when either status is NOT_PASSED.

A decided field is scored as the runner scores it: MATCH if (VERIFIED) == (expected TRUE), WRONG otherwise, and
'unscored' when the expected value is not TRUE or FALSE. "before" is reader 1 alone (the primary reader of every
run). VETO_ON_CONFLICT and MIXED can also ADD fields reader 1 left undecided (decided by reader 2 alone): those are
counted apart.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "benchmark"
LATER = BENCH / "later_readings"
OUT = LATER / "d-rule-cost.md"

VERIFIED, REFUTED, NOT_PASSED, NONE = "VERIFIED", "REFUTED", "NOT_PASSED", "NONE"
DEC = (VERIFIED, REFUTED)
VARIANTS = ("STRICT", "VETO_ON_CONFLICT", "MIXED")
FIELDS = ("alone", "with_hypotheses")


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


READ: list[Path] = []          # every input file, in the order read (sha256 in the report)


def _read(path: Path) -> str:
    if path not in READ:
        READ.append(path)
    return path.read_text()


def _json(path: Path):
    return json.loads(_read(path))


# ---------------------------------------------------------------- the rule

def combine(s1: str, s2: str, variant: str) -> str | None:
    """The verdict of a field under a variant of (d), or None (NOT_DECIDED)."""
    if variant == "STRICT":
        return s1 if s1 == s2 and s1 in DEC else None
    decs = {s for s in (s1, s2) if s in DEC}
    if len(decs) != 1:
        return None
    if variant == "MIXED" and NOT_PASSED in (s1, s2):
        return None
    if variant in ("VETO_ON_CONFLICT", "MIXED"):
        return decs.pop()
    raise ValueError(variant)


def outcome(expected: str, verdict: str | None) -> str | None:
    """MATCH / WRONG / UNSCORED for a decided field (the runners' rule), None for a field not decided."""
    if verdict is None:
        return None
    if expected not in ("TRUE", "FALSE"):
        return "UNSCORED"
    return "MATCH" if (verdict == VERIFIED) == (expected == "TRUE") else "WRONG"


def cost(st1: dict, st2: dict, exp: dict, keys: list) -> dict:
    """Per variant: the counts of the report's table. st1/st2: {(id, field): status}; exp: {(id, field): expected}."""
    def n(rows, o):
        return sum(1 for x in rows if x == o)
    before = [outcome(exp[k], st1[k] if st1[k] in DEC else None) for k in keys]
    r2 = [outcome(exp[k], st2[k] if st2[k] in DEC else None) for k in keys]
    out = {"before": {o: n(before, o) for o in ("MATCH", "WRONG", "UNSCORED")},
           "r2": {o: n(r2, o) for o in ("MATCH", "WRONG", "UNSCORED")}, "variants": {}}
    for var in VARIANTS:
        after = [outcome(exp[k], combine(st1[k], st2[k], var)) for k in keys]
        removed = [b for b, a in zip(before, after) if b is not None and a is None]
        changed = [b for b, a in zip(before, after) if b is not None and a is not None and a != b]
        added = [a for b, a in zip(before, after) if b is None and a is not None]
        assert not changed, "a variant never flips a verdict reader 1 decided"
        out["variants"][var] = {
            "after": {o: n(after, o) for o in ("MATCH", "WRONG", "UNSCORED")},
            "removed": {o: n(removed, o) for o in ("MATCH", "WRONG", "UNSCORED")},
            "added": {o: n(added, o) for o in ("MATCH", "WRONG", "UNSCORED")},
            "fields": {k: combine(st1[k], st2[k], var) for k in keys}}
    return out


# ---------------------------------------------------------------- later readings (run_later.py)

RL = None


def later_runner():
    global RL
    if RL is None:
        READ.append(BENCH / "run_later.py")
        RL = _load("run_later_for_d_cost", BENCH / "run_later.py")
    return RL


def later_status(v: dict, which: str) -> dict:
    """{(id, field): status} of one later-readings verdict file for `which` in printed / sensitivity / special.
    decided: the field row's `which` value (the runner's field verdict); NOT_PASSED: no decided field verdict and
    a claim of the row printed NOT_PASSED for that field in `which` (only printed and sensitivity pass through the
    carry rule)."""
    claims = {(c["id"], c["claim"]): c for c in v["claims"]}
    out = {}
    for r in v["fields"]:
        k, s = (r["id"], r["field"]), r[which]
        if s in DEC:
            out[k] = s
        elif which != "special" and any(
                isinstance(claims[(r["id"], c)].get(which), dict) and claims[(r["id"], c)][which].get(r["field"]) == "NOT_PASSED"
                for c in r["claims"]):
            out[k] = NOT_PASSED
        else:
            out[k] = NONE
    return out


def later_run(pin_rel: str, part: str | None) -> dict:
    """One later-readings set: its items (expected values via run_v3.expected_P, as the runner) and the two
    verdict files the pin names. Reader 1's decided / match / wrong per scoring are asserted equal to
    run_later.tally."""
    rl = later_runner()
    pin_path = ROOT / pin_rel
    _read(pin_path)
    pin = rl.load_pin(pin_path, part)
    its = {json.loads(x)["id"]: json.loads(x) for x in _read(ROOT / pin["items"]).splitlines() if x.strip()}
    exp_by = rl.RV3.expected_P(its)
    keys = [(i, f) for i in exp_by for f in FIELDS]
    exp = {(i, f): exp_by[i][f] for i, f in keys}
    vs = {r: _json(ROOT / pin["verdicts"][r]) for r in ("r1", "r2")}
    out = {}
    for which in ("printed", "sensitivity", "special"):
        st = {r: later_status(vs[r], which) for r in vs}
        for r in vs:
            t = rl.tally(vs[r], exp_by, which)
            mine = [outcome(exp[k], st[r].get(k) if st[r].get(k) in DEC else None) for k in keys]
            assert (t["MATCH"], t["WRONG"]) == (mine.count("MATCH"), mine.count("WRONG")), (pin_rel, part, r, which)
        full = {r: {k: st[r].get(k, NONE) for k in keys} for r in st}
        out[which] = cost(full["r1"], full["r2"], exp, keys) | {"st": full, "exp": exp}
    return out


# ---------------------------------------------------------------- older rounds (outside v1 held-out, v2, v3)

def old_status(reads: list[dict], f: str, decided: tuple, decided_norm) -> str:
    """Status of field f from the readings that cover it (the runner's `evaluate` row, its `readings`)."""
    vs = [r["verdict"] for r in reads if f in r["fields"]]
    d = {decided_norm(x) for x in vs if x in decided}
    if len(d) > 1:
        raise AssertionError("two readings of one field decide opposite verdicts")   # not met in these files
    if d:
        return d.pop()
    if any(x not in ("NOT_STATABLE", "SPEC_ERROR", "INCONSISTENT") for x in vs):
        return NOT_PASSED
    return NONE


def _norm(x: str) -> str:
    return REFUTED if x.startswith(REFUTED) else x          # REFUTED_EMPIRICALLY counts as REFUTED, as the runner


def outside_run(name: str) -> dict:
    """outside_v2 / outside_v3: the frozen expected values (row P), the NEW pin, the preregistered scoring (each
    runner's `evaluate` with its default), A1 and A2 from verdicts_new.json. Two scopes: all items (A2 absent
    outside its subset), and the A2 subset only."""
    d = BENCH / name
    M = _load(f"{name}_for_d_cost", d / f"run_{name.split('_')[1]}.py")
    READ.append(d / f"run_{name.split('_')[1]}.py")
    its = {json.loads(x)["id"]: json.loads(x) for x in _read(d / "items.jsonl").splitlines() if x.strip()}
    exp_by = {i: {f: it[f"expected_{f}"] for f in FIELDS} for i, it in its.items()}
    a1, a2 = _json(d / "readings.json"), _json(d / "readings_a2.json")
    V = _json(d / "verdicts_new.json")
    rows1 = M.evaluate(a1, V["a1"], its, exp_by)
    rows2 = {r["id"]: r for r in M.evaluate(a2, V["a2"], its, exp_by)}
    t = M.tally(rows1)
    sub = set(_read(d / "subset_a2.txt").split())
    keys = [(r["id"], f) for r in rows1 for f in FIELDS]
    exp = {(i, f): exp_by[i][f] for i, f in keys}
    st1 = {(r["id"], f): old_status(r["readings"], f, M.DECIDED, _norm) for r in rows1 for f in FIELDS}
    st2 = {(i, f): old_status(rows2[i]["readings"], f, M.DECIDED, _norm) if i in rows2 else NONE for i, f in keys}
    mine = [outcome(exp[k], st1[k] if st1[k] in DEC else None) for k in keys]
    assert (t["match"], t["wrong"]) == (mine.count("MATCH"), mine.count("WRONG")), name
    for r in rows1:          # the runner's per-field score agrees with the status, field by field
        for f in FIELDS:
            o = outcome(exp[r["id"], f], st1[r["id"], f] if st1[r["id"], f] in DEC else None)
            assert (o in ("MATCH", "WRONG")) == (r["score"][f] in ("MATCH", "WRONG")), (name, r["id"], f)
    ksub = [k for k in keys if k[0] in sub]
    return {"all": cost(st1, st2, exp, keys) | {"st": {"r1": st1, "r2": st2}, "exp": exp},
            "subset": cost(st1, st2, exp, ksub), "n_sub": len(sub), "n": len(its)}


def heldout_run() -> dict:
    """outside (v1) held-out: A1 per field from heldout_verdicts.json `rows[].readings` (the stored rows, as the
    runner wrote them; its `rows[].score` is checked field by field), A2 per field from `a2_sensitivity[]
    .A2_verdict` (the fields A2 stated); expected from `rows[].expected`."""
    d = BENCH / "outside"
    V = _json(d / "heldout_verdicts.json")
    sub = set(_read(d / "heldout_subset_a2.txt").split())
    keys = [(r["id"], f) for r in V["rows"] for f in FIELDS]
    exp = {(r["id"], f): r["expected"][f] for r in V["rows"] for f in FIELDS}
    dec = ("VERIFIED", "REFUTED", "REFUTED_EMPIRICALLY")
    st1 = {(r["id"], f): old_status(r["readings"], f, dec, _norm) for r in V["rows"] for f in FIELDS}
    for r in V["rows"]:
        for f in FIELDS:
            o = outcome(exp[r["id"], f], st1[r["id"], f] if st1[r["id"], f] in DEC else None)
            assert (o in ("MATCH", "WRONG")) == (r["score"][f] in ("MATCH", "WRONG")), (r["id"], f)
            if o in ("MATCH", "WRONG"):
                assert o == r["score"][f]
    st2 = {k: NONE for k in keys}
    for s in V["a2_sensitivity"]:
        st2[s["id"], s["field"]] = old_status([{"fields": [s["field"]], "verdict": s["A2_verdict"]}],
                                              s["field"], dec, _norm)
    h = V["headline"]["all"]
    mine = [outcome(exp[k], st1[k] if st1[k] in DEC else None) for k in keys]
    assert (h["match"], h["wrong"]) == (mine.count("MATCH"), mine.count("WRONG"))
    ksub = [k for k in keys if k[0] in sub]
    return {"all": cost(st1, st2, exp, keys) | {"st": {"r1": st1, "r2": st2}, "exp": exp},
            "subset": cost(st1, st2, exp, ksub), "n_sub": len(sub), "n": len(V["rows"])}


# ---------------------------------------------------------------- everything

def compute() -> dict:
    return {
        "later": {"v4": later_run("benchmark/later_readings/V4_PIN.md", None),
                  "dev_v3": later_run("benchmark/later_readings/DEV_PIN.md", "v3"),
                  "dev_v4": later_run("benchmark/later_readings/DEV_PIN.md", "v4")},
        "old": {"outside v1 held-out": heldout_run(),
                "outside v2": outside_run("outside_v2"),
                "outside v3": outside_run("outside_v3")},
    }


def _c(x: dict) -> str:
    """'decided (match/wrong, +u unscored)'."""
    s = f"{x['MATCH'] + x['WRONG']} ({x['MATCH']}/{x['WRONG']})"
    return s + (f" +{x['UNSCORED']}u" if x["UNSCORED"] else "")


def table(rows: list[tuple[str, dict]]) -> list[str]:
    L = ["| run | variant | before: r1 alone | r2 alone | after (d) | removed: k wrong | removed: j right | "
         "removed: j' unscored | added (r2 only) | wrong kept |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for name, c in rows:
        for var in VARIANTS:
            x = c["variants"][var]
            add = x["added"]
            L.append(f"| {name} | {var} | {_c(c['before'])} | {_c(c['r2'])} | {_c(x['after'])} | "
                     f"{x['removed']['WRONG']} | {x['removed']['MATCH']} | {x['removed']['UNSCORED']} | "
                     f"{_c(add) if sum(add.values()) else '0'} | {x['after']['WRONG']} |")
    return L


def dev_fields(c: dict) -> list[str]:
    """Every field decided as printed by either reader in the development rerun, with each variant's outcome."""
    L = ["| set | id | field | expected | r1 | r2 | STRICT | VETO_ON_CONFLICT | MIXED |", "|---|---|---|---|---|---|---|---|---|"]
    for part in ("dev_v3", "dev_v4"):
        x = c["later"][part]["printed"]
        st, exp = x["st"], x["exp"]
        for k in exp:
            if st["r1"][k] in DEC or st["r2"][k] in DEC:
                cells = [x["variants"][v]["fields"][k] or "NOT_DECIDED" for v in VARIANTS]
                L.append(f"| {part} | `{k[0]}` | {k[1]} | {exp[k]} | {st['r1'][k]} | {st['r2'][k]} | " + " | ".join(cells) + " |")
    return L


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def render(c: dict | None = None) -> str:
    c = c or compute()
    later = c["later"]
    L = ["# Cost of the two-pipeline rule (d) on past scored runs", "",
         "**DEVELOPMENT, NOT A RESULT.** A report on old data, written after the development rerun and after rule (d) "
         "was proposed. Nothing here is preregistered; it only counts what each variant of (d) would have removed "
         "or added on runs that are already scored.", "",
         "Generated by `tools/d_rule_cost.py --write`; do not edit by hand. The definitions are in the script's "
         "docstring and repeated below.", "",
         "**Since amendment (e)** (section 11 of `benchmark/READING_POLICY_PREREG.md`, the line of 2026-12-02 on "
         "verdicts on a narrowed statement), the rows 'on a special case' below are not scored: their MATCH / "
         "WRONG counts are those of the pages recorded before (e), kept as the data (e) was chosen after. The same "
         "rows under (e), as fields per verdict, are in `RESULTS_special_unscored.md`.", "",
         "## The variants", "",
         "For a field with status s1 (reader r1 / A1, with its spec writer or translation) and s2 (reader r2 / A2):", "",
         "- **STRICT**: decided iff both pipelines decide it with the same verdict.",
         "- **VETO_ON_CONFLICT**: decided iff at least one pipeline decides it and no pipeline decides the opposite "
         "verdict. NOT_PASSED, an undecided field or no entry from the other pipeline does not veto.",
         "- **MIXED**: as VETO_ON_CONFLICT, but NOT_PASSED from the other pipeline (it ran a spec for the field and "
         "the carry rule refused the verdict) vetoes; no entry does not.", "",
         "Status of a field per pipeline: VERIFIED / REFUTED (the runner's field verdict), NOT_PASSED, or NONE "
         "(anything else: no reading, no kind, no spec, a spec error, an unrun claim).", "",
         "## Where each number comes from", "",
         "- **Later readings** (set 4 at `V4_PIN.md`; the development rerun of sets 3 and 4 at `DEV_PIN.md`, parts "
         "`v3`, `v4`). Expected value: `expected_alone` / `expected_with_hypotheses` of each item of the pin's "
         "`items` file, through `run_v3.expected_P` as `run_later.compute` does. Decided and verdict: the verdict "
         "file the pin names per reader, `fields[]` row of (`id`, `field`), key `printed` (the endpoint), "
         "`sensitivity` or `special` (on a special case); decided iff VERIFIED or REFUTED, as `run_later.score`. "
         "NOT_PASSED: the row's field verdict is not decided and some claim listed in the row's `claims` has "
         "`claims[].printed[<field>]` (or `sensitivity[...]`) = NOT_PASSED. On a special case no carry rule is "
         "applied, so NOT_PASSED never occurs and MIXED equals VETO_ON_CONFLICT there.",
         "- **Outside v2 and v3** (NEW pin, frozen expected values, row P; the preregistered scoring of each "
         "runner: v2 without, v3 with rule 5). Expected: `items.jsonl` `expected_<field>`. Per reader the rows of "
         "the runner's own `evaluate(readings, verdicts_new.json[a1|a2], ...)`; a field is decided iff a reading "
         "covering it has a verdict in the runner's `DECIDED` (REFUTED_EMPIRICALLY counted as REFUTED). NOT_PASSED "
         "analogue (no carry rule then): the reader stated the field and its verdict is not decided (UNKNOWN, "
         "NOT_REFUTED, ...); NOT_STATABLE and SPEC_ERROR are NONE.",
         "- **Outside v1 held-out**. `heldout_verdicts.json`: A1 from `rows[].readings[].verdict` (checked against "
         "`rows[].score` field by field), A2 from `a2_sensitivity[].A2_verdict` (the fields A2 stated), expected from "
         "`rows[].expected`.",
         "- Reader 1's MATCH and WRONG per run and scoring are asserted equal to the runner's own tally "
         "(`run_later.tally`, `run_v2.tally` / `run_v3.tally`, `heldout_verdicts.json` `headline.all`).", "",
         "## Runs used and runs skipped", "",
         "Used: set 4 (later readings, both readers scored); the development rerun of sets 3 and 4; outside v1 "
         "held-out, v2 and v3 (A1 scored on all items, A2 on a subset).", "",
         "Skipped: the re-read of set 3 (`RESULTS_v3.md`): layer B gave no claim a kind, no spec writer ran, no "
         "verdict file exists, so no field has a verdict. `benchmark/policy_dev` (round 2 and the agreement "
         "rounds): readings only, no checker verdicts. The outside v1 development set (`dev_readings.json`): one "
         "reader. Outside v4: items only, no readings in that directory.", "",
         "Caveat for the outside rounds: A2 read only a subset (v1 held-out "
         f"{c['old']['outside v1 held-out']['n_sub']} of {c['old']['outside v1 held-out']['n']} items, v2 "
         f"{c['old']['outside v2']['n_sub']} of {c['old']['outside v2']['n']}, v3 {c['old']['outside v3']['n_sub']} of "
         f"{c['old']['outside v3']['n']}), and in those rounds the specs were translated by the scorer, not by "
         "independent sealed spec writers, so a 'pipeline' there is a reader plus a common translation. On the "
         "'all items' rows a field outside the subset has no second pipeline at all, so STRICT removes every "
         "decided field there by construction; the 'A2 subset' rows are the fairer view of what (d) costs when "
         "both pipelines exist.", "",
         "## Table", "",
         "Cells: decided (match/wrong), `+Nu` = N more decided fields whose expected value is not TRUE or FALSE "
         "(unscored). before = reader 1 alone, the primary endpoint of every run. removed / added are relative to "
         "reader 1. No variant ever turns a verdict of reader 1 into the opposite one (asserted).", ""]
    rows = []
    for which, label in (("printed", "as printed"), ("special", "on a special case")):
        for part in ("v4", "dev_v3", "dev_v4"):
            name = {"v4": "set 4", "dev_v3": "dev set 3", "dev_v4": "dev set 4"}[part]
            rows.append((f"{name}, {label}", later[part][which]))
    for k, x in c["old"].items():
        rows.append((f"{k}, all items", x["all"]))
        rows.append((f"{k}, A2 subset", x["subset"]))
    L += table(rows)
    sens_same = all(
        {v: later[p]["sensitivity"]["variants"][v]["after"] for v in VARIANTS}
        == {v: later[p]["printed"]["variants"][v]["after"] for v in VARIANTS}
        and later[p]["sensitivity"]["before"] == later[p]["printed"]["before"] for p in later)
    L += ["", "The pre-declared sensitivity of the later readings (cfl `unstated` given `existential_bound`) gives "
          + ("the same numbers as 'as printed' in every row above." if sens_same else
             "different numbers from 'as printed'; see the script output.")]
    L += ["", "## What the table says", "",
          "- As printed (the endpoint of the later readings), no run has a correct decided field: set 4 has none "
          "decided, the development rerun only wrong or unscored ones. So on the endpoint, every variant costs zero "
          "correct fields, simply because there were none to lose.",
          "- Correct decided fields exist only on a special case (later readings) and in the outside rounds. Where "
          "both pipelines existed (set 4 and dev set 4 on a special case, the A2 subsets), STRICT removes 6 correct "
          "fields (set 4 on a special case 2, outside v2 subset 4) and 4 wrong ones (1, 1, 2), plus 2 unscored; "
          "it keeps the 2 wrong fields of dev set 3 on a special case, where both pipelines print the same VERIFIED "
          "(a shared fault, which (d) cannot catch by design). On the development rerun as printed it removes all 6.",
          "- VETO_ON_CONFLICT removes no wrong field in any row. It removes 2 correct ones (set 4 on a special case, "
          "where r2 refutes what r1 verifies) and adds every field only r2 decides, including the 2 wrong fields of "
          "dev set 3. On the development rerun it keeps all 6.",
          "- MIXED removes 4 of the 6 development fields; it keeps `chandrashekar_2019_dg_notes:03` (1 wrong, 1 "
          "unscored) because r2 had no kind for that item. On outside v2 it removes 4 correct fields (A2 stated "
          "`barsukow_uzh_notes:01` and `:06` and got UNKNOWN / NOT_REFUTED) and keeps the 2 wrong ones (A2 left "
          "`:13` unformalized).",
          "- The outside rounds count only partly: A2 read a subset, the specs came from one translation, and on "
          "the fields both readers formalized they agreed rarely (v2: 0 of 4 on kinds and quantifiers). On the "
          "'all items' rows STRICT removes everything A1 decided outside the subset; that is the missing second "
          "reading, not a disagreement.", "",
          "## Which variant (opinion)", "",
          "*Opinion, not a finding.* We would pick STRICT. It is the only variant that removes all six development "
          "fields, and the point of (d) is to say less, never more. VETO_ON_CONFLICT does nothing for soundness on "
          "these data (it removes no wrong field anywhere and adds r2's wrong ones), so it is not a version of (d) "
          "at all. MIXED looks like a middle way but behaves worse than either here: it pays the cost in correct "
          "fields on outside v2 (4) while keeping 2 wrong fields there and 2 on the development rerun, because an "
          "absent reading never vetoes. STRICT's price is real (6 correct fields against 4 wrong where both "
          "pipelines existed, and it will lower coverage further, since two readers rarely formalize the same field "
          "the same way), but on the endpoint it has cost nothing yet, and a gap is reported as a gap while a wrong "
          "field is reported as a result. The numbers are small (single digits per row) and partly from rounds "
          "whose pipelines were not independent, so this is a direction, not an estimate.", "",
          "## The development rerun, field by field (as printed)", "",
          "Every field decided as printed by either reader. The six fields of `RESULTS_dev.md` (decided, all "
          "fields as denominator) are these: five with an expected value that contradicts the verdict and one "
          "with expected UNSURE.", ""]
    L += dev_fields(c)
    L += ["", "## Inputs", "", "| file | sha256 |", "|---|---|"]
    L += [f"| `{p.relative_to(ROOT)}` | `{sha(p)}` |" for p in READ]
    return "\n".join(L) + "\n"


def main(argv: list[str]) -> int:
    text = render()
    if "--write" in argv:
        OUT.write_text(text)
        print(f"wrote {OUT.relative_to(ROOT)}")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
