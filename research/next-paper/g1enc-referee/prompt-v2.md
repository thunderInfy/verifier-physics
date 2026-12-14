# Referee brief: do these Lean statements say what their specs say?

You are an independent referee. You have no repository, no git and no network: only the files staged under
`/work/research/next-paper/g1enc-referee/v2/` (called "the folder" below): `common/` (specs, Lean library, two
excerpts) and one bundle of statement files, `bundles/<id>/statements/`. Read them with ordinary file tools. You may
write small scripts in /tmp to help you (a parser, an expander), but every verdict must rest on your own reading of
the files, and you must quote the lines it rests on.

## What is being claimed

A physics checker reads a spec file (JSON) that describes a numerical integrator and makes a claim about it. For
each of the 24 units below, the checker wrote a Lean 4 statement, the certificate statement, which is supposed to
say what the spec claims. Every proof in every file of this bundle was removed on purpose and replaced by `sorry`, and every comment was removed from the Lean library. Nothing in the bundle says whether any statement has a proof; that is not the question.

Some bundles may contain errors, possibly none. Judge each unit on its own.

These statements are not written in the spec's own variables. They use a deep embedding: every formula from the
spec is serialised as a term of the inductive type `Expr` (variables are `.var i`, indices into an environment
`env : ℕ → ℝ`), its value is `Expr.eval env e`, and a certificate predicate (`DELVerified`, `DMomentumVerified`,
`UpdateVerified`, `KernelVerified`, `UpdateOrderVerified`, `KernelOrderVerified`) says what holds on the domain `D`.
A generic "meaning theorem" in the library then turns the certificate into the claim.

Your job is to check two things.

- **(a) Encoding.** Is each `Expr` term the spec's formula, and nothing else? Check every formula: the discrete
  Lagrangian `L_d`, each claimed update equation (lhs and rhs), the conserved quantity `J`, the update map `Phi` or
  the kernel program `P` (target index and right-hand side of every assignment, in order), and the domain `D` (every
  atom, nothing missing and nothing extra). Check the variables: which index stands for which spec symbol and time
  level, and whether that agrees with the layout the Lean definitions actually use (`stepEnv` and `shift` in
  `Discrete.lean`, `updateStep` in `Update.lean`, `exec` in `Kernel.lean`). Check the parameters, the index `hi`
  that plays the role of the step `h`, and the order `p`. The dimension list `ctx` is secondary: say if it disagrees
  with the spec's `symbols`. `R` (order claims only) is not a spec formula: the checker computed it, and the
  statement asserts the identity `drift = h^(p+1) · R` on `D`. Check only that it is a polynomial in the right
  variables; you need not derive it.
- **(b) Meaning.** Does the conclusion in part 3 follow from part 1 by the named meaning theorem? Check it against the
  theorem's own statement in `lib/`. Does that conclusion say what the claim kind means for this spec
  (`claimkinds-excerpt.md`: the gloss and the quantifier)? Look for gaps: quantifier scope, extra or missing
  hypotheses, side conditions such as "no junk values", what counts as a trajectory or an orbit, and whether the
  theorem says less or more than the kind.

## What to trust and what not to

- Trust the Lean definitions (the code in `common/lib/`) and the statement text in part 1 of each file.
- Do not trust the variable-layout table at the top of each statement file, or part 4 ("Decoded"), which a script
  printed. Check each of them against the code.
- Each spec may make several claims; judge only the one named by the unit (`claims[i]`, counted from 0).
- `spec-format-excerpt.md` defines how a spec file is read: time levels `x_0, x_1, x_2`, `h > 0` added to every
  domain, update-map steps and kernel assignments run in order, and the expression grammar. Use it to read the specs.
  Where it describes the Lean side, treat that as a claim to check.

## Files

- `bundles/<id>/statements/<tag>.lean`: one per unit. A header (spec, claim index, kind, Lean module), then four
  parts:
  1. the certificate statement;
  2. its pieces as named definitions (`Ld`, `D`, `J`, `cs`, `Phi`, `P`, `R`, `n`, `hi`, `p`, `ctx`; each one occurs
     verbatim in part 1);
  3. the claim as the meaning theorem states it, written with those names;
  4. an infix decoding of the `Expr` terms with the spec's names (an aid only).
  The files are not meant to compile as they stand.
- `common/specs/variational/*.json`, `common/specs/kernels/*.json`: the spec files.
- `common/lib/PhysVerify/*.lean`: the Lean library, with every proof replaced by `sorry` and every comment removed.
  `Expr.lean`, `Discrete.lean`, `Update.lean`, `Kernel.lean` and `UpdateOrder.lean` are otherwise complete.
  `Deriv.excerpt.lean` and `EulerLagrange.excerpt.lean` hold only the definitions these statements use
  (`Expr.vars`, `Expr.dir`, `Expr.deriv`, `Expr.diffOK`, `Expr.physOK`, `NoAccel`, `Claims`, `PhysOK`), cut from
  the line ranges named in their headers.
- `common/claimkinds-excerpt.md`, `common/spec-format-excerpt.md`: quoted from the checker's source, with file:line.

## The 24 units

| tag | spec | claim |
|---|---|---|
| ker-central-quartic-adjoint-symplectic-euler-c0-upd | specs/kernels/central-quartic-adjoint-symplectic-euler.json | claims[0] update_conserves |
| ker-central-quartic-adjoint-symplectic-euler-c2-ord | specs/kernels/central-quartic-adjoint-symplectic-euler.json | claims[2] update_conserves_order_p |
| ker-central-quartic-explicit-euler-c1-ord | specs/kernels/central-quartic-explicit-euler.json | claims[1] update_conserves_order_p |
| ker-central-quartic-symplectic-euler-c0-upd | specs/kernels/central-quartic-symplectic-euler.json | claims[0] update_conserves |
| ker-central-quartic-verlet-c0-upd | specs/kernels/central-quartic-verlet.json | claims[0] update_conserves |
| ker-central-quartic-verlet-c1-ord | specs/kernels/central-quartic-verlet.json | claims[1] update_conserves_order_p |
| ker-oscillator-adjoint-symplectic-euler-c1-upd | specs/kernels/oscillator-adjoint-symplectic-euler.json | claims[1] update_conserves |
| ker-oscillator-implicit-midpoint-c0-upd | specs/kernels/oscillator-implicit-midpoint.json | claims[0] update_conserves |
| ker-oscillator-symplectic-euler-c1-upd | specs/kernels/oscillator-symplectic-euler.json | claims[1] update_conserves |
| ker-oscillator-symplectic-euler-c2-ord | specs/kernels/oscillator-symplectic-euler.json | claims[2] update_conserves_order_p |
| var-central-quartic-explicit-euler-c1-ord | specs/variational/central-quartic-explicit-euler.json | claims[1] update_conserves_order_p |
| var-central-quartic-symplectic-euler-c0-upd | specs/variational/central-quartic-symplectic-euler.json | claims[0] update_conserves |
| var-central-quartic-trapezoid-c0-dmom | specs/variational/central-quartic-trapezoid.json | claims[0] discrete_momentum_conserved |
| var-central-quartic-verlet-c0-upd | specs/variational/central-quartic-verlet.json | claims[0] update_conserves |
| var-central-quartic-verlet-c1-ord | specs/variational/central-quartic-verlet.json | claims[1] update_conserves_order_p |
| var-free-particle-2d-c0-dmom | specs/variational/free-particle-2d.json | claims[0] discrete_momentum_conserved |
| var-free-particle-2d-c1-dmom | specs/variational/free-particle-2d.json | claims[1] discrete_momentum_conserved |
| var-kepler-trapezoid-c0-dmom | specs/variational/kepler-trapezoid.json | claims[0] discrete_momentum_conserved |
| var-oscillator-implicit-midpoint-map-c0-upd | specs/variational/oscillator-implicit-midpoint-map.json | claims[0] update_conserves |
| var-oscillator-midpoint-c0-del | specs/variational/oscillator-midpoint.json | claims[0] del_equations |
| var-oscillator-midpoint-c2-dmom | specs/variational/oscillator-midpoint.json | claims[2] discrete_momentum_conserved |
| var-oscillator-rectangle-rule-c0-del | specs/variational/oscillator-rectangle-rule.json | claims[0] del_equations |
| var-oscillator-symplectic-euler-map-c1-upd | specs/variational/oscillator-symplectic-euler-map.json | claims[1] update_conserves |
| var-oscillator-symplectic-euler-map-c2-ord | specs/variational/oscillator-symplectic-euler-map.json | claims[2] update_conserves_order_p |

## How to work

1. Read `lib/` first: `Expr` and `Expr.eval`, then each certificate predicate and each meaning theorem used above.
   Work out the variable layout from the definitions themselves.
2. For each unit, read the spec and part 1 of its statement file. Map every `.var i` to a spec symbol and level.
   Compare each formula with the spec string node by node, using the grammar in `spec-format-excerpt.md`. For update
   maps written as several steps, compose the steps yourself. For kernels, check every assignment's target and
   its position in the program. Check every atom of `D` against the spec's `domain` (plus `h > 0`).
3. Check part 3 against the meaning theorem's statement and against the claim kind.
4. The same issue may recur across units (a library-level point, say). Report it once in `overall_notes` and
   refer to it from each unit it affects.

Do not soften findings, and do not invent them. If you cannot decide, say `unclear` and say what would settle it.

## Output

Write exactly one file, `/work/review.json`, and nothing else. It must be valid JSON of this form:

```json
{
  "units": [
    {
      "tag": "var-oscillator-midpoint-c0-del",
      "spec": "specs/variational/oscillator-midpoint.json",
      "claim_index": 0,
      "kind": "del_equations",
      "encoding": "match | mismatch | unclear",
      "meaning": "match | mismatch | unclear",
      "verdict": "match | mismatch | unclear",
      "issues": [
        {
          "part": "encoding | meaning",
          "severity": "wrong claim | weaker than claimed | stronger than claimed | cosmetic",
          "what": "one or two sentences",
          "spec_quote": "the spec text, with file and key",
          "lean_quote": "the Lean text, with file:line"
        }
      ],
      "notes": "anything else, briefly"
    }
  ],
  "overall_notes": [
    {"what": "...", "units": ["tag", "..."], "quotes": ["file:line ...", "..."]}
  ]
}
```

`verdict` is `mismatch` if either part is a mismatch, otherwise `unclear` if either part is unclear, otherwise
`match`. A unit may have `match` with an empty `issues` list. Give all 24 units, in the order of the table above.
