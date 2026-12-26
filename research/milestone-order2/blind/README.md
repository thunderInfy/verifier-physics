# A blind derivation of the order-2 step limits

One clean-room AI session was asked for the exact one-step limits proved in `../EXACT_LIMIT.md`, with proofs. It had not seen that note.
It reached all 16 limits. "One of us" below means an AI session on our team. This is an independent derivation, not a run of our verifier.

## What it was asked and given

- **Asked** (`brief.md`): for the range (R) and the total variation (T), four limiters, and the entropy fix on and off, the largest L such
  that lam = nu max|u| <= L is safe; failing data just above it; and a proof of both directions.
- **Given:** the brief as its prompt, inside a short generic wrapper, and one file in its folder, `scheme.py`.
- **Not given:** our notes, our limits, `target.md`, `judge.py`, or the rest of this repository.
- **Run:** one run, one session, model gpt-6.3-astra, effort high, 3 minutes, web search off.
- **Audit:** we read its log of tool calls before its answer. It made 10 calls, none of them used the network, and none touched anything
  outside its folder. The sandbox did not cut the network, so this rests on the log.
- **Blind to what:** to our notes, not to the literature it was trained on.

## How it was judged, and the result

`target.md` (our expected limits and the pass criteria) was frozen before the run. `judge.py` was written after the run, to apply those
criteria to the limits and the failing data. The proof was checked by reading.

| | result |
|---|---|
| limits | 16 of 16 agree: 7/8 for minmod, 3/4 for superbee, van Leer and MC; the same for (R) and (T), fix on and off |
| failing data | 16 of 16 confirmed by running `scheme.py` in fractions, each with lam = limit + 1/100 (EXACT CHECK) |
| proof | 16 steps, both directions, read line by line by one of us, no gap found (PROVED BY HAND, not machine-checked) |

- The failing data show only that no limit can be raised by 1/100 or more. That none can be raised at all, and that lam up to the limit is
  safe, rests on the proof.
- The brief states (R) with five old cells, our note with three. The proof gives the three-cell range (step 9), and its failing data
  exceed the largest of all old cells (step 14), so the limits are the same for both forms.
- `scheme.py` uses the textbook superbee formula. The Python `superbee_limiter` of PyClaw 5.15.0 computes something else (since
  fixed upstream, see `../SUPERBEE.md`), so the superbee entries here are about the textbook limiter.
- On prior art: we found no exact threshold in what we could read. See "Prior art" in `../EXACT_LIMIT.md`.

## Rerun the judge

    uv run python -B research/milestone-order2/blind/judge.py research/milestone-order2/blind/answer.json

It takes about a second. It prints its verdicts and then the proof; it does not set an exit code. Test: `tests/test_order2_blind.py`, which
also checks that spoiled answers are not confirmed.

## Files (sha256)

All published unedited:

| file | sha256 |
|---|---|
| `answer.json` | `68cff675741630acfb21c6c14c7da12055ec8b5c5b6fb01c14cb1f9372aa19b3` |
| `answer.json.clean.json` (run manifest) | `f14c6d5f036d729e2c917544a2e8727e7efd99fab6117a15aa7397803cb3e270` |
| `brief.md` | `6a0994d86f4f5385b08c4e81eb830e4f913e1279c2b2b84b8453033d926b872c` |
| `scheme.py` | `2869c60910280dc24ef2649fc8c73b532b0be00fe8cee57e6010a3641549b908` |
| `target.md` | `f5d80932301882b3b75dd32b1aa498068fd3074099773705c7298d18c81c734c` |
| `judge.py` | `d246d2e43d74d2d412fb4b1d3004e7f79b6004a1d03afebb9c7a3fd971950212` |
