"""Round 5 STAGE A INPUTS line (benchmark/ARTIFACT_PREREG.md s15): benchmark/claims_r5/inputs_hash.py, the committed
benchmark/claims_r5/INPUTS_R5.txt and the hashes the line states. A later edit to any hashed writer input, bundle or
pinned stage B decision file fails here."""
import hashlib
import importlib.util
import re
import shutil
from pathlib import Path

import pytest

from conftest import prereg_index

ROOT = Path(__file__).resolve().parents[1]
R5 = ROOT / "benchmark" / "claims_r5"
PREREG = ROOT / "benchmark" / "ARTIFACT_PREREG.md"
PREFIX = "- STAGE A INPUTS (2026-12-06):"
# sha256 of ARTIFACT_PREREG.md up to (not including) the STAGE A INPUTS line: every earlier line, the s15
# CLARIFICATION and ADAPTER RULES lines included, stays byte-identical.
BEFORE_SHA = "7e70479ce4d829abe6ed8fc8fca7f04c7bfc93743c2f8e07298408445a57dc01"
# Disclosure (c): the two xgcm/xgcm dev dry runs, before (w1: one claim) and after (w1b: []) the scope rule.
DEV_FILES = {
    "benchmark/claims_r5/dev/out/xgcm__xgcm/w1/claims.json":
        "fb4d8021715ac0926848092a3a8d6e12dd02ce0538f4e3199ea966f7c474f89b",
    "benchmark/claims_r5/dev/out/xgcm__xgcm/w1/claims.json.clean.json":
        "80ade13845ecfb08ba9c94781cf44e804ce54e7a6a130decceaa144ed4967a7a",
    "benchmark/claims_r5/dev/out/xgcm__xgcm/w1b/claims.json":
        "37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570",
    "benchmark/claims_r5/dev/out/xgcm__xgcm/w1b/claims.json.clean.json":
        "adc804efa6662b7d5ad759d04c597da3c523de559d4e66adbfb5b61499b227ec",
}

spec = importlib.util.spec_from_file_location("r5_inputs_hash", R5 / "inputs_hash.py")
IH = importlib.util.module_from_spec(spec)
spec.loader.exec_module(IH)


def _line() -> str:
    lines = [ln for ln in prereg_index().lines() if ln.startswith(PREFIX)]
    assert len(lines) == 1
    return lines[0]


def _stated() -> dict:
    # '<file> sha256 <hex>', or '<file> (<note>) sha256 <hex>' (verdict_r5.py)
    return dict(re.findall(r"(\S+)(?: \([^()]*\))? sha256 ([0-9a-f]{64})", _line()))


def test_line_placed_right_after_adapter_rules_and_earlier_text_unchanged():
    text = PREREG.read_bytes()
    i = text.index(PREFIX.encode())
    assert hashlib.sha256(text[:i]).hexdigest() == BEFORE_SHA
    before = text[:i].decode("utf-8").splitlines()
    assert before[-1].startswith("- 2026-12-06 s15 ADAPTER RULES")
    assert before[-2].startswith("- 2026-12-06 s15 CLARIFICATION")
    s15 = text.decode("utf-8").index("## 15. Round 5")
    assert "\n## " not in text.decode("utf-8")[s15 + 1:i]     # still inside s15


def test_line_hashes_match_tree():
    res = IH.compute()
    st = _stated()
    for name, h in res["writer_inputs"].items():
        assert st[name] == h, name
    for name, h in res["decision_code"].items():
        key = "benchmark/stepmap/report_r4.py" if name == "../stepmap/report_r4.py" else name
        assert st[key] == h, name
    assert st["benchmark/claims_r5/INPUTS_R5.txt"] == IH.file_sha(R5 / IH.INPUTS_TXT)
    assert f"in REPOS.md order) {res['combined']};" in _line()
    # REPOS.md is the one PIN s15 already pinned: same hash
    assert st["REPOS.md"] == "a88838fbee8996ed89dfe4b593bcb72478b6515cfb12b827ebfe0ce337446fe6"
    assert "verdict_r5.py (as changed under the s15 ADAPTER RULES line) sha256 " in _line()


def test_dev_dry_runs_cited_with_hashes():
    st = _stated()
    for rel, h in DEV_FILES.items():
        assert st[rel] == h, rel
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == h, rel
    assert (ROOT / "benchmark/claims_r5/dev/out/xgcm__xgcm/w1b/claims.json").read_text().strip() == "[]"


def test_inputs_txt_matches_tree():
    res = IH.compute()
    assert (R5 / IH.INPUTS_TXT).read_text(encoding="utf-8") == IH.render_inputs_txt(res)
    assert len(res["bundles"]) == 26 and [r for r, _ in res["bundles"]] == IH.repos()


def test_line_disclosure_items_and_named_tests_exist():
    ln = _line()
    for item in "abcdefg":
        assert f"({item}) " in ln, item
    for s in ("pyGIMLi 116 to 66", "simpeg 88 to 42", "xgcm/xgcm", "report_r5.py is not pinned",
              "voids the writers already run", "adapter tooling"):
        assert s in ln, s
    names = re.findall(r"\b(test_\w+)\b(?!\.py)", ln)
    assert len(names) >= 3
    src = (ROOT / "tests" / "test_claims_r5_report.py").read_text(encoding="utf-8")
    for n in names:
        assert f"def {n}(" in src, n


def test_deterministic():
    assert IH.compute() == IH.compute()
    assert IH.render_inputs_txt(IH.compute()) == IH.render_inputs_txt(IH.compute())


def _copy_tree(tmp_path: Path, repos: list[str]) -> Path:
    r5 = tmp_path / "claims_r5"
    for name in IH.WRITER_INPUTS + IH.DECISION_CODE:
        dst = (r5 / name).resolve()     # ../stepmap/report_r4.py lands in tmp_path/stepmap/
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(R5 / name, dst)
    for r in repos:
        shutil.copytree(IH.bundle_dir(r), IH.bundle_dir(r, r5))
    return r5


@pytest.mark.parametrize("which", ["MANIFEST.json", "content"])
def test_one_byte_change_moves_bundle_and_combined(tmp_path, which):
    rs = IH.repos()
    r5 = _copy_tree(tmp_path, rs)
    base = IH.compute(r5)
    assert base == IH.compute()
    k = 19  # simpeg/simpeg
    d = IH.bundle_dir(rs[k], r5)
    f = d / "MANIFEST.json" if which == "MANIFEST.json" else sorted(
        p for p in d.rglob("*") if p.is_file() and p.name != "MANIFEST.json")[0]
    b = bytearray(f.read_bytes())
    b[len(b) // 2] ^= 1
    f.write_bytes(bytes(b))
    new = IH.compute(r5)
    assert new["bundles"][k][1] != base["bundles"][k][1]
    assert [h for i, (_, h) in enumerate(new["bundles"]) if i != k] == \
        [h for i, (_, h) in enumerate(base["bundles"]) if i != k]
    assert new["combined"] != base["combined"]


def test_renamed_file_moves_bundle_digest(tmp_path):
    rs = IH.repos()[:1]
    d = tmp_path / "b"
    shutil.copytree(IH.bundle_dir(rs[0]), d)
    h0 = IH.bundle_digest(d)
    f = sorted(p for p in d.rglob("*") if p.is_file() and p.name != "MANIFEST.json")[0]
    f.rename(f.with_name(f.name + "x"))
    assert IH.bundle_digest(d) != h0


def test_writer_input_change_detected(tmp_path):
    r5 = _copy_tree(tmp_path, IH.repos())
    base = IH.compute(r5)
    with open(r5 / "WRITER_BRIEF.md", "a", encoding="utf-8") as fh:
        fh.write(" ")
    assert IH.compute(r5)["writer_inputs"]["WRITER_BRIEF.md"] != base["writer_inputs"]["WRITER_BRIEF.md"]


def test_dev_bundle_not_included(tmp_path):
    dev = R5 / "dev" / "docs"
    assert any(dev.iterdir())
    devnames = {p.name for p in dev.iterdir()}
    assert not devnames & {r.replace("/", "__") for r in IH.repos()}
    r5 = _copy_tree(tmp_path, IH.repos())
    base = IH.compute(r5)
    shutil.copytree(dev, r5 / "dev" / "docs")
    for n in devnames:   # a stray dev bundle next to the 26 is not read either
        shutil.copytree(dev / n, r5 / "docs" / n)
    assert IH.compute(r5) == base
    assert "xgcm" not in (R5 / IH.INPUTS_TXT).read_text(encoding="utf-8")
