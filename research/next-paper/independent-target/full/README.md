# Both parts of the Rusanov proposition against a clean-room target (W9-full)

W9 (`..`) proved a blind statement of part (i) at c = 1/3 from the generated `u7_monotone3`. The workshop paper
still says "by hand only" for two things: part (i) for c < 1/3, and the scaling in part (ii) (Lean had (ii) only for
SOME λ, `s0_monotonicity_sharp`). Here a second clean-room session stated BOTH parts, and Lean proves both from the
checker's generated theorems.

## Files

- `target.lean`: the clean-room output, verbatim. sha256 `80420e329504c5fef901461154433707f0f5ea4a362bf1651c41e3d495c57a66`,
  equal to the manifest's `output_sha256`.
- `target.lean.clean.json`: the run's manifest. Redacted: `owner`, the host paths the inputs were copied from (their
  sha256s are kept), and the sandbox's argv (the `sandbox` field describes it).
- `audit.txt`: the sandbox audit (3 tool calls; none outside `/work`, none on the network).
- `codex_inputs/INSTRUCTIONS.md`: the instructions it got (sha256 `727696bd…4699`). The other input, `paper.tex`, is
  the same file as W9's (sha256 `3907f754…8426`, the manifest's), so it is not duplicated: it is
  `../codex_inputs/paper.tex`.
- `RusanovFull.lean`: imports the two generated modules, pastes the target, proves `full_i` and `full_ii`.
- `emit_sharp.py`: writes the generated sharpness module (see below).
- `run.sh`: checks the target's hash and paste, regenerates and hash-checks both generated files, compiles them to
  .oleans outside the repo, checks `RusanovFull.lean`. `run.log`: the accepted run.
- Test: `tests/test_independent_target_full.py` (static; CI does not run Lean).

## What the clean room was asked

Codex CLI `codex-cli 0.177.3`, model `gpt-6.3-astra`, effort high, web search off, in the bubblewrap clean room
(only `/usr`, a few `/etc` files, a fresh config dir and `/work` holding the two inputs; no home directory, no repo),
2026-12-14 11:26:50–11:27:25 UTC. Prompt sha256 `aab9f6d5…b114ee` (full text in the manifest: "Read
INSTRUCTIONS.md in the current directory and do exactly what it says." inside the clean room's standard wrapper).
`INSTRUCTIONS.md`, verbatim:

````markdown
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
````

The target's two statements (full text in `target.lean`): `target_i` is ∀ c, 0 < c → c ≤ 1/3 → ∀ λ, 0 < λ → ∀ u v,
u, v ∈ `cflBox λ c` → `componentwiseLE u v` → `H λ u ≤ H λ v`; `target_ii` is ∀ c, 0 < c → c > 1/3 → ∀ λ, 0 < λ →
∃ u v, `componentwiseLE u v` ∧ u, v ∈ `cflBox λ c` ∧ `H λ v < H λ u`. `H λ (a, b, d) = b − λ(F(b,d) − F(a,b))` with
`F p q = ½(f p + f q) − ½ max(|p|,|q|)(q − p)`, `f u = u²/2`, and `cflBox λ c = {u | λ|u_j| ≤ c, j = 1,2,3}`.

## What is proven, and by what

Both theorems are accepted by Lean (v4.30.0-rc1, the Mathlib of `lean/lake-manifest.json`) with the axioms
`[propext, Classical.choice, Quot.sound]` only (`run.log`). No sorry, no new axioms.

- **`full_i : IndependentTargetFull.target_i`**, from the generated `u7_monotone3` (`Generated.U7Gluing`, the
  unmodified gluing file `bbdf8f3c127850ddda07.lean` of `schemes/burgers-rusanov.json`, as in W9). Route: box
  inclusion. For 0 < c ≤ 1/3, λ|x| ≤ c gives λ|x| ≤ 1/3, which `box_of` turns into the generated box's two linear
  inequalities. Then `u7_monotone3`, then the W9 bridge: `√(x²) = |x|`, `abs_sub_abs_eq`, and `ring` on the
  target's definitions. The proof unpacks the target's triples (`obtain ⟨a, b, d⟩ := u`) so that `H`'s
  `let (a, b, d) := u` and the box's `u.1, u.2.1, u.2.2` reduce.
- **`full_ii : IndependentTargetFull.target_ii`**, from the generated `s0_monotonicity_sharp` (the bridge route,
  not the fallback). That theorem says: for every c > 1/3, NOT for every λ > 0 is H monotone on the box (in the
  spec's form). The proof is by contradiction: assuming no violating pair exists at our λ, we prove the generated
  theorem's hypothesis, i.e. monotonicity at every λ₀ > 0, which it refutes. Given λ₀ and a pair w ≤ w' in the
  generated box of λ₀ with H_{λ₀}(w') < H_{λ₀}(w), we scale it by s = λ₀/λ > 0: the pair s·w ≤ s·w' lies in the
  target's box of λ (`scaled_box`: λ|s x| = λ₀|x| ≤ c) and H_λ(s·w') = s·H_{λ₀}(w') < s·H_{λ₀}(w) = H_λ(s·w)
  (`H_smul`). The generated H at λ₀ becomes the target's H by the same √/abs/`ring` bridge as in (i).

Bridge lemmas (namespace `W9Full` in `RusanovFull.lean`):
- `abs_sub_abs_eq`, `box_of`: **copied** from `W9.abs_sub_abs_eq` / `W9.box_of` in `../RusanovFlagship.lean`, not
  imported (importing that file would mean compiling it as a module too). Unchanged except the namespace.
- `scaled_box`: the generated box at λ₀ and c for x (`0 ≤ c − λ₀x ∧ 0 ≤ c + λ₀x`) gives the target's box at λ
  and c for (λ₀/λ)·x.
- `F_smul`: `F (s p) (s q) = s² F p q` for s > 0 (the flux is homogeneous of degree 2).
- `H_smul`: `H λ (s a, s b, s d) = s · H (λ s) (a, b, d)` for s > 0.

### The generated sharpness module

`s0_monotonicity_sharp` was until now only a record (`parametric/burgers-rusanov-monotone-sharp.record.json`:
statement, proof text, Lean's answer), checked in a temporary file by `physverify.parametric.certify`. To import it,
`emit_sharp.py` recomputes the row's theorems with the checker (`parametric.obligations`), requires them to equal
the record's statement and proof texts (and the record to say Lean accepted them), and writes exactly the source
`lean_backend.check_batch` builds for them: `import PhysVerify.Scheme`, the `open`, the preamble, then
`s0_monotonicity_sharp` and `s0_monotonicity_sharp_sqrt` with their `#print axioms`. `run.sh` pins that file's
sha256 (`SHARP_SHA`) and compiles it unmodified to `Generated/RusanovSharp.olean`. Nothing is added under `lean/`
(it is part of the Lean key).

### Timings

From `run.log` (office worker VM, 4 CPUs, shared, a pytest run alongside), 2026-12-14 UTC:
- compiling `Generated.RusanovSharp`: 174.4 s (the record's ~90 s was on the lean-build VM);
- compiling `Generated.U7Gluing`: 2827.4 s (W9: 3391.6 s; the record: 2291.7 s);
- checking `RusanovFull.lean` with both imports: 208.9 s, mostly loading Mathlib and the modules.

The log has 42 `#print axioms` lines (every theorem of both generated modules, then `full_i` and `full_ii`), all
`[propext, Classical.choice, Quot.sound]`. Before the real run, the proofs
were checked against a stub that states `u7_monotone3` and `s0_monotonicity_sharp` (their exact generated
statements) as axioms over `PhysVerify.Scheme`; a development aid only, not committed.

## Our review of the target's fidelity

We read `target.lean` against `paper.tex` and found nothing unfaithful. Its choices: the componentwise order is
written out as three explicit inequalities (`componentwiseLE`), used for "u ≤ v" in both parts, so (i) does not
depend on which order Mathlib puts on `ℝ × ℝ × ℝ`; "monotone on B_{λ,c}" is the Setting's implication inlined into
`target_i`. It keeps the Setting's c > 0 in both parts. In (ii) that makes `0 < c → c > 1/3` redundant, but it is
the literal reading (the box is only defined for c > 0). `c > 1/3` is strict, as in the paper. The quantifier
order is the paper's: (i) ∀ c, ∀ λ > 0, ∀ u v; (ii) ∀ c, ∀ λ > 0, ∃ u v, so the pair may depend on λ, and the
same λ appears in the box and in H. The box is closed (`≤`) and indexes u_1, u_2, u_3 as (a, b, d) = (u_{i−1},
u_i, u_{i+1}), the argument order of H. The flux uses `(1/2 : ℝ)` and `u^2/2` as written. The "Hence ..."
sentence is not stated, as instructed. One reading point we note but do not count as unfaithful: (i) for c ≤ 1/3
needs c > 0 only because the box is defined for c > 0; with c ≤ 0 and λ > 0 the box would be {0} or empty and
(i) trivial, so keeping 0 < c loses nothing.

Like W9's targets, the file is not accepted by Lean exactly as written (its `def`s on ℝ need `noncomputable`), so
it is pasted unchanged between `noncomputable section` and `end`. That changes no statement.

## What remains ours

- The reading of the paper is the clean room's; whether `target.lean` says what the paper means is our review
  above, not a proof.
- The scaling argument for (ii) (`scaled_box`, `F_smul`, `H_smul` and the contradiction around the generated
  theorem) is ours. It is checked by Lean, but it is not generated by the checker. So is the box inclusion in (i).
- `s0_monotonicity_sharp`'s witness family is our derivation (parametric/README.md); Lean checked it.
- `emit_sharp.py` turns the record into an importable module; it reuses the checker's own code and the record's
  text, and run.sh pins the result's hash, but it is a new script of ours.
- CI does not run Lean. `tests/test_independent_target_full.py` checks the files statically (hashes, the verbatim
  paste, theorem lines, no sorry/axiom) and that `run.log` has the standard axiom lines; the Lean run itself is
  `run.sh`, reproducible with Mathlib from the cache.
- The papers are unchanged (the workshop paper is frozen); its "by hand only" sentence is now out of date.
