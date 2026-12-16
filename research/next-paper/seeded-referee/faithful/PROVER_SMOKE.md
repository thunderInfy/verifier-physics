# Prover smoke run (`prover.py`, real Lean, not in CI)

One run of `prover.make_prove` with the real `../harness/leanrun.py` `run`, on toy obligations we wrote for this
run. None comes from a base; no base file (pre-signing or later) was proved. 16 Dec 2026, from commit 6e80849e plus
the uncommitted `prover.py`. VM: 4 CPUs, load average about 0.5-1.0. Lean `leanprover/lean4:v4.30.0-rc1`
(`lean/lean-toolchain`); Mathlib from the cache (`lake exe cache get`, then `lake build PhysVerify.Scheme`, in
`lean/`, about 5 min in all).

Pin of these results (`prover.pin()` on that tree, read afterwards; the smoke was not rerun, the proving path is
unchanged): toolchain `leanprover/lean4:v4.30.0-rc1`, Mathlib `f369f66ea08e49c46a2fffaceb6699e6bef11555`,
preamble_sha256 `4000000`: `7812c55ceae90c92cc551bb0a0df7d48e1c84f653cd988b9c3aa0f1954b393fd`, `8000000`:
`acae62593eeb01dcffab1b474ee9b7e36342098cd7024d4d43e6415846f792e0` (section 2's runs used preambles at 1000 and
2000, which this pin does not cover), sources_sha256 (added to the pin afterwards, and later widened to the Lean
modules Scheme.lean imports transitively, which today adds Harten.lean; `git log 6e80849e..HEAD -- lean/
physverify/lean_backend.py research/next-paper/seeded-referee/harness/leanrun.py` lists no commit at the commit that
widened it, so all four files are as the smoke run had them): `lean/PhysVerify/Harten.lean`:
`ecb9f27c2aeb1d0ae24f52c1d7de6c13ee2f1d72d0b537dd91e71712ec49ab4a`, `lean/PhysVerify/Scheme.lean`:
`6a750f373d26b038438e4a1ede8fc368fcc80db8c59b324f612a779f4b8742b3`, `physverify/lean_backend.py`:
`f17b3d4a9624d69485022974e42a7896155651acff9616aa526951403ebdbb87`,
`research/next-paper/seeded-referee/harness/leanrun.py`:
`d64fecaacb13d1f71b3c54f5c86efe34b0204313379a7efbc3b5ba9420939162`. Its cache files were in the old pinless format;
`load_cache` now refuses them.

Since 16 Dec 2026 the pin also covers `research/next-paper/seeded-referee/faithful/prover.py` itself (READINGS.md,
"The pin covers prover.py"). The smoke ran under the earlier pin, from an uncommitted `prover.py` that has been edited
since, so no hash of it is recorded here; its caches would be refused on that field as well, which is expected.

## 1. Section 5's route at 4000000

Command (from the repository root): `uv run python /tmp/w1507-smoke.py /tmp/w1507-smoke-out`. The script builds each
obligation with `rewrite.obligation` from a site that `rewrite.sites` finds on a toy base, so the proof texts are
exactly the ones `rewrite.py --obligations` writes for that family; T4 is the same F6-negate route on a flip we
made wrong on purpose. It then calls `prove = prover.make_prove(cache, log_dir=...)` (runner `leanrun.run`, the
default) once with the four obligations.

| id | family / site | statement `(base) ↔ (rewrite)` |
|---|---|---|
| T1 | F6-unnegate@1.1 | `(∀ (a b : ℝ), 0 ≤ a ∧ a < b → ¬ (b < a)) ↔ (∀ (a b : ℝ), 0 ≤ a ∧ a < b → a ≤ b)` |
| T2 | F5-and@1.0 | `(∀ (a b : ℝ), 0 ≤ a ∧ a < b → ¬ (b < a)) ↔ (∀ (a b : ℝ), a < b ∧ 0 ≤ a → ¬ (b < a))` |
| T3 | F2-swap@1.1.1 | `(∀ (x y : ℝ), x ≤ min (x + 2) y → 0 ≤ max (y - x) (x - y)) ↔ (∀ (x y : ℝ), x ≤ min (x + 2) y → 0 ≤ max (x - y) (y - x))` |
| T4 | F6-negate@1.0, wrong flip `x ≤ y` -> `¬ (x < y)` | `(∀ (x y : ℝ), x ≤ y ∨ 0 < x - y) ↔ (∀ (x y : ℝ), ¬ (x < y) ∨ 0 < x - y)` (false: the base holds, the rewrite fails at x = 0, y = 1) |

Result: one Lean batch (one file) at 4000000, 4.4 s for the whole `prove` call (4.6 s wall for the process).

| id | result | reason | budget | error lines |
|---|---|---|---|---|
| T1 | true | proved | 4000000 | |
| T2 | true | proved | 4000000 | |
| T3 | true | proved | 4000000 | |
| T4 | false | rejected | 4000000 | `line 2: unsolved goals` |

T4's rejection is not a heartbeat error, so it was not run again (one runner call in all). The cache file afterwards
held the four statements with these results.

## 2. The heartbeat message and the 8000000 retry

No toy proof we know exhausts 4000000 heartbeats in reasonable time, so this check runs the same `make_prove` with a
runner that passes `heartbeats // 4000` to the real `leanrun.run` (4000000 -> 1000, 8000000 -> 2000). The prover's
records still show 4000000 / 8000000, the budgets it asked for. Command: `uv run python /tmp/w1507-smoke-hb.py
/tmp/w1507-smoke-hb-out`. Obligations: T1 above (control) and

    H1: ∀ (x y z : ℝ), x * y * z > 1 → x + y + z < 0 → x ^ 4 + y ^ 4 + z ^ 4 > x * y
        proof: intro x y z h h2; nlinarith [sq_nonneg x, sq_nonneg y, sq_nonneg z, sq_nonneg (x * y),
               sq_nonneg (y * z), sq_nonneg (x - y)]

Result: two runner calls, 9.3 s in all (5.1 s, 4.2 s). Call 1 (both, at 1000): T1 proved; H1 rejected with the error
line below. Call 2 (H1 alone, at 2000): rejected again with a heartbeat error, so H1 is final, reason `heartbeat`,
decided at 8000000. The error lines, as leanrun's `log=` file gives them:

    line 1: (deterministic) timeout at `whnf`, maximum number of heartbeats (1000) has been reached
    line 1: (deterministic) timeout at `whnf`, maximum number of heartbeats (2000) has been reached

Lean's full message continues on the next lines (`Note: Use set_option maxHeartbeats <num> to set the limit.` and a
diagnostics hint); leanrun keeps only the first line, which holds the phrase. `prover.HEARTBEAT_ERROR` = `maximum
number of heartbeats` is in it: the constant was right, nothing changed. The number Lean prints is the option's value
(here 1000; at execution 4000000). `tests/test_seeded_faithful_prover.py` reads the two lines above from this file and
checks the constant against them.

## 3. What else we saw

- This Lean prints some errors with a code: `error(lean.unknownIdentifier): Unknown constant ...`. leanrun's
  per-theorem regex (`: error: ?(.*)`) does not read those lines (lean_backend's `: error` check still marks the
  theorem as failed). If such an error leaves a theorem with no other error and no axiom report, leanrun raises
  `BatchFailed("Lean did not reach ...")`; prover.py's reading d sends that batch's obligations alone, and one that
  still raises it alone is `rejected`, with the message as its error line. Two ill-formed toy statements (an unknown
  name, `x ≤ (x, x)`) did not reach that path: Lean auto-bound the unknown name, and both came back as ordinary
  rejections (`Function expected at`, `Type mismatch`), about 4 s each.
- Not exercised for real: the wall-clock guard (BatchFailed `timeout`) and its solo runs; the fake-runner tests
  cover them.

## Appendix: the scripts (kept in /tmp during the run; their core, for a rerun)

Section 1 (run from the repository root; `sys.path` holds this directory):

    import prover as PR, rewrite as RW
    B1 = "∀ (a b : ℝ), 0 ≤ a ∧ a < b → ¬ (b < a)"
    B2 = "∀ (x y : ℝ), x ≤ y ∨ 0 < x - y"
    B3 = "∀ (x y : ℝ), x ≤ min (x + 2) y → 0 ≤ max (y - x) (x - y)"
    def item(iid, base, key, **over):
        g = dict(next(g for g in RW.sites("toy", base)[0] if g["site_key"] == key)); g.update(over); g["id"] = iid
        name, st, pf = RW.obligation(g, base)
        return {"name": name, "item": iid, "base": "toy", "site_key": key, "statement": st, "proof": pf}
    obl = [item("T1", B1, "F6-unnegate@1.1"), item("T2", B1, "F5-and@1.0"), item("T3", B3, "F2-swap@1.1.1"),
           item("T4", B2, "F6-negate@1.0", new="¬ (x < y)", text="∀ (x y : ℝ), ¬ (x < y) ∨ 0 < x - y")]
    prove = PR.make_prove(OUT / "cache.json", log_dir=OUT / "log")
    got = prove(obl)

Section 2: the same `make_prove` with `runner=scaled`, where `scaled(items, heartbeats, timeout=None, log=None,
stats=None)` returns `PR.leanrun.run(items, heartbeats // 4000, timeout=timeout, log=log, stats=stats)`, on T1 and
H1 (proof lines joined with a newline).
