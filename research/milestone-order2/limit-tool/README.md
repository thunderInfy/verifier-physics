# Limiter in, exact step limit and Lean proof out

One step of PyClaw classic, order 2, on Burgers' equation, periodic cells, exact arithmetic, as in
[../EXACT_LIMIT.md](../EXACT_LIMIT.md). For each limiter phi of a class the step keeps the range of the data exactly for
`lam <= C*`, and `C*` depends on phi alone. So far each `C*` was derived by hand. This tool takes phi as a piecewise
rational function, finds `C*` exactly, writes a Lean file with the proof and runs Lean on it.

    python limit_tool.py examples.json --out examples        # needs Lean and a built Mathlib
    python limit_tool.py examples.json --out DIR --no-lean   # the search and the Lean files only
    python mutants.py                                        # are wrong limits rejected?

## Results on the examples

| limiter | C* | supremum of the loss | total variation | status | Lean, s |
|---|---|---|---|---|---|
| minmod | 7/8 | limit r -> 0+, not attained | same limit | PROVED | 55.6 |
| van Leer | 3/4 | limit r -> 0+, not attained | same limit | PROVED | 31.9 |
| van Albada, 0 for r <= 0 | 7/8 | limit r -> 0+, not attained | same limit | PROVED | 10.7 |
| min(r + 8r^2, 2r, 2) | 31/40 | at the breakpoint 1/8 | same limit | PROVED | 15.2 |
| min(r^2, 1) | 47/48 | at the breakpoint 1 | kept up to 7/8, open between | PROVED | 10.0 |
| superbee | 3/4 | limit r -> 0+, not attained | same limit | PROVED | 19.9 |
| ospre | 13/16 | limit r -> 0+, not attained | same limit | PROVED | 8.1 |
| rational peak | 44/45 | inside a piece, at 1/2 | kept up to 7/8, open between | PROVED | 6.4 |
| irrational above 7/8 | 0.9758833411... | inside a piece, at an irrational r in (3229/4240, 3657/4802) | kept up to 7/8, open between | PROVED | 12.7 |
| irrational below 7/8 | 0.8465765951... | inside a piece, at an irrational r in (677/1273, 794/1493) | same limit | PROVED | 16.6 |
| jump, not attained | 8/9 | limit at 1/2 from the left, not attained | kept up to 7/8, open between | PROVED | 11.0 |
| no loss | 1 | no loss anywhere | kept up to 7/8, open between | PROVED | 7.2 |

`examples.json` has the definitions. The first five limits were known, by hand and in Lean, before the tool was written;
the tool does not use them. The two irrational limits are

- irrational above 7/8: the root of 256 C^3 - 352 C^2 - 1381 C + 1445 in (40/41, 41/42), about 0.9758833411
- irrational below 7/8: the root of 18579456 C^7 - 60650496 C^6 - 72323680 C^5 + 621041041 C^4 - 1207435696 C^3 + 1152432746 C^2 - 566915736 C + 115581501 in (11/13, 72/85), about 0.8465765951

"Lean, s" is one run on a VM shared with other jobs. `examples/results.json` has the statuses, limits, axioms, times and
file hashes.

We also ran the finished tool once on 21 limiters that are not in this folder: 14 random ones with one or several pieces,
chosen so that every kind of supremum occurs, and 7 made to be awkward (phi = 0 everywhere, a single point as a piece, a
rational limit reached at an irrational r, and so on). All 21 were PROVED; the slowest took Lean 93 s with test suites
running beside it.

## The three answers

- **PROVED**: Lean accepted the file (exit code 0, no error, no `sorry`), each theorem listed in the file uses only the
  axioms `propext`, `Classical.choice` and `Quot.sound`, and the check of the definition below agreed.
- **FOUND, NOT PROVED**: the search has the exact limit, but one of these did not happen. The reason is in `results.json`.
- **REFUSED**: not a limiter the tool handles, with the reason.

## What is proved

The class, from `../exact-limit-lean/Enough.lean`:

```lean
structure LimiterClass (φ : α → α) (P : α) : Prop where
  P_pos : 0 < P
  P_le_two : P ≤ 2
  zero : ∀ r, r ≤ 0 → φ r = 0
  nonneg : ∀ r, 0 < r → 0 ≤ φ r
  le_two : ∀ r, 0 < r → φ r ≤ 2
  le_mul : ∀ r, 0 < r → φ r ≤ P * r
```

The property and the step, from `Enough.lean` and `ClassLimit.lean`:

```lean
def InRange (u v : ZMod N → α) : Prop :=
  ∀ i, min (u (i - 1)) (min (u i) (u (i + 1))) ≤ v i ∧ v i ≤ max (u (i - 1)) (max (u i) (u (i + 1)))

def classStep {N : ℕ} (φ : α → α) (efix : Bool) : α → (ZMod N → α) → ZMod N → α :=
  if efix = true then burgersStepFix φ else burgersStep φ
```

A generated file defines the limiter and proves four or more theorems about it. For `minmod`:

```lean
def phi {α : Type*} [Field α] [LinearOrder α] (r : α) : α :=
  if r ≤ 0 then 0
  else if r ≤ 1 then r
  else 1

theorem phi_range_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep phi efix nu u)) ↔ lam ≤ 7 / 8 :=
```

- `phi_inClass`: `LimiterClass phi P`, with P = 1 or P = 2.
- `phi_range_iff`: as above, with and without the entropy fix.
- Total variation, if `C* <= 7/8`: `phi_tv_iff`, the same with `TV (classStep phi efix nu u) ≤ TV u`.
- Total variation, if `C* > 7/8`: `phi_tv_kept` (it never grows if `lam <= 7/8`) and `phi_tv_fails` (for every
  `lam > C*` there are six cells on which it grows). **Between 7/8 and `C*` it is open.** The report says so.

If `C*` and the place of the supremum are rational, the theorems hold over every linearly ordered field, otherwise over ℝ.
An irrational limit is fixed inside the statement, as a root of a written-out polynomial in a rational interval, and
`limit_exists_unique` proves that there is exactly one such number:

```lean
theorem limit_exists_unique : ∃! C : ℝ, 1445 - 1381 * C - 352 * C ^ 2 + 256 * C ^ 3 = 0 ∧ 40 / 41 < C ∧ C < 41 / 42 := by

theorem phi_range_iff {C : ℝ} (hC : (1445 - 1381 * C - 352 * C ^ 2 + 256 * C ^ 3 = 0 ∧ 40 / 41 < C ∧ C < 41 / 42))
    (efix : Bool) (lam : ℝ) :
    (∀ (N : ℕ) [NeZero N] (nu : ℝ) (u : ZMod N → ℝ), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep phi efix nu u)) ↔ lam ≤ C :=
```

That this polynomial is irreducible, so that `C*` is irrational and the polynomial minimal, is computed in Python and not
proved in Lean. No theorem depends on it.

## How it works, and who checks what

1. **Search** (`limit_search.py`, `limit_poly.py`; Python fractions, no floats). With p = phi(r)/r and q = r/(1 + 2r),
   `C*` = 1 - sup (p - 2q)^2/(8p(1 - q)) over the r > 0 with p > 2q ("The limit as a formula" in `../EXACT_LIMIT.md`). On
   a piece this loss is a rational function. Its candidates are the ends of the piece, r -> 0+ and the roots of the
   derivative, isolated with Sturm sequences. Irrational values are compared as algebraic numbers.
2. **Certificates** (`limit_certs.py`). Every inequality the proof needs says that an integer polynomial F is nonnegative
   on an interval. The certificate is c F = S^2 (r - a)^i (b - r)^j H and a subdivision on whose parts H has
   nonnegative coefficients in a coordinate that runs from 0 to infinity.
3. **Lean** (`limit_write.py` writes, `limit_lean.py` runs). `LimitCert.lean` proves once that a certificate which passes
   a Boolean check implies the inequality, and derives the theorems from such checks. A generated file contains the
   certificates; `decide +kernel` evaluates the check in Lean's kernel. No tactic has to find an inequality.
   At an irrational maximum the file proves instead that the loss rises before and falls after a root of the derivative.
4. **Check of the definition** (`check_definition.py`, shares no code with the rest). Lean evaluates the generated `phi`
   over ℚ at some r <= 0, at every breakpoint and inside every piece. This is the same `phi` the theorems are about, for
   it is defined over any ordered field. The values are compared with the JSON, read by separate code, at more points per
   piece than two different quotients of these degrees can share. The range theorem is also written again from the limit in
   the report, and Lean must accept the generated theorem as its proof.
5. **Wrong limits** (`mutants.py`, `mutants.json`). For six limiters the file is written again with `C* + 1/1000` and
   `C* - 1/1000`, with new certificates where they exist. Lean rejected all 12 files.

**Trusted:** Lean's kernel and Mathlib; the Lean definitions of the step, the class and the two properties (what connects
them to PyClaw's code is in `../EXACT_LIMIT.md`); that `limit_tool.py` reads Lean's output correctly. The search and the
certificates are not trusted: an error there can lose a proof or refuse a limiter wrongly, not prove a wrong limit.

CI has no Lean. `tests/test_order2_limit_tool.py` runs the search again, writes the Lean files again and compares them with
the ones Lean accepted, byte by byte.

## Input

`{"name": [piece, ...], ...}`, a piece being

    {"from": "0", "to": "1/2", "from_closed": false, "to_closed": true, "num": ["0", "2"], "den": ["1"]}

phi = num/den for r between `from` and `to`, coefficients as fraction strings, lowest degree first; `to` may be `"inf"`.
phi = 0 for r <= 0 is implied. phi may jump at a breakpoint.

## What is refused

`refused.json` has an example of most of these.

| kind | when |
|---|---|
| gap | some r > 0 is in no piece |
| overlap | some r is in two pieces, or a piece reaches below 0 or contradicts phi(0) = 0 |
| pole | a denominator is 0 somewhere on its piece, also where the numerator is 0 too and the quotient could be continued |
| out of class | phi < 0, phi > 2 or phi > 2r somewhere, or phi is unbounded next to an open end; a point is given |
| unsupported | not the format above: other keys, coefficients that are not fractions, an empty piece |

A limiter that is not 0 for some r < 0, such as van Albada's formula on the whole line, cannot be written in this format.
There is no bound on degrees or on the number of pieces, but large ones may take long; after 600 s (`--seconds`) Lean is
stopped, and the answer is FOUND, NOT PROVED.

## Held-out list

A list of limiters in this format was frozen before the tool was written, with limits computed separately. sha256 of the
file: `b013283f441a4c18e103021018cd1ef2842f72c5ce70ed63b31ff69b7a14d61c`. The author of the tool, an AI session on our team,
was given the hash and not the list. The tool has not been run on it here.
