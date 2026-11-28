"""benchmark/tally.py, the canonical cross-bench tally: it runs no checker, and its rows equal what the results files
state (V2_RESULTS.md, POSTHOC_NARROWING.md, HELDOUT_RESULTS.md, DEV_RESULTS.md, parsed from their text) and the
bench keys of papers/scheme-claims/numbers.tex. Bench v3 is held out: its row is `not scored`."""
import functools
import importlib.util
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "benchmark"


def _load():
    s = importlib.util.spec_from_file_location("tally_under_test", B / "tally.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


T = _load()


@functools.cache
def rows():
    return tuple(T.all_rows())


def find(**want):
    return T.find(list(rows()), **want)


def _table(text: str, first: str) -> dict:
    """The markdown table whose header line starts with "| " + first: {first cell of a row: its cells}."""
    lines = text.splitlines()
    i = next(k for k, line in enumerate(lines) if line.startswith(f"| {first}"))
    out = {}
    for line in lines[i + 2:]:
        if not line.startswith("|"):
            break
        cells = [c.strip() for c in line.strip("|").split("|")]
        out[cells[0]] = cells
    return out


def test_no_checker_runs(monkeypatch):
    """Every scorer's checker entry point raises; the tally still computes every row (from the stored verdicts)."""
    from physverify import reconstruction, schemes

    def boom(*a, **k):
        raise AssertionError("the tally ran the checker")
    m = _load()
    for name in ("run_dev", "run_heldout", "run_v2"):
        monkeypatch.setattr(m._mod(name), "run", boom, raising=False)
    monkeypatch.setattr(m._mod("run_v2"), "pin_run", boom)
    monkeypatch.setattr(schemes, "check", boom)
    monkeypatch.setattr(reconstruction, "check_claim", boom)
    assert len(m.all_rows()) == len(rows())


def test_outcomes_add_up_and_labels():
    for r in rows():
        if r["bench"] == "v3":
            continue
        assert sum(r["outcomes"].values()) == 2 * r["items"], r
        assert r["level"] == ("instance" if r["rule"] == "off" else "sentence")
        frozen = r["split"] == "heldout" and r["rule"] == "off" and r["expected"] in ("frozen", "P")
        assert r["label"] == ("frozen" if frozen else "post-hoc"), r
        assert r["files"] and all(re.fullmatch(r"[0-9a-f]{64}", h) for h in r["files"].values())


def test_v3_is_not_scored_and_not_read():
    (v3,) = [r for r in rows() if r["bench"] == "v3"]
    assert v3["label"] == "not scored" and v3["files"] == {} and v3["outcomes"] is None
    assert "verdicts_*.json" in v3["why"]
    with pytest.raises(NotImplementedError):
        T.v3_adapter({}, None)


# ---------------------------------------------------------------- against the results files

V2_COLS = {"items": 2, "decided_fields": 6, "MATCH": 7, "WRONG": 9, "SPEC_ERROR": 12, "NOT_STATABLE": 13,
           "GAP": 14, "UNSCORED": 15}


def test_v2_results_md():
    R = T._mod("run_v2")
    text = (B / "outside_v2" / "V2_RESULTS.md").read_text()
    lines = [line for line in text.splitlines() if re.match(r"\| (NEW|OLD)/[PED] \|", line)]
    assert len(lines) == 18
    for line in lines:
        c = [x.strip() for x in line.strip("|").split("|")]
        pin, row = c[0].split("/")
        r = find(bench="v2", pin={"NEW": R.NEW, "OLD": R.OLD}[pin], expected=row, set=c[1], rule="off")
        assert c[3] == f"{r['statable']}/{r['items']}"
        assert (int(c[4]), int(c[5])) == (r["statable_by_field"]["alone"], r["statable_by_field"]["with_hypotheses"])
        for k, i in V2_COLS.items():
            assert int(c[i]) == (r[k] if k in r else r["outcomes"][k]), (line, k)


def test_v2_posthoc_narrowing_md():
    R = T._mod("run_v2")
    t = _table((B / "outside_v2" / "POSTHOC_NARROWING.md").read_text(), "| MATCH")
    for name, rule in (("frozen scoring (V2_RESULTS.md)", "off"), ("rule, quantifiers unrecorded", "on"),
                       ("rule, quantifiers annotated", "on, annotated")):
        c = t[name]
        r = find(bench="v2", pin=R.NEW, expected="P", set="all", rule=rule)
        o = r["outcomes"]
        assert [int(c[i]) for i in (1, 3, 4, 5, 6)] == [o["MATCH"], o["WRONG"], o["GAP"], o["UNSCORED"],
                                                         r["decided_fields"]], name


def test_heldout_results_md():
    t = _table((B / "outside" / "HELDOUT_RESULTS.md").read_text(), " | items | stated")
    assert set(t) == set(T.HELDOUT_SETS)
    for s, c in t.items():
        r = find(bench="v1", split="heldout", set=s, rule="off")
        o = r["outcomes"]
        assert c[1:] == [str(x) for x in (r["items"], f"{r['statable']}/{r['items']}", r["readings"],
                                          r["decided_readings"], r["decided_fields"], o["MATCH"], o["WRONG"] + o["BUG"],
                                          c[8], c[9], o["SPEC_ERROR"], o["GAP"], o["UNSCORED"])], s
    # WRONG checker / WRONG reading (c[8], c[9]) are classifications, not outcomes; with 0 WRONG both are 0
    assert all(c[8] == c[9] == "0" for c in t.values())
    al = find(bench="v1", split="heldout", set="all", rule="off")
    v = ", ".join(f"{k} {n}" for k, n in al["verdicts"].items())
    assert f"Verdicts of A1's readings: {v}." in (B / "outside" / "HELDOUT_RESULTS.md").read_text()


def test_dev_results_md():
    text = (B / "outside" / "DEV_RESULTS.md").read_text()
    r = find(bench="v1", split="dev", rule="off")
    sf, o, f, v = r["statable_by_field"], r["outcomes"], r["outcomes_by_field"], r["verdicts"]
    assert (f"**{r['statable']} of {r['items']} dev items** have at least one formal reading: {sf['alone']} for the "
            f"`alone` field, {sf['with_hypotheses']} for `with_hypotheses`") in text
    assert (f"**{r['decided_readings']} of {r['readings']} readings are decided** ({v['VERIFIED']} VERIFIED, "
            f"{v['REFUTED']} REFUTED, all exact") in text
    t = _table(text, "field | MATCH")
    for name, fl in (("alone", "alone"), ("with hypotheses", "with_hypotheses")):
        assert t[name][1:] == [str(f[fl][k]) for k in ("MATCH", "WRONG", "GAP", "UNSCORED")], name
    assert f"All {o['MATCH']} matches rest on narrowed readings" in text
    assert o["WRONG"] == o["BUG"] == 0 and "**0 WRONG in both fields** (and no INCONSISTENT verdict)" in text
    assert f"Every one of the {r['readings']} readings narrows its sentence" in text


# ---------------------------------------------------------------- against numbers.tex

def _numbers() -> dict:
    text = (ROOT / "papers" / "scheme-claims" / "numbers.tex").read_text()
    return dict(re.findall(r"^\\pnset\{([^}]+)\}\{(.*)\}\{paper_numbers\.py::\w+\}$", text, re.M))


def test_numbers_tex_bench_keys():
    n, R = _numbers(), T._mod("run_v2")
    want = {}
    d = find(bench="v1", split="dev", rule="off")
    want |= {"dev.items": d["items"], "dev.stated": d["statable"], "dev.stated.alone": d["statable_by_field"]["alone"],
             "dev.stated.hyp": d["statable_by_field"]["with_hypotheses"], "dev.readings": d["readings"],
             "dev.decided": d["decided_readings"], "dev.undecided": d["readings"] - d["decided_readings"],
             "dev.verified": d["verdicts"]["VERIFIED"], "dev.refuted": d["verdicts"]["REFUTED"],
             "dev.wrong": d["outcomes"]["WRONG"] + d["outcomes"]["BUG"],
             "dev.match.alone": d["outcomes_by_field"]["alone"]["MATCH"],
             "dev.match.hyp": d["outcomes_by_field"]["with_hypotheses"]["MATCH"]}
    for key, s in (("all", "all"), ("nohenrick", T.HELDOUT_SETS[1]), ("clean", T.HELDOUT_SETS[2])):
        h = find(bench="v1", split="heldout", set=s, rule="off")
        want |= {f"heldout.{key}.items": h["items"], f"heldout.{key}.stated": h["statable"],
                 f"heldout.{key}.decided": h["decided_fields"], f"heldout.{key}.match": h["outcomes"]["MATCH"],
                 f"heldout.{key}.wrong": h["outcomes"]["WRONG"] + h["outcomes"]["BUG"]}
    v2 = {s: find(bench="v2", pin=R.NEW, expected="P", set=s, rule="off") for s in T.V2_SETS}
    c = v2["clean"]
    want |= {"v2.all.items": v2["all"]["items"], "v2.contaminated.items": v2["contaminated"]["items"],
             "v2.clean.items": c["items"], "v2.clean.stated": c["statable"], "v2.clean.decided": c["decided_fields"],
             "v2.clean.match": c["outcomes"]["MATCH"], "v2.clean.wrong": c["outcomes"]["WRONG"] + c["outcomes"]["BUG"],
             "v2.clean.specerror": c["outcomes"]["SPEC_ERROR"],
             "posthoc.decided": find(bench="v2", pin=R.NEW, expected="P", set="all", rule="on, annotated")["decided_fields"]}
    assert {k: n[k] for k in want} == {k: str(x) for k, x in want.items()}
