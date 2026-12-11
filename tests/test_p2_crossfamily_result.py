"""Paper 2 cross-family reader, STEP 6: the result entry, pinned and indexed, its (a)-(d) rows recomputed from the
readings, the "lower" rule's outcome against the report's overlap flags, and the C2 files it cites by sha256."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest
from conftest import prereg_index

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmark" / "crossfamily"))
import measures as M  # noqa: E402
import report_step5 as R  # noqa: E402
import staging as S  # noqa: E402

PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261211T173533Z-p2-cross-family-reader-result.md"
ENTRY_SHA256 = "4312fb494234ee50b5c04587edc724c846698074acf04e9c1abbe66c1e3a7c39"
C2 = {
    "benchmark/crossfamily/c2/c2_verdicts_lead_research.md":
        "2ce8d49c84b4265fd2fe2b939227e1f1fa38766a332d2415c76c492fa47d4cd6",
    "benchmark/crossfamily/c2/c2_verdicts_lead_technical.md":
        "6634e954495566153d607e0e77617c61d9cbb15cf49b73f3e5d3c901d1bf370d",
    "benchmark/crossfamily/c2/c2_reconciliation.md":
        "83be1043ae2a4b7d652ee6f9e8692dadec4170d63b1692a0039bea1f599f9abc",
}
ROW_NAME = {"set1_A1": "set 1 vs A1 (primary)", "set1_A2": "set 1 vs A2 (second reader)",
            "set2_A1": "set 2 vs A1 (primary)", "set2_A2": "set 2 vs A2 (second reader)",
            "set3_A1": "set 3 vs A1 (paper's primary)", "set3_A2": "set 3 vs A2 (second reader)",
            "v3_r1": "set 3 vs re-read r1", "v3_r2": "set 3 vs re-read r2",
            "v4_r1": "set 4 vs r1 (primary)", "v4_r2": "set 4 vs r2 (second reader)"}


@pytest.fixture(scope="module")
def text():
    return ENTRY.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def rows():
    loaded = R.loaded()
    return M.cross_report({s: (loaded[s]["readings"], loaded[s]["status"]) for s in S.EVAL_SETS})


def test_entry_is_pinned_and_indexed(text):
    assert S.sha256_bytes(ENTRY.read_bytes()) == ENTRY_SHA256
    first = text.split("\n", 1)[0]
    assert first.startswith("- 2026-12-11 RESULT ENTRY PAPER 2 CROSS-FAMILY READER, STEP 6")
    assert f"| `{ENTRY.name}` | {first} |" in prereg_index().render()
    for e in ("20261211T110633Z-p2-cross-family-reader-step0.md", "20261211T125431Z-p2-cross-family-reader-step2-"
              "predictions.md", "20261211T144559Z-p2-cross-family-reader-step1-pilot.md",
              "20261211T160247Z-p2-cross-family-reader-step3-runs.md"):
        assert f"`{e}`" in first


def test_cited_files_by_sha256(text):
    for rel, sha in C2.items():
        assert S.file_sha(rel) == sha, rel
        assert f"`{Path(rel).name}` {sha}" in text, rel
    for rel in ("benchmark/crossfamily/out/REPORT_STEP5.md", "benchmark/crossfamily/within_family.txt",
                "benchmark/crossfamily/predictions/predictions_lead_research.md",
                "benchmark/crossfamily/predictions/predictions_lead_technical.md", "benchmark/READING_POLICY.md"):
        assert re.search(rf"`{re.escape(rel)}` (sha256 )?{S.file_sha(rel)}", text), rel


def test_primary_typing_rows_as_the_entry_states(rows, text):
    comp = [r for r in rows if r["kind"] == "comparison" and r["typing"] == "primary"]
    assert len(comp) == len(ROW_NAME)
    for r in comp:
        a, k = r["agreement"], r["kinds"]
        c, c2, d = r["c_in_full_primary_none"], r["c2_in_part_primary_none"], r["d_both_none"]
        cell = (f"| {ROW_NAME[r['vs']]} | " + ("" if r["pinned"] else f"\"{r['label']}\" | ") +
                f"{a['same']}/{a['n']} ({a['wilson95'][0]}-{a['wilson95'][1]}) | {a['same_stated_or_not']}/{a['n']} |")
        assert cell in text, cell
        line = next(x for x in text.splitlines() if cell in x)
        if r["pinned"]:
            f = line.strip().strip("|").split(" | ")
            assert f[4] == f"{k['same']}/{k['n']}" and f[5] == str(len(c)), f
            assert f[6].startswith(str(len(c2))) and f[7].startswith(str(len(d))), f
        else:
            assert line.endswith(f"| {k['same']}/{k['n']} | {len(c)} | {len(c2)} | {len(d)} |"), line
    # the headline rows are exactly the pinned ones, and every block carries the measured difference
    assert {r["vs"] for r in comp if r["pinned"]} == {"v3_r1", "v3_r2", "v4_r1", "v4_r2"}
    assert text.count(f"\"{M.CAVEAT}\"") >= 3


def test_lower_rule_outcome_follows_the_reports_overlap_flags(text):
    rep = R.REPORT.read_text(encoding="utf-8")
    flags = re.findall(r"Wilson intervals overlap the within-family one: (True|False)", rep)
    assert flags and set(flags) == {"True"}     # every flag overlaps, so no set may be called lower
    for s in S.EVAL_SETS:
        assert re.search(rf"Set {s} \(.*?\): not distinguishable at this n\.", text), s
    low = text.lower()
    assert " is lower" not in low and "lower than the within" not in low


def test_c2_both_numbers_and_disclosures(text):
    for s in ("agreed on 11 of 15 verdicts ((c) 9/9, (c') 2/6)", "CORRECT 9, WRONG 0",
              "\"settled by one exchange from the policy text; all four by the lead (technical)'s concession\"",
              "is not independent confirmation", "deference", "two sessions of one model (claude-opus-5-5)",
              "No specialist read any sentence", "checked by the team, no specialist",
              "Agreement is not correctness", "Two model families are not independent readers",
              "In full on layer A is an upper bound", "never added to (c)"):
        assert s in text, s
    for i, v in (("gottlieb_shu_1998_tvdrk:05", "CORRECT"), ("gottlieb_shu_tadmor_2001_ssp:09", "CORRECT"),
                 ("zhang_shu_2010_euler_positivity:08", "CORRECT"), ("chen_shu_2017_esdg:10", "CORRECT"),
                 ("gottlieb_shu_tadmor_2001_ssp:06", "WRONG"), ("chandrashekar_2019_dg_notes:03", "WRONG")):
        assert f"| {i} | {v} |" in text, i
