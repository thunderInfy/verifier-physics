"""research/milestone-order2/limit-tool: exact limits, refusals, and the recorded Lean run belongs to these files.

Lean is not run here: the generated files are written again and must be the ones Lean accepted."""
import json
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "research/milestone-order2/limit-tool"
OUT = DIR / "examples"
RECORD = json.loads((OUT / "results.json").read_text())
MUTANTS = json.loads((DIR / "mutants.json").read_text())
README = (DIR / "README.md").read_text()
KNOWN = {"minmod": "7/8", "van Leer": "3/4", "van Albada, 0 for r <= 0": "7/8", "min(r + 8r^2, 2r, 2)": "31/40",
         "min(r^2, 1)": "47/48", "superbee": "3/4", "ospre": "13/16", "rational peak": "44/45",
         "jump, not attained": "8/9", "no loss": "1"}
IRRATIONAL = {"irrational above 7/8", "irrational below 7/8"}
REFUSED = {"gap": "gap", "overlap": "overlap", "pole": "pole", "negative": "out of class", "above 2": "out of class",
           "slope above 2": "out of class", "jump at 0": "out of class", "ends early": "gap",
           "not a number": "unsupported"}
AXIOMS = {"Classical.choice", "Quot.sound", "propext"}


def ask(code: str, *args):
    """What this code prints as JSON, in a process of its own, so that no module name of the tool stays loaded here."""
    head = "import json, sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1])\n"
    done = subprocess.run([sys.executable, "-c", head + code, str(DIR), *map(str, args)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def tool(source: Path, out: Path):
    done = subprocess.run([sys.executable, DIR / "limit_tool.py", source, "--out", out, "--no-lean"],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return json.loads((out / "results.json").read_text())


@pytest.fixture(scope="module")
def again(tmp_path_factory):
    folder = tmp_path_factory.mktemp("limits")
    return folder, tool(DIR / "examples.json", folder)


def test_the_exact_limits(again):
    limits = again[1]["limiters"]
    assert set(limits) == set(KNOWN) | IRRATIONAL
    assert {n: limits[n]["limit"]["value"] for n in KNOWN} == KNOWN
    assert all("minimal_polynomial" in limits[n]["limit"] for n in IRRATIONAL)
    assert {n for n, r in limits.items() if r["supremum_attained"] is False} >= {"jump, not attained"}
    assert limits["no loss"]["supremum_at"] == []


def loss(num, den, r):
    """(p - 2q)^2 / (8 p (1 - q)) where p > 2q, else 0, from the formula itself."""
    phi = sum(c * r ** k for k, c in enumerate(num)) / sum(c * r ** k for k, c in enumerate(den))
    p, q = phi / r, r / (1 + 2 * r)
    return (p - 2 * q) ** 2 / (8 * p * (1 - q)) if p > 2 * q else Fraction(0)


def test_the_loss_on_a_grid_stays_below_the_limit_and_comes_close(again):
    """By sampling, so no proof, but with nothing shared with the search."""
    for name, pieces in json.loads((DIR / "examples.json").read_text()).items():
        limit, most = again[1]["limiters"][name]["limit"], Fraction(0)
        for p in pieces:
            num, den, a = [Fraction(c) for c in p["num"]], [Fraction(c) for c in p["den"]], Fraction(p["from"])
            for k in range(1, 400):
                x = Fraction(k, 400)
                r = a + x / (1 - x) if p["to"] == "inf" else a + (Fraction(p["to"]) - a) * x
                most = max(most, loss(num, den, r))
        low, high = 2 * [Fraction(limit["value"])] if "value" in limit else map(Fraction, limit["interval"])
        assert low - Fraction(1, 100) < 1 - most and 1 - most >= low, name
        assert 1 - most < high + Fraction(1, 100), name


def test_the_irrational_limits_are_roots_in_their_interval(again):
    for name in IRRATIONAL:
        limit = again[1]["limiters"][name]["limit"]
        a, b = map(Fraction, limit["interval"])
        ends = [sum(c * x ** k for k, c in enumerate(limit["minimal_polynomial"])) for x in (a, b)]
        assert a < b and ends[0] * ends[1] < 0


def test_the_refusals(tmp_path):
    limiters = tool(DIR / "refused.json", tmp_path)["limiters"]
    assert {n: (r["status"], r["kind"]) for n, r in limiters.items()} == {n: ("REFUSED", k) for n, k in REFUSED.items()}
    assert not list(tmp_path.glob("*.lean"))


def test_the_recorded_run_belongs_to_these_files(again):
    """The same text comes out again, and it is the text with the recorded hash."""
    folder, now = again
    assert now["input_sha256"] == RECORD["input_sha256"] and now["tool"] == RECORD["tool"]
    own = "research/milestone-order2/limit-tool/LimitCert.lean"
    assert now["lean_modules"][own] == RECORD["lean_modules"][own]
    assert {p.name for p in OUT.glob("*.lean")} == {r["lean_file"] for r in RECORD["limiters"].values()}
    for name, then in RECORD["limiters"].items():
        fresh = now["limiters"][name]
        assert (folder / fresh["lean_file"]).read_bytes() == (OUT / then["lean_file"]).read_bytes(), name
        assert fresh["lean_sha256"] == then["lean_sha256"]
        assert fresh["limit"] == then["limit"] and fresh["claims"] == then["claims"]


def test_every_example_was_proved_with_the_standard_axioms():
    for name, r in RECORD["limiters"].items():
        assert r["status"] == "PROVED" and r["lean_exit"] == 0, name
        assert r["definition_check"]["points"] >= 10 and r["definition_check"]["complaints"] == []
        wanted = {"phi_inClass", "phi_range_iff"} | (
            {"phi_tv_iff"} if "phi_tv_iff" in str(r["axioms"]) else {"phi_tv_kept", "phi_tv_fails"})
        assert wanted <= {t.split(".")[-1] for t in r["axioms"]}
        assert all(set(used) <= AXIOMS for used in r["axioms"].values())
        assert ("open between" in r["claims"]["total_variation"]) == ("phi_tv_kept" in str(r["axioms"]))


def test_nothing_is_proved_without_lean(again):
    assert {r["status"] for r in again[1]["limiters"].values()} == {"FOUND, NOT PROVED"}


def test_no_file_skips_a_proof():
    paths = [DIR / "LimitCert.lean", *OUT.glob("*.lean")]
    code = ("from pathlib import Path; from limit_lean import FORBIDDEN\n"
            "print(json.dumps([p for p in sys.argv[2:] if FORBIDDEN.search(Path(p).read_text())]))")
    assert ask(code, *paths) == []
    probe = "from limit_lean import FORBIDDEN; print(json.dumps([bool(FORBIDDEN.search(s)) for s in sys.argv[2:]]))"
    assert ask(probe, "by sorry", "by native_decide", "axiom a : 1 = 2", "by simp") == [True, True, True, False]


def test_the_check_of_the_definition_sees_a_wrong_definition():
    """Lean's answer is played here: right values pass, one changed value or one error in Lean does not."""
    code = """
import check_definition as c
pieces = json.load(open(sys.argv[2]))["minmod"]
items = [("minmod", "Minmod", pieces, {"value": "7/8"}, "ℚ")]
text = c.lean_file(items)
values = [str(c.input_value(pieces, r)) for r in c.points(pieces)]
line = next(i for i, t in enumerate(text.splitlines(), 1) if t.startswith("example"))
said = lambda v: '"Minmod: ' + " ".join(v) + '"'
print(json.dumps([len(c.compare(items, text, o)["minmod"][1]) for o in
                  (said(values), said(values[:-1] + ["3/7"]), said(values) + f"\\nx.lean:{line}:0: error: no", "")]))
"""
    assert ask(code, DIR / "examples.json") == [0, 1, 1, 1]


def test_lean_rejected_every_changed_limit():
    """The changed files are written again: same hashes, and each differs from the accepted file in the claim."""
    code = """
import hashlib
from fractions import Fraction
import mutants as m
out = {}
for name in m.LIMITERS:
    for s in (m.SHIFT, -m.SHIFT):
        _, text = m.changed(name, s)
        out[f"{name}, C* {'+' if s > 0 else '-'} {abs(s)}"] = hashlib.sha256(text.encode()).hexdigest()
print(json.dumps(out))
"""
    assert ask(code) == {n: r["file_sha256"] for n, r in MUTANTS["mutants"].items()}
    assert len(MUTANTS["mutants"]) == 12
    accepted = {r["lean_sha256"] for r in RECORD["limiters"].values()}
    for r in MUTANTS["mutants"].values():
        assert r["exit"] != 0 and r["errors_in"] and r["file_sha256"] not in accepted


def test_the_readme_quotes_the_sources_and_the_record():
    source = "\n".join(p.read_text() for p in (*OUT.glob("*.lean"), DIR / "LimitCert.lean",
                                               *(DIR.parent / "exact-limit-lean").glob("*.lean")))
    quoted = [q for block in re.findall(r"```lean\n(.*?)```", README, re.S) for q in block.strip().split("\n\n")]
    assert len(quoted) >= 4
    for text in quoted:
        assert text in source, text
    assert "b013283f441a4c18e103021018cd1ef2842f72c5ce70ed63b31ff69b7a14d61c" in README
    for name, r in RECORD["limiters"].items():
        assert f"| {name} | {r['limit'].get('value') or r['limit']['decimal']} |" in README, name
