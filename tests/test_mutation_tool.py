"""Smoke test of tools/mutate.py (the mutation harness over the exact checkers) and of the committed run in
benchmark/mutation/: each operator gives the expected mutant on a tiny source, the sample is a deterministic
function of the target files and the seed, and the results only speak about the preregistered sample. The
full mutation run is not part of the suite."""

import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "benchmark" / "mutation"


def _tool():
    spec = importlib.util.spec_from_file_location("mutate", ROOT / "tools" / "mutate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M = _tool()
mutants = lambda src: {s["op"]: M.apply(src, s) for s in M.sites(src)}


@pytest.mark.parametrize("src,expected", [
    ("a < b", {"cmp_lt_le": "a <= b", "cmp_lt_gt": "a > b"}),
    ("a <= b", {"cmp_le_lt": "a < b", "cmp_le_ge": "a >= b"}),
    ("a > b", {"cmp_gt_ge": "a >= b", "cmp_gt_lt": "a < b"}),
    ("a >= b", {"cmp_ge_gt": "a > b", "cmp_ge_le": "a <= b"}),
    ("a == b", {"cmp_eq_ne": "a != b"}),
    ("a != b", {"cmp_ne_eq": "a == b"}),
    ("(a) + (b)", {"arith_add_sub": "(a) - (b)"}),
    ("a - b", {"arith_sub_add": "a + b"}),
    ("a += b", {"arith_add_sub": "a -= b"}),
    ("y = -x", {"arith_neg_drop": "y = x"}),
    ("x = n[7]", {"const_plus1": "x = n[8]", "const_minus1": "x = n[6]"}),
    ("x**0", {"const_plus1": "x**1", "const_minus1": "x**(-1)"}),
    ("min(a, b)", {"minmax_min_max": "max(a, b)"}),
    ("max(a, b)", {"minmax_max_min": "min(a, b)"}),
    ("a and b", {"bool_and_or": "a or b"}),
    ("a or b", {"bool_or_and": "a and b"}),
    ("y = not x", {"bool_not_drop": "y =  x"}),
    ("row = (c, SUFFICIENT, EXACT)", {"rel_SUFFICIENT_NECESSARY": "row = (c, NECESSARY, EXACT)",
                                      "rel_EXACT_EMPIRICAL": "row = (c, SUFFICIENT, EMPIRICAL)"}),
])
def test_each_operator_gives_the_expected_mutant(src, expected):
    assert mutants(src) == expected


def test_one_site_per_operator_token():
    src = "z = a + b + c < d <= é - 1\n"
    got = sorted(M.apply(src, s).strip() for s in M.sites(src))
    assert got == sorted(["z = a - b + c < d <= é - 1", "z = a + b - c < d <= é - 1", "z = a + b + c <= d <= é - 1",
                          "z = a + b + c > d <= é - 1", "z = a + b + c < d < é - 1", "z = a + b + c < d >= é - 1",
                          "z = a + b + c < d <= é + 1", "z = a + b + c < d <= é - 2", "z = a + b + c < d <= é - 0"])


def test_skipped_regions_have_no_site():
    src = '''"""Doc 1 + 2."""
__all__ = ["a" + "b"]
def f(x: "list[1]" = None) -> "tuple[2]":
    """Doc 3 < 4."""
    print(x + 1)
    s = "n=%d" % (x + 1)
    t = f"{x + 1}" + "a"
    return x
if __name__ == "__main__":
    f(1 + 2)
'''
    assert M.sites(src) == []


def test_allocation_is_proportional_with_a_floor():
    a = M.allocate({"a": 1000, "b": 500, "c": 20, "d": 5}, 100, 10)
    assert a == {"a": 57, "b": 28, "c": 10, "d": 5} and sum(a.values()) == 100


def test_the_sample_is_deterministic_for_a_seed(tmp_path):
    (tmp_path / "m.py").write_text("def f(a, b):\n    return a + b if a < b and b > 0 else max(a, b) - 1\n")
    one, two = (M.draw(tmp_path, ["m.py"], seed=7, total=4, floor=1) for _ in range(2))
    assert one == two and len(one["sample"]) == 4 and one["sites"] == {"m.py": {"arith": 2, "cmp": 4, "bool": 1, "const": 4, "minmax": 1}}
    assert M.draw(tmp_path, ["m.py"], seed=8, total=4, floor=1)["sample"] != one["sample"]


def test_committed_sample_is_the_draw_from_the_recorded_files():
    """While the target files are the ones the sample was drawn from, re-drawing gives sample.json exactly; the
    recorded per-file hashes say when they are not (a later change of a checker), and then only the shape is checked."""
    plan = json.loads((OUT / "sample.json").read_text())
    assert list(plan["files"]) == M.TARGETS and plan["seed"] == M.SEED and len(plan["sample"]) == M.SAMPLE
    assert len(set(plan["sample"])) == M.SAMPLE
    for path in M.TARGETS:
        assert sum(i.startswith(path + ":") for i in plan["sample"]) >= M.FLOOR
    if all(M.sha((ROOT / p).read_text()) == h for p, h in plan["files"].items()):
        assert M.draw() == plan


def test_results_speak_only_about_the_preregistered_sample():
    """results.jsonl names the sample by content hash (this survives a rebase) and has no id outside it. A mutant
    has more than one record only as the amendments allow: a TIMEOUT followed by its re-run on the other host
    or by its one 10x retry; a KILLED or SURVIVED record is never followed by another. MUTATION_RESULTS.md
    carries the same hash and the totals of the last records."""
    raw = (OUT / "sample.json").read_bytes()
    plan, (head, every) = json.loads(raw), M.load_results()
    assert head == {"sample_sha256": hashlib.sha256(raw).hexdigest()}
    rows = M.final(every)
    assert {r["id"] for r in every} <= set(plan["sample"])
    for i in {r["id"] for r in every}:
        mine = [r for r in every if r["id"] == i]
        assert all(r["outcome"] == "TIMEOUT" for r in mine[:-1]) and len(mine) <= 3, i
        assert sum(bool(r.get("retry")) for r in mine) <= 1 and sum(bool(r.get("rehost")) for r in mine) <= 1, i
    assert all("host" in r for r in every[37:]) and not any("host" in r for r in every[:37])
    assert {r["outcome"] for r in rows} <= {"KILLED", "SURVIVED", "TIMEOUT", "ERROR"}
    assert all((r["outcome"] == "KILLED") == (r["kill"] in ("check", "pinned_only")) for r in rows)
    report, total = (OUT / "MUTATION_RESULTS.md").read_text(), M.summary(plan, rows)["total"]
    assert head["sample_sha256"] in report and ("**PARTIAL" in report) == (total["run"] < M.SAMPLE)
    assert (f"Of {total['run']} mutants run: {total['killed']} KILLED ({total['check']} by a test outside the pinned-result "
            f"tests, {total['pinned_only']} only by pinned-result tests), {total['survived']} SURVIVED") in report
    posthoc = json.loads((OUT / "survivors_posthoc.json").read_text())
    survivors = {r["id"] for r in rows if r["outcome"] == "SURVIVED"}
    assert set(posthoc) <= survivors and {h["class"] for h in posthoc.values()} <= {"equivalent", "dead", "hole"}
    assert all(f"`{i.rsplit(':', 2)[0]}`" in report for i in survivors)          # no survivor is dropped
    for h in posthoc.values():                                                    # every real hole names its test
        if h["class"] == "hole":
            name = h["test"].split("::")[1].split("[")[0]
            assert f"def {name}(" in (ROOT / h["test"].split("::")[0]).read_text()


def test_the_host_check_and_the_external_edits_are_what_the_plan_names():
    """The host check re-ran the seven first-pass mutants the plan names, and the second check agrees with the
    first pass in outcome, kill class and first failing test. The external edits are outside the sample."""
    plan, (_, every) = json.loads((OUT / "sample.json").read_text()), M.load_results()
    first = {r["id"]: r for r in every if "host" not in r}
    text = (OUT / "MUTATION_PLAN.md").read_text()
    for name in ("host_check.jsonl", "host_check_2.jsonl"):
        got = [json.loads(x) for x in (OUT / name).read_text().splitlines()]
        assert sorted(r["id"] for r in got) == sorted(M.hostcheck_ids(every)) and all(f"`{r['id']}`" in text for r in got)
    assert all((r["outcome"], r["kill"], r["first_fail"]) == tuple(first[r["id"]][k] for k in ("outcome", "kill", "first_fail")) for r in got)
    external = json.loads((OUT / "external.json").read_text())
    done = {json.loads(x)["id"] for x in (OUT / "external_results.jsonl").read_text().splitlines()}
    assert len(external) == 5 and done == {e["id"] for e in external} and not done & set(plan["sample"])


def test_the_plan_was_committed_before_the_results():
    """In git history the commit that added sample.json is a strict ancestor of the one that added results.jsonl,
    and sample.json has not changed since. Skipped where the history is not there (a shallow clone)."""
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    if git("rev-parse", "--is-shallow-repository").stdout.strip() != "false":
        pytest.skip("no full git history")
    added = lambda f: git("log", "--diff-filter=A", "--format=%H", "--", f"benchmark/mutation/{f}").stdout.split()
    plan, results = added("sample.json"), added("results.jsonl")
    assert len(plan) == 1 and len(results) == 1 and plan != results
    assert git("merge-base", "--is-ancestor", plan[0], results[0]).returncode == 0
    assert git("log", "--format=%H", "--", "benchmark/mutation/sample.json").stdout.split() == plan
