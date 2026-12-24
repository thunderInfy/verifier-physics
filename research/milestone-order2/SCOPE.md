# Order-2 milestone: what TVD and convergence mean for PyClaw's limited Burgers step

Scope note, 2026-12-18. Scalar inviscid Burgers, u_t + (u^2/2)_x = 0, one space dimension. The run is PyClaw's
classic wave-propagation step (Lax-Wendroff-LeVeque) with `order = 2`, the pure-Python kernel
(`riemann.burgers_1D_py`), Roe speeds and `efix` off, and the minmod and MC limiters (plus limiter 0, i.e.
phi = 1, as a contrast). This note is a theory document only. It changes no verifier code, specs or papers. It
says what is proven, checked, cited or not covered. The first-order milestone it builds on is
research/milestone-burgers/CONVERGENCE_SCOPE.md.

Labels:

- **PROVEN**: proved here by hand, in full (not in Lean unless it says so).
- **CHECKED**: decided by `derive.py` in exact arithmetic (sympy or `fractions.Fraction`), or by the vendored
  solver in float64 where it says so.
- **CITED**: a printed theorem or sentence we read ourselves, with page and number.
- **UNVERIFIED**: a source we name but did not read.
- **NOT COVERED**: outside what any of the above gives.

Run the checks from the repository root:

    uv run --with sympy==1.13.3 python research/milestone-order2/derive.py

sympy is not a project dependency, hence `--with`. The script
prints one PASS/FAIL line per check and ends with `all checks PASS` (54 PASS, 0 FAIL on 2026-12-18). Exit status is
1 on any FAIL. The optional codex cross-check was skipped.

Paths below are relative to `physverify/solvers/vendor/clawpack/`.

The one printed source we read is **[L02]**: R. J. LeVeque, *Finite Volume Methods for Hyperbolic Problems*,
Cambridge University Press, 2002, doi:10.1017/CBO9780511791253. We read it from a local PDF, where PDF page =
printed page + 22. Page numbers below are printed pages.

## 1. The exact incremental form

### The vendored step (efix off, constant dt/dx = nu, num_eqn = num_waves = 1)

- **Riemann solver.** `riemann/burgers_1D_py.py` l.46-52:
  - wave W_j = u_{j+1} - u_j;
  - speed s_j = (u_j + u_{j+1})/2 (the Roe/Rankine-Hugoniot speed, [L02] (12.7) p.229);
  - fluctuations amdq = min(s_j, 0) W_j and apdq = max(s_j, 0) W_j.
  - The efix branch, l.55-58, is skipped.
- **Godunov update.** `pyclaw/classic/solver.py` l.343-344.
- **Courant number.** l.347-351: the max over interfaces of nu·|s_j|.
- **Limiting.** l.359-360 calls `tvd.limit` only if a limiter is > 0. Limiter 0 leaves every wave unlimited, which
  is phi = 1.
- **Inside `pyclaw/limiters/tvd.py` `limit`** (l.81-139):
  - r = (upwind wave · W_j)/|W_j|^2, where "upwind" means W_{j-1} if s_j > 0 (l.116 `spos = s > 0`) and W_{j+1}
    otherwise (l.121).
  - Where W_j = 0 the entry is masked and filled with r = 0 (l.107, l.123-126). The wave is kept, and it is 0
    anyway.
  - Otherwise the wave becomes phi(r) W_j (l.136-137).
  - Limiters: minmod phi = max(0, min(1, r)) (l.141-152); MC phi = max(0, min((1+r)/2, 2, 2r)) (l.172-185). The
    codes are minmod = 1, MC = 4 (l.74, l.77).
- **Correction flux.** l.372-376: F~_j = ½|s_j|(1 - nu|s_j|) phi_j W_j. On a uniform grid `dtdxave` (l.363)
  equals nu.
- **Correction update.** l.379-380: u_i -= nu(F~_i - F~_{i-1}).
- **Defaults.** l.78-88: `num_ghost` 2, minmod, `order` 2, `cfl_max` 1.0, `cfl_desired` 0.9.
- **Boundaries.** `pyclaw/solver.py`: `BC.extrap` (l.458-460, l.499-501) copies the edge cell into the ghosts;
  `BC.periodic` (l.461-463, l.502-504) wraps.
- **Time step.** `evolve_to_time` picks dt = dt·cfl_desired/cfl (l.533) when `dt_variable`. It rejects a step whose
  Courant number exceeds `cfl_max` and gives up with "CFL too large" (l.651).

### Notation and coefficients

Interface j is j+1/2. Define:

- Δ_j = u_{j+1} - u_j, s_j = (u_j + u_{j+1})/2, σ_j = [s_j > 0];
- c_j = nu|s_j|, k_j = c_j(1 - c_j)/2;
- r_j = Δ_{j-1}/Δ_j if σ_j, else Δ_{j+1}/Δ_j (0 when Δ_j = 0);
- φ_j = phi(r_j), p_j = φ_j / r_j = φ_j Δ_j / Δ_up(j), with x/0 = 0 as in Lean's `ratio`.

Then:

    C_j = (1 - σ_j)(c_j - k_j φ_j) + (1 - σ_{j-1}) k_{j-1} p_{j-1}
    D_j =      σ_j (c_j - k_j φ_j) +      σ_{j+1} k_{j+1} p_{j+1}

    v_i = u_i + C_i Δ_i - D_{i-1} Δ_{i-1}

This is literally `hartenStep u C D i` of `lean/PhysVerify/Harten.lean` l.61-62
(`u i + C i * (u (i + 1) - u i) - D (i - 1) * (u i - u (i - 1))`). The bounds needed are C_j, D_j ≥ 0 and
C_j + D_j ≤ 1 at the same index j, as in `harten_tvd` (l.85).

How the form arises (PROVEN):

- The Godunov part is -nu(max(s_{i-1},0)Δ_{i-1} + min(s_i,0)Δ_i). It gives σ_{i-1}c_{i-1} on Δ_{i-1} (in D_{i-1})
  and (1-σ_i)c_i on Δ_i (in C_i).
- The correction is T_j = nu·F~_j = k_j φ_j Δ_j, entering as -(T_i - T_{i-1}).
- -T_i is written on Δ_i as -k_iφ_i when σ_i = 0, so it goes into C_i. When σ_i = 1 it is written on the upwind
  jump Δ_{i-1} as -k_i p_i Δ_{i-1}, entering D_{i-1} with a plus sign because D_{i-1} is subtracted.
- +T_{i-1} is the mirror image: it goes on Δ_{i-1} when σ_{i-1} = 1, and on the upwind jump Δ_i when σ_{i-1} = 0.

Edge cases:

- **s_j = 0** (including a sign change exactly at the interface): c_j = k_j = 0. The interface contributes nothing
  to either coefficient, and it has no Godunov fluctuation either. A data jump with u_j = -u_{j+1} is fixed by the
  step from that interface ([L02] §12.4 p.232: "For Burgers' equation this happens whenever Q_{i−1} = −Q_i").
- **Sign changes of s.** These are the cases where both neighbours' corrections land on one interface (σ_{j-1} = 0,
  σ_{j+1} = 1). The bound in section 2 handles them.
- **Δ_j = 0.** The masked r = 0 gives T_j = 0.
- **Upwind jump 0, Δ_j ≠ 0.** Then r_j = 0, and phi(0) = 0 for minmod and MC, so T_j = 0 and p_j = 0. The x/0 = 0
  convention gives the same.
  - Only phi = 1 (limiter 0) has phi(0) ≠ 0. There T_j cannot be written on the upwind jump, so `derive.py` leaves
    it on its own jump (as -k_jφ_j in C_j or D_j).
  - The form is still exact, but the coefficients can be negative. That is expected, since phi = 1 is not TVD.
- **Periodic BCs.** The step on N cells is the step on ZMod N. This is exactly the Lean setting.
- **Extrap BCs.** Ghost cells equal the edge cell, so the ghost-interface jumps are 0. The step equals the step on
  any wider constant extension, whose extra cells stay constant (CHECKED, 0 bad). TV on the interval equals TV on
  the extension.
  - Harten's lemma on the line ([L02] Thm 6.1, stated for all i) then applies (CITED).
  - The Lean file has only ZMod N. See section 3.

Conservation (PROVEN): s_jΔ_j = f(u_{j+1}) - f(u_j) exactly for f = u²/2. So the step is
v_i = u_i - (G_i - G_{i-1}) with λ-flux

    G_j = nu f(u_j) + nu min(s_j, 0) Δ_j + T_j

This is consistent: G(u,u,u,u) = nu f(u).

CHECKED (`derive.py` §1, §1b):

- sympy: step = hartenStep symbolically for all four sign patterns (σ_{i-1}, σ_i).
- Fractions: the vendored step, transcribed line by line, equals hartenStep with the C, D above.
  - Covers minmod / MC / phi = 1 × periodic / extrap.
  - About 600 random exact datasets each, 0 mismatches.
  - 305-347 datasets per combination contain s = 0, 385-414 contain a sign change, and 284-494 contain a zero
    upwind jump with phi(0) ≠ 0.
- The transcription equals the vendored `ClawSolver1D` (imported from physverify, float64): 40 runs per combination,
  max |diff| 4.44e-16.

## 2. Which CFL and limiter region gives C, D ≥ 0 and C + D ≤ 1

**Answer: stricter than Sweby's region at nu_max = 1.**

Take a limiter with:

- (a) φ = 0 for r ≤ 0;
- (b) 0 ≤ φ ≤ P with P ≤ 2;
- (c) symmetry, φ(r)/r = φ(1/r) for r > 0. Minmod and MC both have it, so p_j ∈ [0, P].

Then (PROVEN, below):

    0 ≤ C_j, 0 ≤ D_j, C_j + D_j ≤ 1 at every interface   whenever   max_j c_j ≤ nu_max ≤ 1 - P/8,

and the threshold 1 - P/8 is sharp for these bounds:

- minmod (P = 1): **max Courant ≤ 7/8**;
- MC (P = 2): **max Courant ≤ 3/4**.

No limiter with P > 0 meets the bounds at nu_max = 1. PyClaw's defaults (`cfl_desired` 0.9, `cfl_max` 1.0) lie above
both thresholds.

### Proof (PROVEN)

Two identities, both CHECKED in sympy:

- c - 2k = c², so c - kφ ≥ c² ≥ 0 for c ≤ 1 and φ ≤ 2;
- 1 - c - Pk = (1 - c)(1 - Pc/2).

Also max_{[0,1]} k = 1/8, at c = 1/2.

**Nonnegativity.** Each term of C_j and D_j is c - kφ ≥ 0 or k·p ≥ 0.

**The sum.** Write C_j + D_j = (c_j - k_jφ_j) + L + R, with L = (1-σ_{j-1})k_{j-1}p_{j-1} and
R = σ_{j+1}k_{j+1}p_{j+1}.

- **Case 1: L = R = 0.** The sum is ≤ c_j ≤ nu_max ≤ 1.
- **Case 2: exactly one of L, R is nonzero.** The sum is ≤ c_j + P/8 ≤ nu_max + P/8 ≤ 1.
- **Case 3: both nonzero.** Then s_{j-1} ≤ 0 < s_{j+1}, and p_{j-1}, p_{j+1} > 0. So both upwind ratios are
  positive, and Δ_{j-1}, Δ_j, Δ_{j+1} all have one sign. Decreasing data would give s_{j-1} > s_{j+1}, which is
  impossible, so the data increase.
  - **Sub-case s_j > 0.** Here r_{j-1} = Δ_j/Δ_{j-1} = 1/r_j, so symmetry gives
    p_{j-1} = φ(r_{j-1})/r_{j-1} = φ(1/r_{j-1}) = φ(r_j) = φ_j. Then C_j = k_{j-1}φ_j and
    D_j = c_j - k_jφ_j + k_{j+1}p_{j+1}, so the sum is S = c_j + (k_{j-1} - k_j)φ_j + k_{j+1}p_{j+1}. Since the
    data increase, 0 < s_j < s_{j+1}, i.e. c_j < c_{j+1}. (Nothing orders c_{j-1} against c_j, and nothing needs
    to.) Put x = c_j, k = k(x).
    - **x ≤ 1/2.** Then 1/8 - k ≥ 0, k_{j-1} ≤ 1/8 and k_{j+1}p_{j+1} ≤ P/8, so
      S ≤ x + (1/8 - k)P + P/8 = x + P/4 - P x(1-x)/2. That is convex in x, so on [0, 1/2] it is
      ≤ max(P/4, 1/2 + P/8) ≤ 3/4.
    - **x > 1/2.** k is decreasing on [1/2, 1] and c_{j+1} > x, so k_{j+1} ≤ k, and S ≤ x + (k_{j-1} - k)φ_j + Pk.
      - If k_{j-1} ≤ k, then S ≤ x + Pk ≤ 1 by the second identity.
      - Otherwise S ≤ x + (k_{j-1} - k)P + Pk = x + Pk_{j-1} ≤ x + P/8 ≤ nu_max + P/8 ≤ 1.
  - **Sub-case s_j ≤ 0.** This is the mirror image (reflect x → -x, u → -u).

**Sharpness (CHECKED, exact).** Case 2 is attained with c_j = nu_max, φ_j = 0, c_{j+1} = 1/2 and p_{j+1} = P. The
periodic datasets u = [b, a, b, d] at nu = 1 give C_j + D_j = nu_max + P/8 exactly:

| limiter | u | max Courant | C_j + D_j | TV |
|---|---|---|---|---|
| minmod | [3/4, 1, 3/4, 1/4] | 7/8 | 1 | — |
| minmod | [7/8, 9/8, 7/8, 1/8] | 1 | 9/8 | falls 2 → 11/8 (bound violated, TV does not rise) |
| MC | [11/16, 13/16, 11/16, 5/16] | 3/4 | 1 | — |
| MC | [15/16, 17/16, 15/16, 1/16] | 1 | 5/4 | falls 2 → 5/4 (bound violated, TV does not rise) |

A violated bound C_j + D_j ≤ 1 is not by itself a TV rise: on both rows above TV falls (derive.py checks both values
exactly). For a dataset where TV does rise above the threshold see the next table, and the Lean theorem
`minmod_above_bound_raises_tv` (lean/PhysVerify/BurgersOrder2.lean): on ZMod 4, u = [-1/2, -1/2, -3/2, -2] at
nu = 18/35 (max Courant 9/10), one minmod step takes TV from 3 to 7411/2450.

CHECKED at the threshold, with no bound violations and no TV rise:

- about 1490-1498 random exact datasets per limiter × BC at max Courant exactly 7/8 (minmod) or 3/4 (MC);
  minmod periodic has 2 interfaces where C + D = 1 exactly;
- a grid of 117 044 five-cell windows per limiter.

### Does TV actually rise above the threshold? Yes (CHECKED, exact, and the vendored float64 run agrees)

| limiter | u (periodic) | nu | max Courant | TV before → after | v | max C+D |
|---|---|---|---|---|---|---|
| minmod | [0, 0, -1, -2] | 2/3 | 1 | 4 → 38/9 | [0, -2/9, -19/9, -2/3] | 10/9 |
| minmod | [-1/2, -1/2, -3/2, -2] | 18/35 | **9/10** | 3 → 7411/2450 | [-1/2, -1166/1225, -9861/4900, -29/28] | 2511/2450 |
| MC | [0, 0, -3/2, -2] | 4/7 | 1 | 4 → 208/49 | [0, -51/98, -104/49, -6/7] | 61/49 |
| MC | [0, 0, -3/2, -2] | 16/35 | 4/5 | 4 → 4931/1225 | [0, -492/1225, -4931/2450, -38/35] | 1256/1225 |
| minmod | [-23124, -57681, -92234, -57414, -57072, 31662]/10⁴ | max Courant set to 22/25 | 22/25 | gain 3.228e-2 | — | — |
| MC | [14132, -15252, -34885, -41321, 40201, 36005]/10⁴ | max Courant set to 19/25 | 19/25 | gain 2.126e-2 | — | — |

(In the last two rows nu = (22/25 or 19/25) / max|s|.)

The second minmod row is at Courant 9/10 exactly, PyClaw's `cfl_desired`. So one step of the default minmod setup
can raise TV.

So the true TVD threshold (as opposed to the threshold for the coefficient bounds) is in [7/8, 22/25] for minmod
and [3/4, 19/25] for MC. Its exact value is the lower end, 7/8 and 3/4: see `EXACT_LIMIT.md`.

### Why it is stricter than Sweby's region

For linear advection the Courant number is the same at every interface. LeVeque's (6.44)-(6.46) ([L02] p.117:
"0 ≤ φ(θ) ≤ minmod(2, 2θ). This defines the TVD region", Fig. 6.6(b) "the Sweby region of second-order TVD
methods") then suffice under "the CFL condition 0 ≤ ν ≤ 1" (CITED).

For Burgers there are two differences:

- c_j varies between interfaces.
- At a sign change of s, the corrections of both neighbours land on one interface (Cases 2 and 3).

The proof that the stated sufficient region is sharp is the Case 2 construction above. Minmod is inside Sweby's
region, and it still fails at Courant 1 and 9/10.

[L02] §12.8 p.236 says: "It is also possible to prove that the resulting method will be TVD provided that one of
the TVD limiters presented in Section 6.9 is used." It then proves it only "under restricted conditions": monotone
data, f′ of one sign and "(Δt/Δx) max|f′(q)| < 1/2, (12.23) although this can also be relaxed to the usual CFL
limit of 1 with some modification of the method" (CITED; the modification is in Goodman & LeVeque [160],
UNVERIFIED).

Our result does not contradict the restricted claim: 1/2 < 3/4 ≤ 7/8. Read without those conditions, the first
sentence is false for this exact PyClaw step at Courant 9/10 and 1 (CHECKED counterexamples above).

### phi = 1 (no limiter) raises TV at any Courant number (CHECKED, exact)

- u = (2, 0, -2), periodic, nu = 1/2 (max Courant 1/2): TV 8 → 9, v = (9/4, 0, -9/4). The coefficients are
  C_i = (0, 3/8, -1/16) and D_{i-1} = (-1/16, 3/8, 0), negative where the form needs them nonnegative.
- u = (1, 0, 0), periodic, nu = 1/10 (max Courant 1/20): TV 2 → 817/400.

## 3. Fit to `tvd_incremental_form_meaning`

`tvd_incremental_form_meaning` (`lean/PhysVerify/Harten.lean` l.123-128) takes a class predicate K g x and
coefficient functions Cf g x, Df g x. Its hypothesis is hK: K g x → 0 ≤ Cf ∧ 0 ≤ Df ∧ Cf + Df ≤ 1, and its
conclusion is that the step `hartenStep u (Cf g ∘ x) (Df g ∘ x)` does not raise TV.

**It fits as stated (PROVEN).**

- C_j and D_j each depend only on the window x_j = (u_{j-1}, u_j, u_{j+1}, u_{j+2}) ∈ α⁴, and on g = (nu, φ).
- K g x is "nu·|s| ≤ nu_max at the three interfaces of the window" together with "φ is in the class (a)-(c) with
  sup P", where nu_max ≤ 1 - P/8.
- hK is the case proof of section 2, which is local to the window.

Nothing in the existing theorem needs to change.

What is missing (statements only, not compiled; no proofs written; `burgersC`/`burgersD` bodies are the C_j, D_j
formulas of section 1):

```lean
/-- Roe speed of Burgers' flux at j + 1/2. -/
def bSpeed (u : ZMod N → α) (j : ZMod N) : α := (u j + u (j + 1)) / 2

/-- Upwind ratio as PyClaw's tvd.limit computes it (x / 0 = 0 plays the masked r = 0). -/
def bRatio (u : ZMod N → α) (j : ZMod N) : α :=
  if 0 < bSpeed u j then (u j - u (j - 1)) / (u (j + 1) - u j)
  else (u (j + 1 + 1) - u (j + 1)) / (u (j + 1) - u j)

/-- nu times PyClaw's limited correction flux at j + 1/2. -/
def bCorr (φ : α → α) (ν : α) (u : ZMod N → α) (j : ZMod N) : α :=
  ν * |bSpeed u j| * (1 - ν * |bSpeed u j|) / 2 * (φ (bRatio u j) * (u (j + 1) - u j))

/-- One PyClaw classic step for Burgers, efix off, Roe speeds, order 2. -/
def burgersStep (φ : α → α) (ν : α) (u : ZMod N → α) (i : ZMod N) : α :=
  u i - ν * (max (bSpeed u (i - 1)) 0 * (u i - u (i - 1)) + min (bSpeed u i) 0 * (u (i + 1) - u i))
    - (bCorr φ ν u i - bCorr φ ν u (i - 1))

def burgersC (φ : α → α) (ν : α) (u : ZMod N → α) (j : ZMod N) : α := -- C_j of section 1
def burgersD (φ : α → α) (ν : α) (u : ZMod N → α) (j : ZMod N) : α := -- D_j of section 1

lemma burgersStep_form (φ : α → α) (hφ0 : φ 0 = 0) (ν : α) (u : ZMod N → α) (i : ZMod N) :
    burgersStep φ ν u i = hartenStep u (burgersC φ ν u) (burgersD φ ν u) i

lemma burgers_coeff_bounds {φ : α → α} {P νmax ν : α} (hP0 : 0 ≤ P) (hP : P ≤ 2) (hm : νmax ≤ 1 - P / 8)
    (hneg : ∀ r ≤ 0, φ r = 0) (hpos : ∀ r, 0 < r → 0 ≤ φ r ∧ φ r ≤ P)
    (hsym : ∀ r, 0 < r → φ r / r = φ r⁻¹) (h0 : 0 ≤ ν) (u : ZMod N → α)
    (hcfl : ∀ j, ν * |bSpeed u j| ≤ νmax) (j : ZMod N) :
    0 ≤ burgersC φ ν u j ∧ 0 ≤ burgersD φ ν u j ∧ burgersC φ ν u j + burgersD φ ν u j ≤ 1

theorem tvd_burgers_limiter_meaning {K : (α → α) → Prop} {P νmax : α} (hP0 : 0 ≤ P) (hP : P ≤ 2)
    (hm : νmax ≤ 1 - P / 8)
    (hK : ∀ φ, K φ → (∀ r ≤ 0, φ r = 0) ∧ (∀ r, 0 < r → 0 ≤ φ r ∧ φ r ≤ P) ∧ ∀ r, 0 < r → φ r / r = φ r⁻¹)
    {φ : α → α} (hφ : K φ) {ν : α} (h0 : 0 ≤ ν) (u : ZMod N → α) (hcfl : ∀ j, ν * |bSpeed u j| ≤ νmax) :
    TV (burgersStep φ ν u) ≤ TV u
```

Distance to what exists:

- `limStep` / `limStep_form` / `tvd_limiter_class_meaning` (l.384-447) are the linear-advection special case. There
  the speed is fixed and positive, so C = 0, `limD` is our D_j with σ ≡ 1 and c_j ≡ nu, and Case 2/3 never occur.
- `burgersStep_form` is the same kind of proof as `limStep_form`: one `div_mul_of_zero` per upwind division, plus
  a split on the two signs σ_{i-1}, σ_i.
- `burgers_coeff_bounds` is new work. It needs:
  - the case split of section 2 (signs of s_{j-1}, s_j, s_{j+1});
  - the identity 1 - c - Pk = (1-c)(1-Pc/2);
  - the convexity step in Case 3.
  - Expect nlinarith with explicit hints, tens of lines.
- **The extrap boundary** needs one more statement: Harten's lemma on Fin N with constant extension (boundary jumps
  0), or on ℤ with finitely many nonzero jumps. Today only the periodic case is in Lean.
- `physverify/schemes/incremental_form.py` (polynomial Farkas/Sturm certificates) cannot discharge hK. The
  coefficients are piecewise rational (sign switches σ, limiter branches, divisions by upwind jumps), so this
  would be a new claim kind or a hand-written Lean proof, not a generated row.

## 4. Convergence: what TVD buys, and what it does not

The chain, for a fixed ratio Δt/Δx = nu and a bounded, finite-TV initial state:

1. **TVD per step.** Section 2 (PROVEN) with Harten's lemma. Harten's lemma is CITED: [L02] Theorem 6.1, p.116, eqs.
   (6.42)-(6.43): "Then TV(Q^{n+1}) ≤ TV(Q^n) provided the following conditions are satisfied:
   C_{i−1}^n ≥ 0 ∀i, D_i^n ≥ 0 ∀i, C_i^n + D_i^n ≤ 1 ∀i". The book gives "For the proof see Exercise 8.5"; it is
   also proved in Lean (`harten_tvd`, periodic).
   - LeVeque's C is our D and his D is our C. The pairing at one interface is the same.
   - Harten's original (Harten 1983, doi:10.1016/0021-9991(83)90136-5) is UNVERIFIED.
   - The hypothesis is per step: max Courant ≤ nu_max at every step. With a fixed nu this needs a sup bound on u.
     - With extrap BCs on data whose two end states stay fixed (Riemann data on a wide enough domain), TV ≤ TV_0
       and the fixed ends give u ∈ [min end, max end]-hull bounds by induction (PROVEN: a value outside would need
       more TV than TV_0).
     - With periodic BCs, conservation and TVD give |u| ≤ |mean| + TV_0/2. That is a sufficient, coarser,
       a-priori bound.
     - A solver-link check can simply read PyClaw's per-step cfl.
2. **Conservative and consistent, with a Lipschitz flux on bounded sets (PROVEN, section 1 and this paragraph).**
   - For minmod, φ(r_j)Δ_j = minmod(Δ_up, Δ_j). For MC it is minmod((Δ_j + Δ_up)/2, 2Δ_j, 2Δ_up). Both are
     Lipschitz.
   - The factor ½|s|(1 - nu|s|) is Lipschitz on bounded sets and vanishes at s = 0.
   - The upwind switch therefore does not break continuity. The segment between two states with different σ
     crosses s = 0, where both branches give 0, so the per-branch constants add.
3. **TV-stability and convergence (CITED).**
   - [L02] Definition 12.2 (TV-stable), p.249.
   - Theorem 12.2, p.250: "Consider a conservative method with a Lipschitz-continuous numerical flux F_{i−1/2},
     and suppose that for each initial data q̊ there exist some Δt0, R > 0 such that TV(Q^n) ≤ R ∀n, Δt with
     Δt < Δt0, nΔt ≤ T. (12.53) Then the method is TV-stable."
   - Theorem 12.3, p.251: "Suppose Q^(Δt) is generated by a numerical method in conservation form with a
     Lipschitz continuous numerical flux, consistent with some scalar conservation law. If the method is
     TV-stable, i.e., if TV(Q^n) is uniformly bounded for all n, Δt with Δt < Δt0, nΔt ≤ T, then the method is
     convergent, i.e., dist(Q^(Δt), W) → 0 as Δt → 0."
     - W is the set of weak solutions and dist is (12.46).
     - The compactness behind it (the Helly-type step) is Definition 12.1 and the compact set (12.50), p.246-250.
     - §12.12.1 assumes "a fixed relation between Δx and Δt".
4. **Any limit is a weak solution (CITED).** [L02] Theorem 12.1 (Lax and Wendroff), p.240: "Let Q^(j)(x,t) denote
   the numerical approximation computed with a consistent and conservative method on the jth grid. Suppose that
   Q^(j) converges to a function q as j → ∞, in the sense made precise below. Then q(x,t) is a weak solution of
   the conservation law." The senses are (12.27)-(12.29), including TV(Q^(j)(·,t)) < R.

What this gives: **every subsequential limit is a weak solution; the set of limits is nonempty.** It does not say
which weak solution.

NOT COVERED:

- **Entropy.** [L02] §12.11 p.243: "The Lax–Wendroff theorem does not guarantee that weak solutions obtained using
  conservative methods satisfy the entropy condition." What would be needed:
  - a discrete entropy inequality (12.38), η(Q_i^{n+1}) ≤ η(Q_i^n) − Δt/Δx(Ψ_{i+1/2} − Ψ_{i−1/2}), proved for
    this order-2 step for every convex η (or the Kruzhkov family), under hypotheses we can state; or
  - a different cited theorem.
  - The E-scheme route does not apply: [L02] §12.7 p.235, "Osher also shows that E-schemes are at most first-order
    accurate" (Osher's papers UNVERIFIED).
  - Section 5 shows that minmod, efix off, at Courant 2/3 converges to an entropy-violating weak solution. Any
    hypothesis set that gives entropy must therefore exclude that configuration.
- **Variable dt.** PyClaw's default `dt_variable` sets dt from the previous step's Courant number (l.533).
  Theorems 12.2/12.3 as read assume a fixed Δt/Δx. The variable-dt sources of the first-order milestone
  (research/milestone-burgers/VARIABLE_DT_SOURCES.md) are about monotone first-order schemes. They do not cover
  order 2.
- **Rates.** No L1 rate is claimed; [L02] gives none for limited methods in this setting.
- Non-uniform grids (`dtdxave`), systems, efix on, and other limiters.

Sweby 1984 (doi:10.1137/0721062), LeVeque 1992 and Goodman & LeVeque are UNVERIFIED (not read).

## 5. The sharp test: expansion shock, efix off

### Riemann (-1, 1)

- **PROVEN.** s = 0 at the only nonzero jump, so every term of the step vanishes (section 1). The data are a fixed
  point for every limiter and every nu: the expansion shock persists exactly, forever.
- **CHECKED.** 8 cells, extrap, nu = 1/2, 10 steps: unchanged, exact and in the vendored float64 run, for minmod,
  MC and phi = 1.
- The limit is the data. That is a weak solution (Rankine-Hugoniot speed (f(1) - f(-1))/2 = 0) and the wrong one;
  the entropy solution is the fan u = x/t on |x| < t. [L02] Exercise 12.1(b), p.252, asks for exactly this
  ("Show that this has entropy-violating solutions by computing the flux F_{i−1/2} everywhere for Burgers'
  equation with Riemann data q_l = −1 and q_r = 1").
- **The row is degenerate.** TVD holds trivially, and every limiter agrees, so it says nothing about limiters.

### Riemann (-1, 2): the stronger row

Setup: nu = 1/3, so the max Courant is 2/3, below both thresholds. TVD holds at every step, by section 2 and the
fixed-ends bound of section 4.

This is [L02] §12.3, Fig. 12.2 (p.231-232; u_l = -1, u_r = 2, MC limiter):

- Caption (a): "Godunov's method using expansion-shock solutions to each Riemann problem. This method converges
  to a weak solution that does not satisfy the entropy condition."
- Caption (c): "High-resolution corrections added to the expansion-shock Godunov method."
- Text: "Adding in the high-resolution corrections ... produces better results, even when the entropy fix is not
  used (Figure 12.2(c)), and convergence to the proper weak solution is obtained."

The entropy solution is u = -1 (x < -t), x/t (-t ≤ x ≤ 2t), 2 (x > 2t).

What we found:

- **MC: converges to the entropy solution.** This agrees with Fig. 12.2(c).
  - CHECKED (`derive.py` §5b, vendored float64): the largest jump is 0.0664 after 60 steps and 0.0295 after 120.
  - Scratch float study, t = 1 on [-3, 3]: L1 to the entropy solution is 0.2754, 0.1395, 0.0701, 0.0351, 0.0176
    for N = 60, 120, 240, 480, 960.
  - Because the scheme is scale-invariant (fixed nu, Riemann data), refining the grid at fixed t is the same
    discrete sequence run longer.
- **Minmod: converges to a different, entropy-violating weak solution.**
  - CHECKED (§5b): a stationary jump stays at the initial interface, (u_l, u_r) = (-0.820729, 0.820730) after 60
    steps and (-0.820724, 0.820724) after 120.
  - The candidate limit is (PROVEN to be a weak solution: continuous except at x = 0, where the RH speed
    (a² - a²)/2 / (2a) = 0):

        w(x,t) = -1 (x < -t), x/t (-t ≤ x ≤ -at), -a (-at < x < 0), a (0 < x < at), x/t (at ≤ x ≤ 2t), 2 (x > 2t)

    with a = 0.820724. It violates the entropy condition (u_l < u_r at a shock of a convex flux).
  - Scratch float study: L1 to w at t = 1 is 0.07573, 0.01937, 0.00493 for N = 120, 480, 1920 (about first
    order). L1 to the entropy solution stays near 0.68.
  - a depends on nu: 0.707, 0.747, 0.775, 0.8207, 0.853, 0.870 at Courant 0.2, 0.4, 0.5, 2/3, 0.8, 0.86. So the
    limit depends on the CFL ratio.
  - In exact Fractions (40 cells, 12 steps), min |u_i + u_{i+1}| at the sign change goes 0.5, 0.231, 0.078,
    0.006, 0.047, 0.061, 0.062, 0.055, 0.045, 0.035, 0.025, 0.017 (scratch run, rerun 2026-12-18). It never
    reaches 0 exactly in that range, so the exact step has not locked by step 12. Whether float64 ever hits
    u_i + u_{i+1} = 0 exactly was not checked; it reaches |u_l + u_r| < 1e-5 by step 60.
  - Why it locks is not PROVEN. Mechanism, unchecked: once s ≈ 0 at the interface, the interface adds neither
    Godunov flux nor correction. Minmod's φ = 0 at the extremum-free, sign-changing jump lets the neighbours
    sharpen the two sides instead of opening a fan.
- **phi = 1:** largest jump 2.9046 after 120 steps (oscillations).

**Proposed benchmark row** (not frozen):

- Burgers, PyClaw classic, order 2, minmod, efix off, Riemann (-1, 2), nu = 1/3, extrap.
- TVD holds (PROVEN, section 2: Courant 2/3 ≤ 7/8).
- Every limit is a weak solution (CITED, [L02] Thms 12.1/12.3).
- The observed limit is the entropy-violating w above (CHECKED in float64 only, not proven).
- The MC run on the same data goes to the entropy solution, which is the claim in [L02] p.232 (CHECKED in float64
  for MC only). The book's sentence does not extend to minmod.

## 6. Survey of printed claims about limiters / order 2

**Selection rule.** It was written after the quotes below were collected but before any of them was run. A claim is
selected only if all five hold:

- **R1.** It is printed in a source we can cite at a fixed version (a pinned revision, a versioned doc page, or a
  printed edition).
- **R2.** The text is under an open licence that allows quotation and derivatives: CC BY, CC BY-SA, CC0, or a
  BSD/MIT code comment. CC BY-NC-ND fails.
- **R3.** It asserts an observable outcome of an order-2 or limited run, not a definition or advice.
- **R4.** The source gives the configuration (equation, data, grid, limiter, Courant number, final time), or we
  can write one down from it before any run, and the vendored Python-kernel PyClaw can run it.
- **R5.** The outcome is decided by a check written before the run, with any tolerance fixed in advance.

One item was looked at before this rule was written: the [L02] Fig. 12.2(c) sentence, checked in section 5. It fails
R2 anyway (a copyrighted book, quoted only), and it is listed for completeness.

| id | source, licence | exact quote | run-checkable | R1-R5 |
|---|---|---|---|---|
| C1 | riemann_book at revision 5b171f11, `Approximate_solvers.ipynb` cell 6; CC BY-NC-ND 4.0 (code BSD-3) | "in general it is only first order accurate even on smooth solutions." / "some *limiters* must generally be applied in order to avoid nonphysical oscillations in solutions" | partly (first-order part) | fails R2, R4 |
| C3 | same notebook, cell 5 | "oscillations near discontinuities often appear, and methods can easily go catastrophically unstable." | weakly | fails R2, R3 |
| C4 | `Burgers_approximate.ipynb` cell 12 (order 1) | "Refining the grid in this numerical solution would not help; the method converges to a weak solution that does not satisfy the entropy condition." | yes, but order 1 | fails R2, R3 (not order 2) |
| C5 | same, cell 18 (efix on, order 1) | "the numerical solution will converge to the correct weak solution as the grid is refined." | yes, order 1 | fails R2, R3 |
| C6-C8 | `FV_compare.ipynb` cells 4, 13, last (shallow water, Euler) | e.g. "the HLL solver smears the middle wave (contact discontinuity) significantly more than the Roe solver does." | systems only | fails R2; out of scope |
| D1 | clawpack.org v5.15.x `pyclaw/solvers.html`; CC BY 4.0 | "Classic: the original 2nd-order Clawpack algorithms, in 1/2/3D" | yes (order study, config ours) | R1-R3 pass; R4 only with a config we fix |
| D3 | clawpack.org `wp_algorithms.html`; CC BY 4.0 | "which reduce to a second-order accurate Lax-Wendroff type method when limiters are not used." / "By introducing wave limiters, non-physical oscillations near discontinuities or steep gradients in the solution can be avoided." / "The limiters are based on the theory of TVD methods for nonlinear scalar equations" | first two yes; third is not an outcome | R1-R3 pass for the first two; R4 only with a config we fix |
| D4 | clawpack.org `setrun.html`; CC BY 4.0 | "0 or ‘none’ : no limiter (Lax-Wendroff)"; lists "3 or ‘mc’", "4 or ‘vanleer’" | definitional | fails R3. Note: disagrees with pyclaw `tvd.py` (MC = 4, l.77) |
| D5 | clawpack.org `pyclaw/evolve/limiters.html`; CC BY 4.0 | "23. upper bound limiter (1st order)" | the label only | fails R3 (catalogue) |
| A1 | clawpack/apps `fvmbook/chap6/compareadv/README.rst`, master (unpinned); licence not read | "Try changing clawdata.limiter in setrun.py to test each limiter." | no outcome | fails R1, R2 (unknown), R3 |
| A2, A3 | apps `chap6/wavepacket`, `chap11/burgers` READMEs | "Burgers' equation with oscillatory initial data to demonstrate decay to an N wave." | weakly | fails R1, R2 (unknown) |
| P1 | pyclaw `examples/advection_1d/advection_1d.py` docstring, master; licence not read | "The final solution is identical to the initial data because the wave has crossed the domain exactly once." | exact solution, not the numerics | fails R1, R2, R3 |
| P2 | pyclaw `examples/burgers_1d/burgers_1d.py` docstring | "The initial condition is sinusoidal, but after a short time a shock forms" | the only limited Burgers config found (vanleer, efix on), no claim about the limiter | fails R1, R2, R3 |
| L | [L02] p.232 / Fig. 12.2(c); copyrighted | "convergence to the proper weak solution is obtained" | yes, and checked (section 5) | fails R2; checked before the rule |

Also searched: research/milestone-burgers/claims.json `rule_b_queue` (l.544-594) has no limiter or order-2
claim. https://www.clawpack.org/limiters.html returns 404; the real page is D5.

**Result.** Under R4 as written (the configuration must come from the source), nothing is selected. If R4 lets us fix
the configuration ourselves, written down before the run, then D3's first two sentences are selected (D1 duplicates
the first). Examples:

- second order with limiter 0 on smooth periodic advection;
- no new extrema with minmod/MC on step data.

Neither is about Burgers. Nothing is frozen here.

## Open questions

1. The exact TVD threshold, as opposed to the coefficient-bound threshold: somewhere in [7/8, 22/25] for minmod and
   [3/4, 19/25] for MC.
2. PyClaw's defaults (`cfl_desired` 0.9, `cfl_max` 1.0) are above both thresholds, and one minmod step at Courant
   9/10 raises TV.
   - Is that a reportable "NOT COVERED: Courant above 1 - P/8" for default runs?
   - Or do we look for a weaker per-run certificate, e.g. checking C, D at each step of the actual run?
3. Variable dt at order 2: no source read covers it.
4. Extrap needs its own Lean statement (Fin N with constant extension, or ℤ with finite support).
5. Minmod's locked value a(nu) on (-1, 2) is observed, not derived. Is there a closed form? Does it lock for all
   nu < 7/8, and for other transonic data?
6. The licences of clawpack/apps and pyclaw examples were not read.
7. The cell-wise sum C_i + D_{i-1} ≤ 1 (the hypothesis of `harten_max_principle`, l.134) is not proven or checked
   here. We use TV with fixed ends instead.
