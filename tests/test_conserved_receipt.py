"""The conserved-quantity benchmark's measured Lean run (claims/conserved/receipts/lean_measured_<commit>.json,
written by tools/measure_conserved.py): it is tied to the code it measured by its key (git tree ids of the key
paths and of each claim file, as the scheme-claims stores), covers every claim of claims/conserved/, names its
host, accepts theorems only on the standard axioms, and the table of docs/derivations.md is generated from it. Fast: no Lean."""

import importlib.util
import json
import subprocess
from pathlib import Path

from physverify.lean_backend import STD_AXIOMS

ROOT = Path(__file__).resolve().parent.parent


def _tool():
    spec = importlib.util.spec_from_file_location("measure_conserved", ROOT / "tools" / "measure_conserved.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_receipt_matches_its_code_and_the_claims():
    mc = _tool()
    (path,) = mc.receipts()
    rec = json.loads(path.read_text())
    assert path.name == f"lean_measured_{rec['commit'][:7]}.json"
    c = mc.ml().commit_with_key(rec["key"])
    assert c is not None, "no commit on HEAD's first-parent history has the code the receipt measured"
    assert subprocess.run(["git", "merge-base", "--is-ancestor", c, "HEAD"], cwd=ROOT).returncode == 0
    assert [r["file"] for r in rec["claims"]] == [p.stem for p in mc.claim_files()]
    assert {"name", "machine", "cpus", "ram_gb", "lean_version", "mathlib_rev"} <= set(rec["host"])
    for r in rec["claims"]:
        for t in r["theorems"]:
            th = rec["theorems"][t["sha"]]
            assert t["status"] == th["status"] and t["axioms"] == th["axioms"]
            if th["status"] == "accepted":
                assert th["exit"] == 0 and set(th["axioms"]) <= STD_AXIOMS
        accepted = [t for t in r["theorems"] if t["status"] == "accepted"]
        assert (r["verdict"] != "UNKNOWN") == bool(accepted)


def test_readme_table_is_the_receipts():
    mc = _tool()
    text = (ROOT / "docs" / "derivations.md").read_text()
    block = text.split(mc.BEGIN, 1)[1].split(mc.END, 1)[0].strip("\n")
    assert block == mc.table(json.loads(mc.receipts()[-1].read_text())), \
        "run: uv run python tools/measure_conserved.py table, and paste it between the conserved-lean markers"
