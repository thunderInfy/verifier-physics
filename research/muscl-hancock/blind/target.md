# Target for the blind MUSCL-Hancock derivation (fixed before the run; the worker does not see it)

**Question.** Does an AI session from another model family, given only the scheme's formulas, find both step limits and prove them?
Ours: flux A (Rusanov) lam <= 2/theta - 1; flux B (Godunov) lam <= min(beta(theta), 4 - 2 theta). Both end points safe (positive ones).
This is a clean-room derivation. It is not a run of a frozen program, and our reports must not call it "the verifier" or "the tool".

**Run.** One run: `spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high`, inputs brief.md and scheme.py only. No second run, whatever comes out.
If it stops on a usage limit it isn't a result and is started again with the same files. Every other outcome is reported. Hitting our 3-hour
session limit is a result: we judge whatever `answer.json` holds then, or report that there is none.

**Audit first.** Read `audit` before opening the answer. Any network access other than the model's own, or any path outside its folder
(its private /tmp and /cfg are inside), voids the run: both notes are on public GitHub and the sandbox shares the network. A void run is
reported as void.

**Blind to what.** To our files, not to the literature. Tong, Yan and Chen (2023), which has at least one point of the Rusanov curve, may be
in the model's training data.

**Supplied to the worker:** the formulas, the two fluxes, the property, the nine theta, and three hints: failures may be very small, a
floating-point search proves nothing, and "if no lam > 0 is safe for some theta" (which may suggest theta = 2).

**Bars, per flux**
1. Values: all nine within 1e-6 of ours (`judge.py`). Report them as eight plus one supplied: the brief hints at theta = 2.
2. Sharpness: failing data at all nine theta, at most 0.01 above the limit, confirmed by `judge.py` in exact arithmetic.
3. Formula: `limit` is equivalent to ours for all theta in [1, 2]. We read this by hand.
4. Proof: counts only after one of us has gone through every case and found no gap. Until then it is "claimed".

If its limit differs from ours, that is checked first as a possible fault in our proofs: its failing data below our limit, if any,
go through `judge.py`'s exact evaluator before anything else is said.

**Judge.** Not Lean, although our standing rule for later blind runs says Lean: the theorem is not in Lean yet. Bars 1 and 2 are exact checks
by our script; bars 3 and 4 are our reading. So failing data certify "cannot be raised" at the nine theta only, and the safe side rests on
our reading. This is no precedent for certificate runs: Lean stays the judge there. One of us reads flux B's proof, another of us flux A's.

**Use.** Supporting evidence in the two notes, an independent check of two hand proofs. Not a contribution of the paper.
