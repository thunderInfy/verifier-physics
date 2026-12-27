"""research/milestone-order2/limit-tool: exact limits, refusals, and the recorded Lean run belongs to these files.

Lean is not run here: the generated files are written again and must be the ones Lean accepted."""
import hashlib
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
EXTRA = json.loads((DIR / "extra_results.json").read_text())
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
items = [("minmod", "Minmod", pieces, {"value": "7/8"}, "every linearly ordered field")]
text = c.lean_file(items)
values = [str(c.input_value(pieces, r)) for r in c.points(pieces)]
lines = [i for i, t in enumerate(text.splitlines(), 1) if t.startswith("example")]
said = lambda v: '"Minmod: ' + " ".join(v) + '"'
print(json.dumps([len(c.compare(items, text, o)["minmod"][1]) for o in
                  (said(values), said(values[:-1] + ["3/7"]), "",
                   *(said(values) + f"\\nx.lean:{n + 1}:0: error: no" for n in lines))]))
"""
    assert ask(code, DIR / "examples.json") == [0, 1, 1, 1, 1]


def test_the_check_writes_the_total_variation_theorem_of_the_reported_limit(again):
    """The case comes from the limit, the statements are written out, and the report claims the case that was checked."""
    code = """
import check_definition as c
limiters = json.load(open(sys.argv[2]))["limiters"]
rows = {n: [c.tv_case(r["limit"]), c.restated("X", r["limit"], r["field"])] for n, r in limiters.items()}
try:
    c.tv_case({"interval": ["1/2", "1"], "minimal_polynomial": [-1, 0, 2]})
except ValueError:
    rows["refused"] = True
print(json.dumps(rows))
"""
    rows = ask(code, again[0] / "results.json")
    assert rows.pop("refused") and set(rows) == set(RECORD["limiters"])
    above = {"min(r^2, 1)", "rational peak", "irrational above 7/8", "jump, not attained", "no loss"}
    assert {n for n, (case, _) in rows.items() if case == "kept and fails"} == above
    for name, (case, parts) in rows.items():
        texts, r = dict(parts), RECORD["limiters"][name]
        C = f"({Fraction(r['limit']['value']).numerator} / {Fraction(r['limit']['value']).denominator})" if (
            "value" in r["limit"]) else "C"
        F = "ℝ" if name in IRRATIONAL else "α"
        assert ("existence and uniqueness of the limit" in texts) == (name in IRRATIONAL)
        every = f"∀ (N : ℕ) [NeZero N] (nu : {F}) (u : ZMod N → {F}), 0 < nu → (∀ j, nu * |u j| ≤ lam) →"
        tv = ("PhysVerify.Harten.TV (OrderTwoLimit.classStep LimitTool.X.phi efix nu u) ≤ PhysVerify.Harten.TV u")
        flat = {k: " ".join(v.split()) for k, v in texts.items()}
        assert ("open between" in r["claims"]["total_variation"]) == (case == "kept and fails")
        if case == "iff":
            assert f"(lam : {F}) : ({every} {tv}) ↔ lam ≤ {C} := (LimitTool.X.phi_tv_iff" in flat["total-variation theorem"]
        else:
            kept, fails = flat["total-variation theorem up to 7/8"], flat["total-variation theorem above the limit"]
            assert f"(lam : {F}) (hl : lam ≤ 7 / 8) : {every} {tv} := LimitTool.X.phi_tv_kept" in kept
            assert (f"(lam : {F}) (hl : {C} < lam) : ∃ (nu : {F}) (u : ZMod 6 → {F}), 0 < nu ∧ (∀ j, nu * |u j| ≤ lam) "
                    f"∧ ¬ {tv} := LimitTool.X.phi_tv_fails") in fails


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


def test_a_weaker_theorem_that_lean_accepts_is_not_enough(tmp_path):
    """The weak files are written again: same hashes. In the recorded run Lean accepted each, and the check refused it."""
    code = """
from pathlib import Path
import mutants as m
reports = m.run_weak(Path(sys.argv[2]), None, lambda text: None)
print(json.dumps({n: r["lean_sha256"] for n, r in reports.items()}))
"""
    weak = MUTANTS["weak"]
    assert ask(code, tmp_path) == {n: r["file_sha256"] for n, r in weak.items()}
    assert MUTANTS["tool"] == RECORD["tool"] and MUTANTS["lean_modules"] == RECORD["lean_modules"]
    assert MUTANTS["mutants_py_sha256"] == hashlib.sha256((DIR / "mutants.py").read_bytes()).hexdigest()
    unchanged = weak.pop("minmod, unchanged")
    assert unchanged["status"] == "PROVED" and unchanged["complaints"] == []
    assert len(weak) == 11
    for name, r in weak.items():
        assert r["exit"] == 0 and r["status"] == "FOUND, NOT PROVED", name
        part = {"phi_tv_iff": "total-variation theorem", "phi_tv_kept": "total-variation theorem up to 7/8",
                "phi_tv_fails": "total-variation theorem above the limit",
                "limit_exists_unique": "existence and uniqueness of the limit"}[r["theorem"]]
        assert r["complaints"] == [f"Lean does not accept this part of the check: {part}"], name
        assert f"| {name} | " in README


def test_a_name_cannot_open_or_close_a_comment():
    code = """
from limit_search import read_file, search
from limit_write import Writer
pieces = read_file(open(sys.argv[2]).read())["minmod"]
print(json.dumps([Writer(n, "X", search(pieces)).text() for n in sys.argv[3:]]))
"""
    names = ["plain", "a -/ b", "a /- b", "/-/", "-/-", "--//--", "a -", "/", "-\n/", "`-/\naxiom a : False /-"]
    plain, *others = ask(code, DIR / "examples.json", *names)
    marks = re.findall(r"/-|-/", plain)
    for text in others:
        assert re.findall(r"/-|-/", text) == marks
        assert text.count("\n") == plain.count("\n")
        assert text.split("exact step limit")[1] == plain.split("exact step limit")[1]


def test_the_further_limiters_give_the_recorded_limits_and_files(tmp_path):
    now = tool(DIR / "extra.json", tmp_path)
    assert all(now[k] == EXTRA[k] for k in ("input_sha256", "tool")) and EXTRA["tool"] == RECORD["tool"]
    assert EXTRA["lean_modules"] == RECORD["lean_modules"]
    assert len(EXTRA["limiters"]) == 21 and set(now["limiters"]) == set(EXTRA["limiters"])
    for name, then in EXTRA["limiters"].items():
        assert now["limiters"][name]["limit"] == then["limit"], name
        assert now["limiters"][name]["lean_sha256"] == then["lean_sha256"], name
    proved = [r["status"] for r in EXTRA["limiters"].values()].count("PROVED")
    assert f"PROVED: {proved} of 21" in README


def test_the_readme_quotes_the_sources_and_the_record():
    source = "\n".join(p.read_text() for p in (*OUT.glob("*.lean"), DIR / "LimitCert.lean",
                                               *(DIR.parent / "exact-limit-lean").glob("*.lean")))
    quoted = [q for block in re.findall(r"```lean\n(.*?)```", README, re.S) for q in block.strip().split("\n\n")]
    assert len(quoted) >= 4
    for text in quoted:
        assert text in source, text
    held_out = README.split("## Held-out list")[1]
    assert "b013283f441a4c18e103021018cd1ef2842f72c5ce70ed63b31ff69b7a14d61c" in held_out
    assert "93790dde92bd997e895da4232b9c4c3639aa8706e4e4aef3ff14e7178ac7cb30" in held_out
    for name, r in RECORD["limiters"].items():
        assert f"| {name} | {r['limit'].get('value') or r['limit']['decimal']} |" in README, name


HELD = DIR / "heldout"
HELD_FILES = {
    "list_a.json": "b013283f441a4c18e103021018cd1ef2842f72c5ce70ed63b31ff69b7a14d61c",
    "list_a_expected.txt": "5e6ea9cefbfead21c3e121e342e53a0ea8908851f49a038b0cbd8c287757b6d5",
    "list_a_results.json": "32b8bf24314d595a5d271df142ef90d92c01079c621ff3a2180d527aa31faa36",
    "list_b.json": "93790dde92bd997e895da4232b9c4c3639aa8706e4e4aef3ff14e7178ac7cb30",
    "list_b_expected.json": "89b7ed94684d12b436b05c4e563ae03b4b9388fb30dafe5f5820a4633757fea8",
    "list_b_results.json": "e6bf557917c1a82425236e824d17902b63f2156229c1156ef01c8fc7cacda9d8"}
UNSEEN = {"a": {"cubic_bump", "late_rise", "REFUSE_steep3", "REFUSE_hquick", "REFUSE_gap"},
          "b": {"touches_two", "very_steep", "just_above_two", "just_negative", "slope_above_two"}}
WHY = {"phi > 2": "phi <= 2 fails", "phi < 0": "phi >= 0 fails", "phi > 2r": "phi <= 2 r fails",
       "gap or overlap": "nothing is given between"}


def held(x):
    """(the limiters, the results, the expected answers) of list a or b; an expected answer is None for a refusal."""
    data, results = (json.loads((HELD / f"list_{x}{end}.json").read_text()) for end in ("", "_results"))
    if x == "a":
        rows = [line.split() for line in (HELD / "list_a_expected.txt").read_text().splitlines()[1:]]
        assert all(row[1].startswith("C*=") or row[1:] == ["must", "be", "refused"] for row in rows)
        expected = {row[0]: row[1][3:] if row[1].startswith("C*=") else None for row in rows}
    else:
        rows = json.loads((HELD / "list_b_expected.json").read_text())
        expected = {n: (r["limit"] or r["decimal"]) if r["status"] == "LIMIT" else None for n, r in rows.items()}
    assert set(data) == set(results["limiters"]) == set(expected)
    return data, results, expected


def value(pieces, r):
    """phi(r), or None where no piece or a pole gives no value."""
    for p in pieces:
        a, b = Fraction(p["from"]), None if p["to"] == "inf" else Fraction(p["to"])
        if (a < r or a == r and p["from_closed"]) and (b is None or r < b or r == b and p["to_closed"]):
            top, bottom = (sum(Fraction(c) * r ** k for k, c in enumerate(p[key])) for key in ("num", "den"))
            return top / bottom if bottom else None
    return None


def same_function(one, two):
    """Equal at every breakpoint and at 20 points between them, more than two different quotients here can share."""
    cuts = sorted({Fraction(0)} | {Fraction(p[k]) for p in one + two for k in ("from", "to") if p[k] != "inf"})
    ends = [*cuts[1:], cuts[-1] + 1]
    points = cuts[1:] + [a + (b - a) * Fraction(k, 21) for a, b in zip(cuts, ends) for k in range(1, 21)]
    return all(value(one, r) == value(two, r) for r in points)


def is_limit(limit, expected):
    """The same fraction, or the polynomial changes sign within 1e-19 of the expected digits, inside its interval."""
    x, near = Fraction(expected), Fraction(1, 10 ** 19)
    if "value" in limit:
        return Fraction(limit["value"]) == x
    low, high = (sum(c * y ** k for k, c in enumerate(limit["minimal_polynomial"])) for y in (x - near, x + near))
    a, b = map(Fraction, limit["interval"])
    return low * high < 0 and a < x - near and x + near < b


def test_the_held_out_files_are_the_frozen_ones_and_were_run_with_this_tool():
    assert {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in HELD.iterdir()} == HELD_FILES
    for x in "ab":
        results = held(x)[1]
        assert results["input_sha256"] == HELD_FILES[f"list_{x}.json"]
        assert results["tool"] == RECORD["tool"] and results["lean_modules"] == RECORD["lean_modules"]


def test_the_held_out_answers_and_what_the_readme_says_about_them():
    tried = {}
    for name in ("examples", "refused", "extra"):
        tried |= json.loads((DIR / f"{name}.json").read_text())
    tried.pop("not a number")
    limits = [r["limit"] for r in (*RECORD["limiters"].values(), *EXTRA["limiters"].values())]
    count, wrong, rows, new = {"unseen": [0, 0], "seen": [0, 0]}, set(), set(), {"a": [], "b": []}
    for x in "ab":
        data, results, expected = held(x)
        for name, want in expected.items():
            got = results["limiters"][name]
            seen = any(same_function(data[name], p) for p in tried.values()) or (
                want is not None and any(is_limit(c, want) for c in limits))
            assert seen == (name not in UNSEEN[x]), name
            good = got["status"] == "REFUSED" if want is None else (
                got["status"] == "PROVED" and is_limit(got["limit"], want))
            mark = "seen" if seen else "unseen"
            count[mark][0] += good
            count[mark][1] += 1
            wrong |= set() if good else {name}
            new[x] += [] if seen else [(data[name], got.get("limit"))]
            shown = "refused" if want is None else str(Fraction(want)) if len(want) < 20 else want[:12] + "..."
            result = got["kind"] if "kind" in got else got["limit"].get("value") or got["limit"]["decimal"]
            rows.add(f"| {x} | `{name}` | {mark} | {shown} | {result} | {got['status']} |")
    assert count == {"unseen": [10, 10], "seen": [18, 19]} and wrong == {"no_loss"}
    for phi, limit in new["a"]:
        assert not any(same_function(phi, other) or limit is not None and limit == c for other, c in new["b"])
    section = README.split("## Held-out list")[1]
    assert "Unseen: 10 of 10 as expected" in section and "Seen: 18 of 19 as expected" in section
    assert {line for line in section.splitlines() if re.match(r"\| [ab] \|", line)} == rows and len(rows) == 29
    assert all(digest in section for name, digest in HELD_FILES.items() if "results" not in name)
    # the one disagreement: phi = r^2/(1 + r) goes above 2, so the refusal is right and the expected answer is wrong
    assert value(held("a")[0]["no_loss"], Fraction(5)) == Fraction(25, 6) > 2


def test_list_b_agrees_in_the_reason_of_each_refusal_and_in_the_polynomial():
    results = held("b")[1]["limiters"]
    for name, r in json.loads((HELD / "list_b_expected.json").read_text()).items():
        if r["status"] == "REFUSED":
            assert results[name]["reason"].startswith(WHY[r["why"]]), name
        elif r["limit"] is None:
            assert r["minpoly"] == "256*r**3 - 352*r**2 - 1381*r + 1445"
            assert results[name]["limit"]["minimal_polynomial"] == [1445, -1381, -352, 256]


@pytest.mark.parametrize("x", ["a", "b"])
def test_the_held_out_lists_give_the_recorded_answers_and_files_again(x, tmp_path):
    then, now = held(x)[1], tool(HELD / f"list_{x}.json", tmp_path)
    assert now["input_sha256"] == then["input_sha256"] and set(now["limiters"]) == set(then["limiters"])
    for name, r in then["limiters"].items():
        again = now["limiters"][name]
        assert again["status"] == ("REFUSED" if r["status"] == "REFUSED" else "FOUND, NOT PROVED"), name
        for key in ("limit", "lean_sha256", "kind") + (("reason",) if r["status"] == "REFUSED" else ()):
            assert again.get(key) == r.get(key), (name, key)
