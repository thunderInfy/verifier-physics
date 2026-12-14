"""The numbers PROPOSAL.md quotes, from classification.csv, ci_tests.csv and durations.csv.

    uv run python research/test-audit/options.py > research/test-audit/options.txt

Measured inputs: VM junit times (durations.csv, vm_s), CI's own clock per progress line on the gate run of
cc5c40e9 (ci_tests.csv; per-test split estimated). Everything this script derives from them (savings, shard wall
times) is an estimate and is labelled so in its output.
"""
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
CI_PYTEST_S = 1040.0          # measured: the pytest step's span on the gate run of cc5c40e9 (ci_align.py)
JOB_OVERHEAD_S = 10.0         # measured on that run: job start to the pytest step (checkout, uv, sync)
COLLECT_S = 15.0              # estimated: CI's first progress line came 17 s after the step began (incl. 72 tests)

# The opt-in tier this proposal recommends (option d), by (file, test-name prefix) -> the paths (besides BASE and
# the test file itself) whose change makes the merge gate run the test anyway. See PROPOSAL.md for why each one may
# leave the default run and what still guards it there. None of these is cited by a paper.
BASE = ("physverify/", "schemes/", "tools/", "pyproject.toml", "uv.lock", "tests/conftest.py",
        ".github/workflows/")
EC = ("benchmark/ec_s4/",)
# the files whose tests close the mutation holes (test_file of every hole in survivors_posthoc.json); the mutated
# modules are under physverify/, which BASE covers
MUT = ("benchmark/mutation/",) + tuple(f"tests/{f}" for f in (
    "test_cellaverage.py", "test_eno.py", "test_harten_class.py", "test_harten_form.py", "test_limiters.py",
    "test_mono5.py", "test_narrowing.py", "test_reconstruction.py", "test_reconstruction_zm.py",
    "test_scaling_limiter.py", "test_shock_speed_rows.py", "test_ssp_class.py", "test_stated_identity.py",
    "test_steady_smallnu.py", "test_univariate.py"))
TRIGGERS = {
    ("test_mutation_holes.py", "test_closed_hole"): MUT,
    ("test_mutation_holes.py", "test_resited_closing_test_passes"): MUT,
    ("test_mutation_holes.py", "test_closing_tests_pass_on_the_real_code"): MUT,
    ("test_mutation_holes.py", "test_the_mechanism_sees_a_killed_mutant"): MUT,
    ("test_mutation_holes.py", "test_hole["): MUT,
    ("test_ec_s4_v5_s2b.py", "test_trixi_verdicts_regenerate_without_julia"): EC,
    ("test_empty_set_sweep_v4.py", "test_the_v4_table_is_what_the_sweep_gives_at_the_v4_pin"):
        ("benchmark/later_readings/",),
    ("test_imex_s3_rerun_tie.py", "test_committed_json_matches_a_rerun"): ("benchmark/imex_s3/", "benchmark/imex_s2/"),
    ("test_imex_s3_ladder_outputs.py", "test_run_matches_a_rerun"): ("benchmark/imex_s3/",),
    ("test_ec_s4_review_r2.py", "test_reader_subset_no_false_verdicts"): EC,
    ("test_ec_s4_review_r2_batch_c.py", "test_batch_c_subset_no_false_verdicts"): EC,
    ("test_ec_s4_v4_j0.py", "test_rescoring_from_the_run_files_reproduces_the_report"): EC,
    ("test_ec_s4_v4_j0b.py", "test_rescoring_from_the_run_files_reproduces_the_report"): EC,
    ("test_ec_s4_v4_blind1.py", "test_live_reader_rerun_matches_record"): EC,
    ("test_ec_s4_v5_s2.py", "test_dev_table_rows_regenerate"): EC,
    ("test_ls_recheck_agreement.py", "test_both_rechecks_give_the_committed_outcomes_on_a_fixed_part"):
        ("benchmark/crosscheck_ls/",),
    ("test_round1_runner.py", ""): ("benchmark/artifact_harvest/",),
    ("test_round1_report_followup.py", ""): ("benchmark/artifact_harvest/",),
}
TIER = list(TRIGGERS)
# Optional extension d2 (see PROPOSAL.md): moves a paper-cited test's work out of the gate.
TIER_D2 = [("test_ec_s4_v4_r2_stored_j0b.py", "test_report_regenerates_from_the_run_files"),
           ("test_ec_s4_v4_r2_stored_j0b.py", "test_every_yes_row")]


def _tests():
    return list(csv.DictReader((HERE / "ci_tests.csv").open(newline="")))


def slow_table(tests, rows, threshold=3.0):
    by_file = defaultdict(list)
    for r in rows:
        by_file[r["file"]].append(r)
    out = []
    for t in sorted(tests, key=lambda t: -float(t["ci_s_est"])):
        if float(t["ci_s_est"]) < threshold or t["ci_outcome"] == "s":
            continue
        base = t["test"].split("[")[0]
        rs = by_file[t["file"]]
        row = next((r for r in rs if base in r["scope"] and "except" not in r["scope"]), None) or \
            next((r for r in rs if r["scope"] == "all" or "except" in r["scope"] or "test_" not in r["scope"]), rs[0])
        tier = any(t["file"] == f and t["test"].startswith(p) for f, p in TIER)
        out.append((float(t["ci_s_est"]), float(t["vm_s"]), t["file"], t["test"], row["category"], tier))
    return out


def lpt(weights: dict[str, float], n: int) -> list[float]:
    bins = [0.0] * n
    for _, w in sorted(weights.items(), key=lambda kv: -kv[1]):
        bins[bins.index(min(bins))] += w
    return bins


def main() -> None:
    tests = _tests()
    rows = list(csv.DictReader((HERE / "classification.csv").open(newline="")))
    total = sum(float(t["ci_s_est"]) for t in tests)
    print(f"CI pytest step on cc5c40e9 (measured): {CI_PYTEST_S:.0f} s; per-test sum {total:.0f} s")

    print("\n== per proposed action (classification.csv, after the Codex cross-check) ==")
    acts = defaultdict(lambda: [0, 0, set(), 0.0, 0.0, 0.0])
    for r in rows:
        a = r["proposed_action"].split(":")[0].split(" (")[0].strip()
        x = acts[a]
        x[0] += 1
        x[1] += int(r["measured_tests"])
        x[2].add(r["file"])
        x[3] += float(r["vm_s"])
        x[4] += float(r["ci_s"])
        x[5] += float(r["est_ci_s_saved"])
    print(f"{'action':14} {'rows':>5} {'tests':>6} {'files':>5} {'vm_s':>8} {'ci_s':>7} {'est_ci_saved':>12}")
    for a, x in sorted(acts.items()):
        print(f"{a:14} {x[0]:5d} {x[1]:6d} {len(x[2]):5d} {x[3]:8.1f} {x[4]:7.1f} {x[5]:12.1f}")

    print("\n== per category ==")
    cats = defaultdict(lambda: [0, 0.0, 0.0])
    for r in rows:
        c = cats[r["category"]]
        c[0] += int(r["measured_tests"])
        c[1] += float(r["vm_s"])
        c[2] += float(r["ci_s"])
    for k, c in sorted(cats.items(), key=lambda kv: -kv[1][2]):
        print(f"{k:12} tests {c[0]:5d}  vm {c[1]:7.1f} s  ci {c[2]:6.1f} s ({c[2] / total:.0%})")

    print("\n== option d: the opt-in tier (TIER above) ==")
    sel = [t for t in tests if any(t["file"] == f and t["test"].startswith(p) for f, p in TIER)]
    s_ci = sum(float(t["ci_s_est"]) for t in sel)
    print(f"tests {len(sel)}, files {len({t['file'] for t in sel})}, ci {s_ci:.1f} s (estimated), "
          f"vm {sum(float(t['vm_s']) for t in sel):.1f} s (measured)")
    for f, p in TIER:
        m = [t for t in sel if t["file"] == f and t["test"].startswith(p)]
        print(f"  {sum(float(t['ci_s_est']) for t in m):6.1f} s ci  {len(m):3d} tests  {f}::{p or '(all)'}")

    print("\n== tests >= 3 s in CI (estimated), with category; * = in the proposed tier ==")
    acc = 0.0
    for ci, vm, f, name, cat, tier in slow_table(tests, rows):
        acc += ci
        print(f"{ci:6.1f} {acc / total:5.1%} vm {vm:6.1f} {'*' if tier else ' '} {cat:10} {f}::{name[:90]}")

    print("\n== option e: sharding by file (LPT on CI seconds per file; estimate) ==")
    per_file = defaultdict(float)
    for t in tests:
        per_file[t["file"]] += float(t["ci_s_est"])
    for n in (1, 2, 3, 4, 6, 8):
        bins = lpt(per_file, n)
        wall = max(bins) + JOB_OVERHEAD_S + COLLECT_S
        print(f"N={n}: slowest shard {max(bins):6.0f} s tests, + {JOB_OVERHEAD_S + COLLECT_S:.0f} s overhead "
              f"= ~{wall / 60:4.1f} min wall; runner-minutes ~{(sum(bins) + n * (JOB_OVERHEAD_S + COLLECT_S)) / 60:4.1f}")
    after_d = defaultdict(float)
    for t in tests:
        if not any(t["file"] == f and t["test"].startswith(p) for f, p in TIER):
            after_d[t["file"]] += float(t["ci_s_est"])
    print("with option d's tier out of the run (a merge that touches no trigger path):")
    for n in (1, 2, 4):
        bins = lpt(after_d, n)
        print(f"  N={n}: ~{(max(bins) + JOB_OVERHEAD_S + COLLECT_S) / 60:4.1f} min wall")
    big = sorted(per_file.items(), key=lambda kv: -kv[1])[:3]
    print("floor: the largest file, " + ", ".join(f"{f} {s:.0f} s" for f, s in big))


if __name__ == "__main__":
    main()
