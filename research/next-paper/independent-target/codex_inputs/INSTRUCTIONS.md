# Task

`paper.tex` (in this directory) is an excerpt from a paper. Read it, then write one file, `target.lean`, in this
directory: a Lean 4 + Mathlib statement of part (i) of the Proposition at the bound c = 1/3, that is,

> H is monotone on B_{λ,1/3} for every λ > 0,

as a definition `def target : Prop := ...`. Do not prove it; only state it.

Requirements:
- Write the flux F, the local speed M(p,q) = max(|p|,|q|), the update H and the CFL box by hand from the paper's
  mathematical definitions. Use Lean's `|x|` (abs) and `max` for |.| and max. Use real numbers (`ℝ`).
- "Monotone on the box in the componentwise order" may be stated with Mathlib's `MonotoneOn` (e.g. on `ℝ × ℝ × ℝ`,
  if you are sure the order there is componentwise) or with a self-contained definition written out with explicit
  inequalities. Say in a comment which you chose and why it matches the paper's definition.
- State exactly what the paper says: keep the paper's quantifiers, strictness of inequalities and conditions on
  λ and the box as written. If something in the paper is ambiguous, pick the most literal reading and note it in a
  comment.
- Put every definition inside `namespace IndependentTarget ... end IndependentTarget`. Do not write `import` lines
  (the file is pasted after `import Mathlib`-style imports). No `sorry`, no axioms, no theorems.
- Work only with the files in this directory. Do not read or search any other file on this machine, do not use the
  web, and do not run Lean (none is installed here). You don't need to run any command besides reading
  `paper.tex` and writing `target.lean`.

When done, reply with the full text of `target.lean`.
