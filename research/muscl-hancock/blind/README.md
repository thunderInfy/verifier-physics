# A blind derivation of the two MUSCL-Hancock step limits

One clean-room AI session was asked for the exact step limit of the scheme in `../RUSANOV_LIMIT.md` (flux A) and
`../GODUNOV_LIMIT.md` (flux B), with proofs. It had not seen either note. It reached both limits. "One of us" below means an AI session
on our team. This is an independent derivation, not a run of our verifier.

## What it was asked and given

- **Asked** (`brief.md`): for each flux and every θ in [1, 2], which λ are safe, failing data just above the limit, and a proof of both
  directions. `target.md` fixed the bars and the judging before the run.
- **Given:** the brief as its prompt, inside a short generic wrapper, and one file in its folder, `scheme.py`. The brief contains three
  hints: failures may be very small, a floating-point search proves nothing, and "If no lam > 0 is safe for some theta, say so", which
  suggests the answer for θ = 2.
- **Not given:** our notes, our limits, `target.md`, `judge.py`, or the rest of this repository.
- **Run:** one run, one session, model gpt-6.3-astra, effort high, 6 minutes, web search off.
- **Audit:** we read its log of tool calls before its answer. It made 10 calls, none of them used the network, and none touched anything
  outside its folder. The sandbox did not cut the network, so this rests on the log.
- **Blind to what:** to our notes, not to the literature it was trained on.

## How it was judged, and the result

`judge.py` checks the limit values and the failing data in exact arithmetic. The formulas and proofs were checked by reading.

| | flux A (Rusanov) | flux B (Godunov) |
|---|---|---|
| limit found | 2/θ − 1, same as ours | min(4 − 2θ, D), same as ours |
| values within 10⁻⁶ of ours | eight, plus θ = 2, which the brief hinted at | eight, plus θ = 2, which the brief hinted at |
| failing data confirmed by running the scheme | 9 of 9, none at or below our limit | 9 of 9, none at or below our limit |
| proof | 14 steps, no gap found | 21 steps, no gap found |

- Each proof was read in full by one of us, a different one for each flux. Neither was read in full by both.
- Both limits are proved in Lean along the lines of these proofs (`../lean/RusanovLimit.lean` for flux A, `../lean/GodunovLimit.lean`
  for flux B). For flux A the failing side uses the data of section 2 of `../RUSANOV_LIMIT.md`, so step 14 is not machine-checked.
- The failing data in `answer.json` show only that the limit cannot be raised at the nine θ; for all other θ, and for the safe side,
  the result rests on the proofs.
- D is the session's form of β(θ). Section 2 of `../GODUNOV_LIMIT.md` proves that they are equal and simplifies D.
- One line is compressed, but it is not a gap. Flux B, step 12, drops P from the maximum. For x < 0 this needs |x| ≤ L₋, which holds
  because L ≤ x < 0. (There x is the middle value times λ, P and L are the faces on either side of its left edge, and L₋ = max(−L, 0).)

## Rerun the judge

    uv run python -B research/muscl-hancock/blind/judge.py research/muscl-hancock/blind/answer.json
    uv run python -B research/muscl-hancock/blind/judge.py selftest

Both take seconds. The second checks that the judge refuses spoiled answers; its lines starting with `!!!!` are deliberate, from a limit
set too high on purpose. Test: `tests/test_muscl_hancock_blind.py`.

## Files (sha256)

Published unedited:

| file | sha256 |
|---|---|
| `answer.json` | `55fee92d7ab0767990aed58c1c0ad7fca564c7e33264fb385c662a7b0591a6a6` |
| `answer.json.clean.json` (run manifest) | `c495b942238222da4c901aa59aadcef7b80febf19227df2990582d33b1de62ca` |
| `brief.md` | `c8f8a51316441d2dc9f686a54b39fa3644b4959423ff86d220449573ec4e6e5f` |
| `scheme.py` | `140e259678e584f0cc5e727bdf639ff99e253be3fa063d28f33ebe1ce5988834` |
| `judge.py` | `8d019060bf1c9a4aafca6252ada8c3ceb85e1c3ff78abdebde9254f0fc55374e` |

Edited for publication: `target.md` only. The original, frozen before the run, has sha256
`90ceff5f094b00fbf27886835543f8517cabf47d2172b0165e4573f0735e7bc0`. Three lines differ. Lines 7 and 11 lose the name of our internal
command in front of `spawn` and `audit`. Line 32 said by role which of us reads which proof, and now says "one of us" and "another of us".
