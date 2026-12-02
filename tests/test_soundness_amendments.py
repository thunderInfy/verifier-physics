"""The soundness amendments (a)-(d) of 2026-12-02 (benchmark/READING_POLICY_PREREG.md, section 11, the line after
the development rerun; docs/dev-rerun-wrong-fields.md is the classification of the six wrong fields).

(a) `excludes` in the registry, the audit (docs/kind-exclusions.md) and the refusal of `run_later.exclusion_errors`;
(b) printed decimals (`run_later.printed_rounding`); (c) row B01 and a sentence that states a second operator
(`reading_layer_b.states_second_operator`); (d) a field is decided only if both pipelines decide it alike
(`run_later.amended`), and the development p under (a)-(d) (`dev_p.py --amended`, RESULTS_dev_amended.md).
DEVELOPMENT, NOT A RESULT.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import re
from fractions import Fraction
from pathlib import Path

import pytest

from physverify.claimkinds import KINDS
from physverify.schemes import ssp_class

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmark"
LATER = BENCH / "later_readings"
DEV = LATER / "DEV_PIN.md"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = _load("run_later_for_soundness", BENCH / "run_later.py")
B = L.layer_b
D = _load("dev_p_for_soundness", LATER / "dev_p.py")


def prereg_line() -> str:
    text = (BENCH / "READING_POLICY_PREREG.md").read_text(encoding="utf-8")
    block = text.split("<!-- later-readings-followup:begin -->", 1)[1].split("<!-- later-readings-followup:end -->")[0]
    return block.split("- 2026-12-02. Amendment after the development rerun", 1)[1]


def items(part: str) -> dict:
    pin = L.load_pin(DEV, part)
    return {it["id"]: it for it in map(json.loads, (ROOT / pin["items"]).read_text().splitlines()) if it}


def readings(part: str, r: str) -> dict:
    return json.loads((ROOT / L.load_pin(DEV, part)["readers"][r]).read_text())


# ---------------------------------------------------------------- the line itself

def test_the_line_is_in_section_11():
    line = " ".join(prereg_line().split())
    for phrase in ("(a) Exclusions.", "(b) Printed decimals.", "(c) Downwind SSP.", "(d) Two pipelines must agree.",
                   "set 5 stays on hold until p_dev is recomputed under (a)-(d)"):
        assert phrase in line


# ---------------------------------------------------------------- (a) exclusions

def test_the_registry_records_the_exclusion_and_the_audit_lists_every_kind():
    assert {k for k, v in KINDS.items() if v.get("excludes")} == {"godunov_order_barrier"}
    assert "integer nu" in KINDS["godunov_order_barrier"]["excludes"]
    rows = [r for r in (ROOT / "docs" / "kind-exclusions.md").read_text().splitlines() if r.startswith("| `")]
    names = [re.match(r"\| `([^`]+)` \|", r)[1] for r in rows]
    assert names == list(KINDS)                          # every kind once, in the registry's order
    for name, row in zip(names, rows):
        cell = row.split(" | ")[1]
        assert cell.startswith("none") != bool(KINDS[name].get("excludes")), name
        assert re.search(r"physverify/claimkinds\.py:\d+", row), name


def test_the_validator_refuses_r2s_barrier_entry_and_passes_r1s():
    r2 = json.loads((LATER / "specs_dev_v3_r2.json").read_text())
    r1 = json.loads((LATER / "specs_dev_v3_r1.json").read_text())
    errs = L.exclusion_errors(r2)
    assert len(errs) == 2 and all(e.startswith("shu_am257_notes:08 claim 0, field ") for e in errs)
    assert all("godunov_order_barrier" in e and "State the range" in e for e in errs)
    assert L.exclusion_errors(r1) == []
    r1_entry = next(e for e in r1["entries"] if e["id"] == "shu_am257_notes:08" and "spec" in e)
    assert {r1_entry["relations"][f]["spec_cfl"] for f in L.FIELDS} == {"range"}
    # the command line: --validate-specs PATH
    assert L.main(["--validate-specs", str(LATER / "specs_dev_v3_r2.json")]) == 2
    assert L.main(["--validate-specs", str(LATER / "specs_dev_v3_r1.json")]) == 0
    # either word alone is refused; a kind with no exclusion is not
    one = copy.deepcopy(r1)
    e = next(x for x in one["entries"] if x["id"] == "shu_am257_notes:08" and "spec" in x)
    e["relations"]["alone"]["cfl"] = "same"
    assert len(L.exclusion_errors(one)) == 1
    e["kind"] = "tvd_monotone_class"
    assert L.exclusion_errors(one) == []


def test_no_other_dev_or_v4_bundle_states_an_excluded_case():
    for name in ("specs_dev_v4_r1.json", "specs_dev_v4_r2.json", "specs_v4_r1.json", "specs_v4_r2.json"):
        assert L.exclusion_errors(json.loads((LATER / name).read_text())) == [], name
