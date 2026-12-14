# Task

`paper.tex` (in this directory) is an excerpt from a paper. Read it, then write one file, `target.lean`, in this
directory: Lean 4 + Mathlib statements of BOTH parts of the Proposition, as two definitions

- `def target_i : Prop := ...`  (part (i), for every c the paper allows, not only c = 1/3)
- `def target_ii : Prop := ...` (part (ii))

Do not prove them; only state them.

Requirements:
- Write the flux F, the local speed M(p,q) = max(|p|,|q|), the update H and the CFL box by hand from the paper's
  mathematical definitions. Use Lean's `|x|` (abs) and `max` for |.| and max. Use real numbers (`ℝ`). H depends on
  λ; make that dependence explicit.
- "Monotone on the box in the componentwise order" may be stated with Mathlib's `MonotoneOn` (e.g. on `ℝ × ℝ × ℝ`,
  if you are sure the order there is componentwise) or with a self-contained definition written out with explicit
  inequalities. Say in a comment which you chose and why it matches the paper's definition. Do the same for
  "u ≤ v (componentwise)" in part (ii).
- State exactly what the paper says: keep the paper's quantifiers, their order, strictness of inequalities, and the
  conditions on c, λ and the box as written (including any condition the Setting puts on c and λ). If something in
  the paper is ambiguous, pick the most literal reading and note it in a comment.
- Do not state the final "Hence ..." sentence.
- Put every definition inside `namespace IndependentTargetFull ... end IndependentTargetFull`. Do not write `import`
  lines (the file is pasted after `import Mathlib`-style imports). No `sorry`, no axioms, no theorems.
- Work only with the files in this directory. Do not read or search any other file on this machine, do not use the
  web, and do not run Lean (none is installed here). You don't need to run any command besides reading
  `paper.tex` and writing `target.lean`.

When done, reply with the full text of `target.lean`.
