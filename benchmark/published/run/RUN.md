# Published claims, stage 2: the run

- **Start:** main at `43ce83c78446959a16076234b19b12ce5ca9b9b6` (`git rev-parse HEAD` in the stage-2 worktree before
  anything was written; the logs print it as `HEAD=`). Checker tree: `git rev-parse HEAD:physverify` =
  `7d0ca010d00995b7cae51bd5c0b604b3b289248a`.
- **Machine:** shared 4-vCPU VM (load average about 5 from other jobs during the run). The three command blocks ran
  at the same time, each as its own detached job, on 2026-12-12 between 23:54:26Z and 23:54:59Z.
- **Once each.** Each preregistered block was run once. Nothing was rerun, no spec, reading, prediction or claims file
  was edited, and no `--lean` was used.

## Checker version

PREREG.md section 5 pins no checker version. We were asked to record two checker changes, `8cb0129a` (ill-posed
input, e.g. an empty domain, gives MALFORMED instead of UNKNOWN) and `5b56ae03` (a for-all row on a partial domain,
with a denominator exactly 0 at a rational state, gives MALFORMED). The brief describes them as made after the freeze,
but git shows otherwise. Both are dated 2026-12-01, and both are ancestors of the stage-1 base `e24e692b` (PREREG.md)
and of the stage-1b base `2e2c6cc2` (both addenda). The physverify tree is the same `7d0ca010` at both bases and at the
start commit, and `git log e24e692b..43ce83c7 -- physverify` is empty. So the checker that ran is the one in the tree
when the readings were frozen. No reading in any run got MALFORMED, so neither change decided a verdict here.

## The sha256 lines (CORRECTIONS.md, 2026-12-12T21:14:13Z)

The candidate files were trimmed after the pins. As the correction says, we ran its four replacement checks first
(`scripts/precheck.sh`, log `logs/corrections-check.log`). All four passed (exit 0). Then we ran each block exactly as
written, first line included:

| Block | First line as written | Result |
|---|---|---|
| Stage 1 (PREREG.md s5) | `sha256sum -c benchmark/published/SHA256SUMS` | exit 1. Run from the repository root, as written, it cannot open any of its 37 files, because SHA256SUMS paths are relative to `benchmark/published/`. Both addenda say so. Run inside the directory (`(cd benchmark/published && sha256sum -c SHA256SUMS)`, in `corrections-check.log`), exactly 1 line fails: `CANDIDATES.md`. |
| 1b FV (ADDENDUM_1B_FV.md s6) | `sha256sum -c benchmark/published/SHA256SUMS_1B_FV` | exit 1. Exactly 1 line fails: `benchmark/published/CANDIDATES_1B_FV.md`. |
| 1b SSP (ADDENDUM_1B_SSP.md s9) | `(cd benchmark/published && sha256sum -c SHA256SUMS_1B_SSP)` | exit 1. Exactly 2 lines fail: `ADDENDUM_1B_SSP.md` and `CANDIDATES_1B_SSP.md`. |

So exactly four original-manifest lines fail: the four files the trim rewrote. Each matches SHA256SUMS_TRIM (check 4
of the correction). All other lines match. The blocks have no `set -e`, so lines 2 and 3 ran after line 1. Our wrapper
scripts (`scripts/block_*.sh`) run the three lines one at a time with timestamps and nothing else.

## Commands, exit codes, wall times

Line 2 of each block (`build*.py --check`) printed `ok`, exit 0. Line 3 is the checker. Its command is verbatim from
the preregistration, with output to /tmp as written; the files were then copied here:

| Block | Line 3 | Output here | Printed exit | Wall time of line 3 |
|---|---|---|---|---|
| Stage 1 | `uv run python -m physverify.schemes $(ls benchmark/published/specs/*.json \| LC_ALL=C sort) --json > /tmp/published-stage2.jsonl; echo "exit $?"` | `stage1.stdout` (34 reports) | `exit 1` | 13.0 s (23:54:30.57Z to 23:54:43.55Z) |
| 1b FV | `uv run python -m physverify.schemes $(python3 -c "...claims_1b_FV.json...") --json > /tmp/published-stage2-1b-fv.jsonl; echo "exit $?"` (ADDENDUM_1B_FV.md s6, in full in `scripts/block_fv.sh`) | `stage1b_fv.stdout` (21 reports) | `exit 1` | 7.2 s (23:54:30.56Z to 23:54:37.78Z) |
| 1b SSP | `uv run python -m physverify.schemes $(ls benchmark/published/specs/1b_ssp/*.json \| LC_ALL=C sort) benchmark/published/specs/gs98-rk32-coefficient.json ... gs98-rk33-class.json --json > /tmp/published-stage2-1b-ssp.jsonl; echo "exit $?"` | `stage1b_ssp.stdout` (47 reports) | `exit 1` | 28.5 s (23:54:30.60Z to 23:54:59.13Z) |

Exit 1 was expected in all three, since some named claims are REFUTED. Exit 3 would mean MALFORMED or INCONSISTENT,
and none occurred. No single spec came near 30 minutes. The first `uv run` built the worktree's `.venv`; that is logged
in `logs/s2-stage1.log`, inside line 2's time.

The outputs are the checker's own `--json` stream: one indent-1 JSON object per spec, in command-line order. They are
not JSON Lines, so we committed them byte for byte as `*.stdout`, not `*.jsonl`. There is also a practical reason:
`papers/scheme-claims/paper_numbers.py::known_faults` parses every `*.jsonl` under `benchmark/` one line at a time,
so under that name these files made the paper-number test fail. The preregistered commands wrote `/tmp/*.jsonl`. Only
the committed copies are renamed; their bytes are unchanged. `score.py` reads the reports in order and asserts that
each object's `scheme` is its spec's `name`.

sha256 of the outputs (same bytes as the /tmp files): `stage1.stdout`
`163392c69d98e4ceca166e13312547e5ac6465c2b5cf7d3730aa9977081ea066`, `stage1b_fv.stdout`
`5aa8e6bc767765f34967101773105b2e45270d6fc01deb6b13db306c40ec47bf`, `stage1b_ssp.stdout`
`a41326f2dfcb82dd433aa337ec846b6ff0aca68d7a06ce371dd677ee6a1d63e2`.

## Files

- `stage1.stdout`, `stage1b_fv.stdout`, `stage1b_ssp.stdout`: raw checker outputs (the stdout of line 3 of each block).
- `logs/`: the three block logs (each line's timestamps and exit code, and the sha256sum output in full) and
  `corrections-check.log`.
- `scripts/`: the wrapper scripts as run.
- `results.json`, `RESULTS.md`: written by `../score.py` from the files above. `score.py --check` re-derives them,
  and `tests/test_published_stage2.py` runs it.
- `posthoc/`: none. No frozen spec looked wrong after the run, so no post-hoc reading was added.
