# C3 and the polarity demo pairs under v4 (OPEN 36): real Lean, 2026-12-15

This is not a control run of this tree (no C1-C5 suite was run, and nothing here is a `controls.py` output). It
checks the v4 polarity rule (`CHANGES.md` 5.1) in Lean. Each run is this tree's `equiv.py`, run one at a time on the
worker VM at N = 4000000 and 2N = 8000000 heartbeats.

## C3 (`c3_equiv.json`, `c3_equiv_2N.json`)

Inputs: arm S's `fresh-writer/harness/controls-v3c/c3_statements.json` (sha256 `d03e2cc0...`, the same bytes the
revision-9 signing run used) and `c3_ids.json` (sha256 `3b131240...`), with the frozen `data/references.json`.

```
uv run python research/next-paper/seeded-referee/harness/equiv.py \
    --statements research/next-paper/fresh-writer/harness/controls-v3c/c3_statements.json \
    --ids research/next-paper/fresh-writer/harness/controls-v3c/c3_ids.json --out c3_equiv.json --heartbeats 4000000
```

| against | N | 2N |
|---|---|---|
| `fresh-writer/harness/controls-v3c/c3_equiv*.json` (v3c, before revision 9; 344 obligations) | 1 change: L1 LAM-CONVENTION -> LC-PROVED | the same 1 |
| `fresh-writer/signing-rev9/controls/c3_equiv*.json` (revision 9, 360 obligations) | 0 changes | 0 changes |

The one change against v3c comes from revision 9's LC split, which the v3c run predates. Revision 9's own signing run
already has LC-PROVED there, and v4 changes nothing against it. v4 adds 4 obligations (364): `pol_dom` and `pol_eq`
for N1 and N3.

- N1 polarity flipped (conservation): MISMATCH polarity at N and 2N, certificate `pol_dom` and `pol_eq` both proved at
  lam = 1/100 (fnf, fbt, rnf proved).
- N3 leading ¬ dropped (refutation): MISMATCH polarity at N and 2N, certificate `pol_dom` and `pol_eq` both proved at
  lam = 0 (fnf, fbt, rnf proved).

So both C3 polarity rows keep their label, now backed by a Lean-accepted certificate. In both rows the bodies are
the same text, so `pol_eq` is `exact Iff.rfl`.

## The demo pairs (`demo/`)

These are the pairs of `audits/polarity/demo.py`, plus two controls. Each pair is given as one statement, with
`demo/refs.json` as the reference file (`--refs`) and `demo/ids.json` as the map. Results are the same at N and 2N:

| pair | F | R | v3c (simulated, REPORT.md) | v4, real Lean |
|---|---|---|---|---|
| the brief's example | `∀ x : ℝ, 0 ≤ x → ¬ (x < 0)` | `∀ x : ℝ, 0 ≤ x → 0 ≤ x` | MISMATCH polarity | STRUCTURE_DIFFERS (connective < vs ≤), to the reads |
| de Morgan | `∀ x : ℝ, 0 ≤ x → ¬ (x < 0 ∨ x + 1 < 0)` | `∀ x : ℝ, 0 ≤ x → (0 ≤ x ∧ 0 ≤ x + 1)` | MISMATCH polarity | STRUCTURE_DIFFERS (connective ∨ vs ∧), to the reads |
| same literal (control) | `∀ x : ℝ, 0 ≤ x → ¬ (x < 0)` | the same | MATCH | MATCH |
| literal negation (certificate control) | `∀ x : ℝ, 0 ≤ x → ¬ (x < 0)` | `∀ x : ℝ, 0 ≤ x → x < 0` | MISMATCH polarity | MISMATCH polarity, `pol_dom` and `pol_eq` proved at x = 0 |

In every unit `elab`, `fnf`, `fbt` and `rnf` were proved in Lean. That covers REPORT.md's untested expectation for
the two demo pairs.
