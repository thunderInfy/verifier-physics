"""papers/artifact-harvest: the committed numbers.tex and generated tables equal a fresh run of
tools/harvest_numbers.py, every macro the paper uses is defined, and the guard table's cited lines hold."""
from __future__ import annotations

import importlib.util
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers" / "artifact-harvest"


def _load():
    spec = importlib.util.spec_from_file_location("harvest_numbers", ROOT / "tools" / "harvest_numbers.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_generated_files_are_current(tmp_path):
    hn = _load()
    files = hn.build()   # raises if a guard site, a dated-line quote or a source key does not hold
    for path, text in files.items():
        fresh = tmp_path / path.name
        fresh.write_text(text)
        assert path.exists(), f"{path.name} is not committed"
        assert path.read_text() == fresh.read_text(), f"{path.name} is stale: run uv run python tools/harvest_numbers.py"


def test_every_macro_used_is_defined_and_sourced():
    defined = {}
    for line in (PAPER / "numbers.tex").read_text().splitlines():
        m = re.match(r"\\hnset\{(\w+)\}\{[^}]*\}% (\S.*)$", line)
        if m:
            defined[m.group(1)] = m.group(2)
    body = "\n".join(l for l in (PAPER / "main.tex").read_text().splitlines() if not l.lstrip().startswith("%"))
    used = set(re.findall(r"\\(?:hn|strip)\{(\w+)\}", body))
    assert used, "main.tex uses no generated number"
    assert not used - set(defined), f"undefined: {sorted(used - set(defined))}"
    assert all(src.strip() for src in defined.values())


def test_guard_sites_hold_their_anchor():
    hn = _load()
    assert hn.GUARDS
    for f, cause, _row, _gid, line, anchor, _what, designed in hn.GUARDS:
        text = (ROOT / f).read_text().splitlines()
        assert anchor in text[line - 1], f"{f}:{line} no longer holds {anchor!r} ({cause})"
        assert designed in {"A-r1", "A-rev", "B-r2", "A-r2"}


def _numbers() -> dict:
    out = {}
    for line in (PAPER / "numbers.tex").read_text().splitlines():
        m = re.match(r"\\hnset\{(\w+)\}\{(.*)\}% ", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def test_round5_stage_b_numbers_add_up_and_match_the_report():
    """The sec:r5b counts: read back from the report and the run records by a second, plain path."""
    num = _numbers()
    rep = json.loads((ROOT / "benchmark" / "claims_r5" / "REPORT_R5_STAGE_B.json").read_text())
    t = rep["totals"]["all"]
    assert rep["stop"] == [] and rep["gate"]["status"] == "identical"
    for key, val in (("rFiveInDomainQueue", t["in_domain_queue_time"]), ("rFiveInDomain", t["in_domain"]),
                     ("rFiveReclassified", t["reclassified_at_adapter_stage"]), ("rFiveReached", t["reached"]),
                     ("rFiveNotReached", t["not_reached"])):
        assert int(num[key]) == val, key
    i = {k: int(v) for k, v in num.items() if k.startswith("rFive") and v.isdigit()}
    assert i["rFiveInDomainQueue"] - i["rFiveReclassified"] == i["rFiveInDomain"]
    assert i["rFiveReached"] + i["rFiveNotReached"] == i["rFiveInDomain"]
    assert i["rFiveReclassAnugaClaims"] + i["rFiveReclassMooseClaims"] == i["rFiveReclassified"]
    assert i["rFiveReclassAnugaKeys"] + i["rFiveReclassMooseKeys"] == i["rFiveReclassKeys"]
    assert i["rFiveScored"] == i["rFiveReached"]
    assert i["rFiveAccepted"] + i["rFiveUnknown"] + i["rFiveCandidate"] + i["rFiveInconclusive"] == i["rFiveScored"]
    assert i["rFiveAcceptedCertified"] + i["rFiveAcceptedWithinBound"] == i["rFiveAccepted"]
    groups = ("Xcal", "Cts", "Moose", "Trixi")
    assert sum(i[f"rFiveNr{g}Claims"] for g in groups) == i["rFiveNotReached"]
    assert sum(i[f"rFiveNr{g}Keys"] for g in groups) == i["rFiveNrFamilyKeys"] + i["rFiveNrNoFKeys"]
    assert i["rFiveNrFamilyClaims"] + i["rFiveNrNoFClaims"] == i["rFiveNotReached"]
    assert i["rFiveNegAccepted"] == i["rFiveNegConfigs"] and i["rFiveNegOrderBelow"] == 0
    assert i["rFiveGateDifferences"] == 0 and i["rFiveGateReruns"] == 2
    # the one CANDIDATE interval: Wilson 95% for 0 of n, recomputed here
    k, n, z = i["rFiveCandidate"], i["rFiveScored"], 1.959963984540054
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    assert num["rFiveCandidateWilson"] == f"[{max(0.0, c - h):.3f}, {c + h:.3f}]"
    # sec:r5b prints no percentage
    body = (PAPER / "main.tex").read_text()
    sec = body.split(r"\label{sec:r5b}", 1)[1].split(r"\section{", 1)[0]
    sec = "\n".join(l for l in sec.splitlines() if not l.lstrip().startswith("%"))
    assert "%" not in sec and "percent" not in sec.lower()


def test_round6_numbers_match_the_report_and_add_up():
    """The sec:r6 counts: read back from REPORT_R6_M3.json and RERUN_COMPARE_R6.json by a second, plain path."""
    num = _numbers()
    r6 = ROOT / "benchmark" / "claims_r6"
    rep = json.loads((r6 / "REPORT_R6_M3.json").read_text())
    for key, val in (("rSixClaims", rep["m3"]["n"]), ("rSixMThree", rep["m3"]["k"]), ("rSixMThreePa", rep["m3p_a"]["k"]),
                     ("rSixMThreePb", rep["m3p_b"]["k"]), ("rSixLsrkClaims", len(rep["m3p_b"]["not_probe_ran"])),
                     ("rSixOther", rep["other"]["count"]), ("rSixSoundItems", rep["soundness_gate"]["items"])):
        assert int(num[key]) == val, key
    assert num["rSixGateA"] == ("passes" if rep["gate_a"]["passes"] else "fails")
    assert num["rSixGateB"] == ("passes" if rep["gate_b"]["passes"] else "fails")
    i = {k: int(v) for k, v in num.items() if k.startswith("rSix") and v.isdigit()}
    assert i["rSixMThree"] + i["rSixNotReached"] == i["rSixClaims"]
    assert i["rSixNrCompiledClaims"] + i["rSixNrResolutionClaims"] == i["rSixNotReached"]
    assert i["rSixAccepted"] + i["rSixCandidate"] + i["rSixUnknown"] == i["rSixMThree"]
    assert i["rSixMThreePa"] - i["rSixLsrkClaims"] == i["rSixMThreePb"]
    assert i["rSixFreshKeys"] + i["rSixKeptKeys"] == i["rSixReachedKeys"]
    assert i["rSixReachedKeys"] + i["rSixNrCompiledKeys"] + i["rSixNrResolutionKeys"] == i["rSixKeys"]
    # keys vs claims: one key per claim except the shared ones
    assert i["rSixKeys"] == i["rSixClaims"] - i["rSixSharedKeyClaims"] + i["rSixSharedKeys"]
    cmp_ = json.loads((r6 / "RERUN_COMPARE_R6.json").read_text())
    assert cmp_["agree_all"] and i["rSixRerunAgree"] == cmp_["n"] == i["rSixClaims"]
    # the table's total line equals the counts
    tab = (PAPER / "r6_reach_table.tex").read_text()
    assert f"all & & & & {i['rSixKeys']} & {i['rSixClaims']} &" in tab
    # the fill finding: one claim moves, from 4 to null, and it is the audit's one contradicted fill
    audit = json.loads((ROOT / "benchmark" / "claims_r7" / "AUDIT_FILL_R7.json").read_text())
    row = next(r for r in audit["rows"] if r["evidence_contradicts"] == "yes")
    assert row["key"] == f"{num['fillChangedRepo']}#{num['fillChangedNum']}"
    assert int(num["fillOldOrder"]) == row["value"] and num["fillNewOrder"] == "null"
    assert num["fillChanged"] == "1" and int(num["fillRFiveFills"]) == audit["totals"]["recomputed_r5_fills"]
    # sec:r6 prints no percentage
    body = (PAPER / "main.tex").read_text()
    sec = body.split(r"\label{sec:r6}", 1)[1].split(r"\section{", 1)[0]
    sec = "\n".join(l for l in sec.splitlines() if not l.lstrip().startswith("%"))
    assert "%" not in sec and "percent" not in sec.lower()


def test_round7_numbers_match_the_reports_and_add_up():
    """The sec:r7 counts and G1 values: read back from REPORT_RECLASS_R7.json and REPORT_G1_R7.json by a plain path."""
    from fractions import Fraction
    num = _numbers()
    r7 = ROOT / "benchmark" / "claims_r7"
    rc = json.loads((r7 / "REPORT_RECLASS_R7.json").read_text())
    rows = rc["count_chain"]["rows"]
    counts = [r["count"] for r in rows]
    i = {k: int(v) for k, v in num.items() if k.startswith("rSeven") and v.isdigit()}
    # the chain the paper states: 36 = 23 + 13; 23 -> 15; 13 -> 12
    assert (i["rSevenQueue"], i["rSevenPrereg"], i["rSevenReclass"]) == (counts[0], counts[1], counts[2])
    assert i["rSevenQueue"] == i["rSevenPrereg"] + i["rSevenReclass"]
    assert i["rSevenPrereg"] - i["rSevenUnderSpec"] - i["rSevenNoRhs"] == i["rSevenAfter"] == rc["denominators"]["after_entry"]
    assert i["rSevenPrereg"] == rc["denominators"]["preregistered"]
    assert i["rSevenReclass"] - i["rSevenMoose"] == i["rSevenReclassAfter"]
    assert i["rSevenReachedRSix"] + i["rSevenPrecheck"] + i["rSevenPending"] == i["rSevenAfter"]
    assert i["rSevenAnuga"] + i["rSevenParked"] + i["rSevenDeNr"] == i["rSevenReclassAfter"]
    assert i["rSevenUnderSpec"] + i["rSevenNoRhs"] == len(rc["moved"])
    assert i["rSevenPostHocRows"] == sum(r["post_hoc"] for r in rows) and i["rSevenRows"] == len(rows)
    # the table: one line per row; post hoc exactly where the JSON says so
    tab = [l for l in (PAPER / "r7_count_table.tex").read_text().splitlines() if re.match(r"\d+ & \d+ & ", l)]
    assert len(tab) == len(rows)
    for k, (line, r) in enumerate(zip(tab, rows)):
        assert line.startswith(f"{k} & {r['count']} & ")
        assert line.endswith("& post hoc\\\\") == r["post_hoc"]
        assert (r["licensed_by"] is None) == (" & -- & " in line)
    # G1
    g = json.loads((r7 / "REPORT_G1_R7.json").read_text())
    by = {c["claim"]: c for c in g["claims"]}
    c0, c1 = by["trixi-framework/Trixi.jl#0"], by["trixi-framework/Trixi.jl#1"]
    assert num["gOneZeroSha"] == c0["member_sha256"][:8] and num["gOneOneSha"] == c1["member_sha256"][:8]
    assert num["gOneZeroVerdict"] == num["gOneOneVerdict"] == "ACCEPTED"
    assert num["gOneZeroMatch"] == num["gOneOneMatch"] == "MATCH"
    assert all(c0["verdict"]["orders"][k][s] == "VERIFIED" for k in ("1", "2") for s in ("autonomous", "nonautonomous"))
    assert int(num["gOneZeroVerOrder"]) == 2
    assert c1["verdict"]["orders"]["3"]["nonautonomous"] == "COMPUTED-WITHIN-BOUND"
    assert int(num["gOneReached"]) == len(g["denominators"]["g1_claims_reached"]) == i["rSevenPending"]
    assert i["rSevenReachedNow"] == i["rSevenReachedRSix"] + int(num["gOneReached"])
    assert num["gOneRewrites"] == "0" and num["gOneWriters"] == "1" and num["gOneSmokePass"] == num["gOneKeys"] == "2"
    st = {r["row"]: r for r in c1["bound_line"]["stage_rows"]}
    assert num["gOneOneRowsOff"] == "3, 4, 6, 8"
    row8 = st[int(num["gOneOneTightRow"])]
    assert abs(Fraction(row8["c_minus_row_sum"])) == Fraction(1, 2 ** int(num["gOneOneTightResExp"]))
    assert int(num["gOneOneTightResExp"]) == int(num["gOneOneRowMaxExp"]) == 55
    assert Fraction(1, 2 ** 54) <= Fraction(row8["bound"]) < Fraction(1, 2 ** 54) * (1 + Fraction(1, 10 ** 9))
    assert num["gOneOneTightBoundExp"] == "54" and num["gOneOneTightFactor"] == "2"
    assert num["gOneMembers"] == str(len(g["secondary_blas_line"]["perk3_rows"])) and num["gOneThreads"] == "1, 2 and 4"
    assert num["gOneBlasFourEqExp"] == "54" and num["gOneSpecRelExp"] == "14"
    # sec:r7 prints no percentage and every \hn in it is defined (the global test checks the source line)
    body = (PAPER / "main.tex").read_text()
    sec = body.split(r"\label{sec:r7}", 1)[1].split(r"\section{", 1)[0]
    sec = "\n".join(l for l in sec.splitlines() if not l.lstrip().startswith("%"))
    assert "%" not in sec and "percent" not in sec.lower()
    assert "proven" not in sec.lower()


def test_round7_generator_fails_closed_on_a_missing_key(tmp_path, monkeypatch):
    """A report without a field the paper reads stops the generator; it never writes a default."""
    hn = _load()
    src = ROOT / "benchmark" / "claims_r7"
    work = tmp_path / "claims_r7"
    work.mkdir()
    for name in ("PREREG_R7.md", "REPORT_RECLASS_R7.json", "REPORT_G1_R7.json", "REPORT_G1_R7.md", "SPIKE_G1_R7.md"):
        (work / name).write_bytes((src / name).read_bytes())
    (work / "g1_writers").mkdir()
    for name in ("SMOKE_G1_R7.json", "FREEZE_G1_R7.json"):
        (work / "g1_writers" / name).write_bytes((src / "g1_writers" / name).read_bytes())
    monkeypatch.setattr(hn, "R7", work)
    monkeypatch.setattr(hn, "rel", lambda p: p.as_posix())   # the copies are outside the repository
    hn.round7(hn.Numbers())   # the copy as is: passes
    rc = json.loads((work / "REPORT_RECLASS_R7.json").read_text())
    del rc["denominators"]["after_entry"]
    (work / "REPORT_RECLASS_R7.json").write_text(json.dumps(rc))
    import pytest
    with pytest.raises(KeyError):
        hn.round7(hn.Numbers())
    (work / "REPORT_RECLASS_R7.json").write_bytes((src / "REPORT_RECLASS_R7.json").read_bytes())
    g = json.loads((work / "REPORT_G1_R7.json").read_text())
    (work / "REPORT_G1_R7.json").write_text(json.dumps(g) + "\n")   # bytes differ from the PIN
    with pytest.raises(SystemExit, match="PIN"):
        hn.round7(hn.Numbers())


def test_dated_lines_cover_section_12():
    hn = _load()
    rows = hn.dated_lines()
    prereg = (ROOT / "benchmark" / "ARTIFACT_PREREG.md").read_text()
    s12 = prereg.split("\n## 12. Dated lines\n", 1)[1].split("\n## 13.", 1)[0]
    assert len(rows) == len(re.findall(r"^- \d{4}-\d{2}-\d{2} ", s12, re.M))
    assert all(r["cls"] in {"AFTER", "BEFORE", "NONE"} for r in rows)
