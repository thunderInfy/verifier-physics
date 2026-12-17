# Implication v2: provenance of the run script, and what Amendment 5's counts count

Presentation only. This note changes no file of the run and no result.

## The run_v2.py line in SHA256SUMS

`SHA256SUMS` pins `v2/run_v2.py` at
`cfef7118c2ff66ebf9b0a58be017a3ab56460c383fd91aa9aa26ffa9fa161d40`. That is the script that did the Lean run and
wrote `implication.json`. It was added in commit `995b8ce24f16a8ee6c8885dc65bd5f832390162a` (PREREG Amendment 5),
and the run's results (`implication.json`, `IMPLICATION.md`, `SHA256SUMS`) were committed in
`811d8f7d438e54eb42b0b4471c5c341e6854f225` with run_v2.py unchanged between the two. To reproduce the hash:

    git show 995b8ce2:research/next-paper/seeded-referee/implication/v2/run_v2.py | sha256sum

Later, the commit titled "Seeded implication v2: label inside parentheses reads "(v2, revised after v1's class
counts)"; presentation only, no re-run" edited run_v2.py. It added `LABEL_INLINE`, the same label as `LABEL` written
for use inside parentheses, and used it in one sentence of `IMPLICATION.md`'s summary, which was regenerated from
the committed `implication.json` without Lean. `LABEL` itself, the `label` field written into `implication.json`,
is unchanged, and so is every byte of `implication.json`. From that commit on, `sha256sum -c SHA256SUMS` reports a
mismatch on the run_v2.py line. We left it that way on purpose: the line records what ran, not the current file.

## Amendment 5's printing counts are lower bounds

Amendment 5 (PREREG.md) gives these counts from v1's `implication/implication.json`. We recounted each one from
that file's `reason` field, over its 133 targets, and all of them match:

| v1 reason | targets |
|---|---|
| `((1 : ℝ) * (w 2)) vs (w 2)` | 39 |
| `(2 : ℝ) vs 2` | 7 |
| `((3 : ℝ) / 2) vs ((3 / 2) : ℝ)` | 5 |
| `(2 : ℕ) vs 2` | 3 |
| `((1 : ℝ) * lam) vs nu` (statements beginning `∃ nu`) | 4 |

v1 stores only each target's first mismatch, so a target counted under one reason may also have later printing
differences that the file does not show. Each count is therefore a count of targets whose first mismatch is that
printing difference: a lower bound on how many targets have it ("at least").

Four more rows differ only by a `(1 : ℝ) *` factor but on other terms, and are not among the 39:
`((1 : ℝ) * (w 3)) vs (w 3)` (2 targets), `((1 : ℝ) * (q0 0)) vs (q0 0)` (1) and `((1 : ℝ) * (qp1 0)) vs (qp1 0)`
(1).

The four `∃ nu` targets are C14, O12, O35 and Qa01. In `key/key.json` each statement begins `∃ nu`, and v1's reason
for each is `((1 : ℝ) * lam) vs nu`. They are not the only targets that begin `∃ nu`: nine of the 133 do. The other
five have an earlier first mismatch in v1, so they are not in the 4: Qa02 (`(2 : ℝ) vs 2`) and Qa05, Qa06, Qa07,
Qa10 (`((1 : ℝ) * (w 2)) vs (w 2)`, so they are among the 39). `key/key.json` has two more `∃ nu` items, R05 and U03,
that are not among the 133 targets.
