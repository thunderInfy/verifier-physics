# Limiter in, exact step limit and Lean proof out

One step of PyClaw classic, order 2, on Burgers' equation, periodic cells, exact arithmetic, as in
[../EXACT_LIMIT.md](../EXACT_LIMIT.md). For each limiter phi of a class the step keeps the range of the data exactly for
`lam <= C*`, and `C*` depends on phi alone. So far each `C*` was derived by hand. This tool takes phi as a piecewise
rational function, finds `C*` exactly, writes a Lean file with the proof and runs Lean on it.

    python limit_tool.py examples.json --out examples        # needs Lean and a built Mathlib
    python limit_tool.py examples.json --out DIR --no-lean   # the search and the Lean files only
    python mutants.py                                        # are wrong limits and weaker theorems rejected?

`--packages` and `--build` say where the compiled Mathlib is and where to put our own compiled files; `--summary FILE`
writes a short record without the Lean files.

## Results on the examples

| limiter | C* | supremum of the loss | total variation | status | Lean, s |
|---|---|---|---|---|---|
| minmod | 7/8 | limit r -> 0+, not attained | same limit | PROVED | 5.6 |
| van Leer | 3/4 | limit r -> 0+, not attained | same limit | PROVED | 4.8 |
| van Albada, 0 for r <= 0 | 7/8 | limit r -> 0+, not attained | same limit | PROVED | 4.9 |
| min(r + 8r^2, 2r, 2) | 31/40 | at the breakpoint 1/8 | same limit | PROVED | 7.5 |
| min(r^2, 1) | 47/48 | at the breakpoint 1 | kept up to 7/8, open between | PROVED | 6.0 |
| superbee | 3/4 | limit r -> 0+, not attained | same limit | PROVED | 8.8 |
| ospre | 13/16 | limit r -> 0+, not attained | same limit | PROVED | 4.9 |
| rational peak | 44/45 | inside a piece, at 1/2 | kept up to 7/8, open between | PROVED | 4.7 |
| irrational above 7/8 | 0.9758833411... | inside a piece, at an irrational r in (3229/4240, 3657/4802) | kept up to 7/8, open between | PROVED | 6.7 |
| irrational below 7/8 | 0.8465765951... | inside a piece, at an irrational r in (677/1273, 794/1493) | same limit | PROVED | 9.1 |
| jump, not attained | 8/9 | limit at 1/2 from the left, not attained | kept up to 7/8, open between | PROVED | 6.5 |
| no loss | 1 | no loss anywhere | kept up to 7/8, open between | PROVED | 5.3 |

`examples.json` has the definitions. The first five limits were known, by hand and in Lean, before the tool was written;
the tool does not use them. "kept up to 7/8, open between" is what the tool reports when C* > 7/8. The range between is no
longer open, see "What is proved". The two irrational limits are

- irrational above 7/8: the root of 256 C^3 - 352 C^2 - 1381 C + 1445 in (40/41, 41/42), about 0.9758833411
- irrational below 7/8: the root of 18579456 C^7 - 60650496 C^6 - 72323680 C^5 + 621041041 C^4 - 1207435696 C^3 + 1152432746 C^2 - 566915736 C + 115581501 in (11/13, 72/85), about 0.8465765951

"Lean, s" is one run on a VM shared with other jobs. `examples/results.json` has the statuses, limits, axioms, times and
file hashes.

`extra.json` has 21 further limiters: 14 random ones with one or several pieces, chosen so that every kind of supremum
occurs, and 7 made to be awkward (phi = 0 everywhere, a single point as a piece, a rational limit reached at an irrational
r, and so on). They were tried while the tool was built, so they are not unseen. The final tool was run on them once.
PROVED: 21 of 21. The longest Lean run on one file took 9.9 s. `extra_results.json` has the status, limit, Lean time
and hash of the Lean file for each; the Lean files themselves are not kept here.

## The three answers

- **PROVED**: Lean accepted the file (exit code 0, no error, no `sorry`), each theorem listed in the file uses only the
  axioms `propext`, `Classical.choice` and `Quot.sound`, and the check below agreed: `phi` has the values of the
  input, and the theorems on the range and on the total variation say what the report claims. The check writes these
  statements itself, from the limit in the report, and Lean has to accept the generated theorems as their proofs.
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
  `lam > C*` there are six cells on which it grows). The report calls the range between 7/8 and `C*` open.
  That is out of date: what the tool proves is true but weaker than `full_tv_iff_all` in
  [exact-limit-lean](../exact-limit-lean/RESULTS.md), by which the total variation never grows exactly for `lam <= C*`. The
  tool is unchanged.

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
   piece than two different quotients of these degrees can share.
   The theorems are also written again, in full, from the limit and the field in the report, and Lean must accept the
   generated theorems as their proofs: the range theorem; for the total variation the equivalence if `C* <= 7/8`,
   otherwise both "kept for every `lam <= 7/8`" and "fails on six cells for every `lam > C*`"; and for an irrational limit
   that exactly one such number exists. The limit in the report decides the case, not the generator. `phi_inClass` is
   not written again; the report does not claim it.
5. **Wrong limits and weaker theorems** (`mutants.py`, `mutants.json`). For six limiters the file is written again with
   `C* + 1/1000` and `C* - 1/1000`, with new certificates where they exist. Lean rejected all 12 files. In 11 more files
   one theorem is replaced by a true but weaker one of the same name. Lean accepted each of these files alone, and each
   ended as FOUND, NOT PROVED because Lean did not accept that theorem as a proof of the statement in the check. The
   unchanged file for minmod, run in the same way, was PROVED.

   | weaker theorem | limiter | theorem replaced | Lean on the file alone | outcome |
   |---|---|---|---|---|
   | kept only up to 3/4 | min(r^2, 1) | `phi_tv_kept` | accepted | FOUND, NOT PROVED |
   | fails only above C* + 1/1000 | min(r^2, 1) | `phi_tv_fails` | accepted | FOUND, NOT PROVED |
   | fails, with no bound on the data | min(r^2, 1) | `phi_tv_fails` | accepted | FOUND, NOT PROVED |
   | kept only without the entropy fix | min(r^2, 1) | `phi_tv_kept` | accepted | FOUND, NOT PROVED |
   | iff, only that it is kept | minmod | `phi_tv_iff` | accepted | FOUND, NOT PROVED |
   | iff, only that it fails above | minmod | `phi_tv_iff` | accepted | FOUND, NOT PROVED |
   | iff, only over the rational numbers | minmod | `phi_tv_iff` | accepted | FOUND, NOT PROVED |
   | irrational, kept only up to 3/4 | irrational above 7/8 | `phi_tv_kept` | accepted | FOUND, NOT PROVED |
   | irrational, fails only above C* + 1/1000 | irrational above 7/8 | `phi_tv_fails` | accepted | FOUND, NOT PROVED |
   | irrational, iff, only that it is kept | irrational below 7/8 | `phi_tv_iff` | accepted | FOUND, NOT PROVED |
   | irrational, only that a limit exists | irrational below 7/8 | `limit_exists_unique` | accepted | FOUND, NOT PROVED |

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

Two readers on our team each wrote a list of limiters in this format, with the answers they expected, before the tool was
run on it. The authors of the tool were given the hashes of the lists and not the lists. Readers and authors are AI
sessions. The tool was then frozen, and each list was run once, with Lean, on 27 December 2026. The files are in
`heldout/`:

| file | sha256 |
|---|---|
| `list_a.json` | `b013283f441a4c18e103021018cd1ef2842f72c5ce70ed63b31ff69b7a14d61c` |
| `list_a_expected.txt` | `5e6ea9cefbfead21c3e121e342e53a0ea8908851f49a038b0cbd8c287757b6d5` |
| `list_b.json` | `93790dde92bd997e895da4232b9c4c3639aa8706e4e4aef3ff14e7178ac7cb30` |
| `list_b_expected.json` | `89b7ed94684d12b436b05c4e563ae03b4b9388fb30dafe5f5820a4633757fea8` |

`list_a_results.json` and `list_b_results.json` are the short records of the two runs. They contain the sha256 of the
Python files of the tool and of the Lean files it uses, and these are the files in this repository now.

**What counts as unseen.** An entry is seen if it has the same function or the same limit as any case the authors of the
tool ran: `examples.json`, `refused.json`, `extra.json`. Each reader marked their list by this rule before the run, so by
the expected limits. The authors also ran random limiters through the search alone. Those runs were not recorded, and the
marks do not cover them.

**Unseen: 10 of 10 as expected**, 4 limits, all PROVED, and 6 refusals.

- Limits: `cubic_bump` and `late_rise` (list a), `touches_two` and `very_steep` (list b).
- Refusals: `REFUSE_steep3`, `REFUSE_hquick` and `REFUSE_gap` (list a), `just_above_two`, `just_negative` and
  `slope_above_two` (list b).

No function or limit is in both unseen sets. So the held-out evidence rests on 4 limits. The refusals are weak evidence:
the functions are new, but every kind of refusal had been tried before.

**Seen: 18 of 19 as expected.** This is a regression check, not held-out evidence.

**The one disagreement** is `no_loss` in list a, phi = r^2/(1 + r). We expected the limit 1, and the tool refused it. The
tool is right: phi(5) = 25/6 > 2, so phi is not in the class. The script behind the expected answers computed only the loss
and never checked phi <= 2. The frozen answer is left as it was. This entry counts as seen only because of the expected
limit 1, which other cases have; the function itself had not been tried. Counted by function alone, a count made after the
results, 23 of the 29 functions are in none of `examples.json`, `refused.json` and `extra.json`, and 22 of these 23 came out as
expected (16 limits PROVED, 6 refusals; the miss is `no_loss`). `square_bump` and `smooth_square` are the same function, with
limit 0.9758833411..., so this is 21 of 22 distinct functions, and several of them share a limit such as 3/4 or 13/16 with a
case the author had run, which is why the rule fixed in advance does not count them as unseen.

| list | name | seen or unseen | expected | result | status |
|---|---|---|---|---|---|
| a | `REFUSE_gap` | unseen | refused | gap | REFUSED |
| a | `REFUSE_hquick` | unseen | refused | out of class | REFUSED |
| a | `REFUSE_steep3` | unseen | refused | out of class | REFUSED |
| a | `cubic_bump` | unseen | 0.9772984605... | 0.9772984605... | PROVED |
| a | `late_rise` | unseen | 31/32 | 31/32 | PROVED |
| b | `just_above_two` | unseen | refused | out of class | REFUSED |
| b | `just_negative` | unseen | refused | out of class | REFUSED |
| b | `slope_above_two` | unseen | refused | out of class | REFUSED |
| b | `touches_two` | unseen | 1175/1344 | 1175/1344 | PROVED |
| b | `very_steep` | unseen | 3000007/4000008 | 3000007/4000008 | PROVED |
| a | `REFUSE_pole` | seen | refused | pole | REFUSED |
| a | `albada2` | seen | 3/4 | 3/4 | PROVED |
| a | `jump_closed` | seen | 13/16 | 13/16 | PROVED |
| a | `jump_open` | seen | 13/16 | 13/16 | PROVED |
| a | `koren` | seen | 3/4 | 3/4 | PROVED |
| a | `mc` | seen | 3/4 | 3/4 | PROVED |
| a | `no_loss` | seen | 1 | out of class | REFUSED |
| a | `ospre` | seen | 13/16 | 13/16 | PROVED |
| a | `square_bump` | seen | 0.9758833411... | 0.9758833411... | PROVED |
| a | `superbee` | seen | 3/4 | 3/4 | PROVED |
| a | `sweby32` | seen | 13/16 | 13/16 | PROVED |
| a | `umist` | seen | 3/4 | 3/4 | PROVED |
| b | `equal_to_2q` | seen | 1 | 1 | PROVED |
| b | `missing_point` | seen | refused | gap | REFUSED |
| b | `open_jump` | seen | 13/16 | 13/16 | PROVED |
| b | `smooth_square` | seen | 0.9758833411... | 0.9758833411... | PROVED |
| b | `spike_at_one` | seen | 5/6 | 5/6 | PROVED |
| b | `tie_with_zero` | seen | 7/8 | 7/8 | PROVED |
| b | `zero` | seen | 1 | 1 | PROVED |

Irrational limits are cut after ten digits here. The expected files have more digits, and the results files have the
polynomial and the interval. `tests/test_order2_limit_tool.py` compares those.
