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


def test_dated_lines_cover_section_12():
    hn = _load()
    rows = hn.dated_lines()
    prereg = (ROOT / "benchmark" / "ARTIFACT_PREREG.md").read_text()
    s12 = prereg.split("\n## 12. Dated lines\n", 1)[1].split("\n## 13.", 1)[0]
    assert len(rows) == len(re.findall(r"^- \d{4}-\d{2}-\d{2} ", s12, re.M))
    assert all(r["cls"] in {"AFTER", "BEFORE", "NONE"} for r in rows)
