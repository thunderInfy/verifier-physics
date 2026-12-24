# Milestone 2B scope: depth positivity of PyClaw's first-order shallow-water step, HLL against Roe

Scope note, 2026-12-18. The 1D shallow-water equations h_t + (hu)_x = 0, (hu)_t + (hu^2 + g h^2/2)_x = 0. The run
is PyClaw's classic wave-propagation step with `order = 1` and the pure-Python kernel. The Riemann solvers are
`shallow_roe_1D` and `shallow_hll_1D` from `riemann/shallow_1D_py.py` (Clawpack riemann v5.15.0, vendored
unedited and pinned in PINS.json like `pyclaw/cfl.py`). This note is a theory document only. It changes no
verifier code, specs or papers.

Labels:

- **PROVEN**: proved here by hand, in full (not in Lean unless it says so).
- **CHECKED**: decided by `derive.py` in exact arithmetic (sympy or `fractions.Fraction`), or by the vendored
  solver in float64 where it says so.
- **CITED**: a printed theorem or sentence we read ourselves, with page and number.
- **UNVERIFIED**: a source we name but did not read.
- **NOT COVERED**: outside what any of the above gives.

Run the checks from the repository root:

    uv run --with sympy==1.13.3 python research/milestone-sw/derive.py

sympy is not a project dependency, hence `--with`. `derive.py` prints one PASS/FAIL line per check and ends with
`all checks PASS` (51 PASS, 0 FAIL on 2026-12-18). Exit status is 1 on any FAIL. Its exact runs execute the
vendored PyClaw files through the bridge `physverify/solvers/pyclaw_step.py` with `Exact` (Fraction) cells. The
Riemann module's `np.sqrt` is replaced by an exact rational root that raises on a negative or irrational argument.
That replacement is ours, not PyClaw's. The original exact replay cases in `derive.py` use depths
chosen so that each root is rational. The Roe average needs sqrt(h_l) and sqrt(h_r) rational, and cbar needs
sqrt(g(h_l + h_r)/2) rational. With g = 1 we use depth chains such as 1, 49, 289, 961, 2401
(= 1², 7², 17², 31², 49²), whose neighbour means are 5², 13², 25², 41².

Paths below are relative to `physverify/solvers/vendor/clawpack/` unless they start with `docs/`, `tests/` or
`physverify/`. Line numbers are those of the vendored files.

The printed source for this note is **[L02]**: R. J. LeVeque, *Finite Volume Methods for Hyperbolic Problems*,
Cambridge University Press, 2002, doi:10.1017/CBO9780511791253. We read it from a local PDF, where PDF page =
printed page + 22. Page numbers below are printed pages. Since then we also read **[122]** (section e).

Notation: cells j on a periodic grid of N cells; interface j+1/2 between cells j and j+1; λ = dt/dx; u_j =
(hu)_j/h_j, c_j = sqrt(g h_j). The two speeds at an interface are s1 (`s[0,:]`) and s2 (`s[1,:]`).
The exact wave CFL is ν = λ · max over all interfaces of |s|. The verifier's Courant number (docs/systems.md)
is the state CFL, λ · max_j (|u_j| + c_j). In binary64 PyClaw checks the reported wave CFL, which can differ
from the exact wave CFL.

## Summary

A `VERIFIED` verdict for the pinned HLL spec covers the real-arithmetic update. It gives no binary64 guarantee.
See [docs/systems.md](../../docs/systems.md) for the Lean citation. Sections f and g record the earlier proposal.

| Claim | Status |
|---|---|
| In real arithmetic HLL keeps h > 0 in one step for all positive input depths at exact wave CFL ν ≤ 1 | PROVEN by the per-cell bound. CHECKED on random exact data and through the vendored exact run |
| In real arithmetic HLL also keeps h > 0 at exact state CFL ≤ 1 | PROVEN and CHECKED (the exact wave and state CFLs coincide for periodic HLL) |
| The classic convex-combination (weight) argument covers only exact wave CFL ν ≤ 1/2 in real arithmetic | PROVEN. The weight is negative at ν = 1 (CHECKED) |
| No HLL witness h' ≤ 0 exists in real arithmetic at exact wave CFL ν in (1/2, 1] | PROVEN by the theorem. None found in 3000 + 60 exact cases (CHECKED) |
| On the build in [HLL_FLOAT.md](HLL_FLOAT.md), PyClaw accepts a periodic two-cell binary64 HLL step with positive input depths and momenta and returns `h'[1] = 0.0`. The reported wave CFL is 0.9999999999999999 and the true state CFL is strictly below 1. | CHECKED by the separate [hll_float.py](hll_float.py) replay. The input has extreme velocity and depth ratio. Both exact interfaces are wet and the real update stays strictly positive (`h'[1] ≈ 1.85e-15`). |
| Roe gives h' < 0 at an accepted step with positive input depths: R2 at ν = 1/2, R3 at state CFL 1, D with a dry exact middle state | CHECKED exact through the vendored solver; float64 agrees to 1e-12 |
| L02's Fig 15.3(b) data (Roe middle state h_m = -4/5) is **not** a cell witness on a PyClaw grid: ν* = 14/9 > 1 | CHECKED |
| Roe with `efix = True` raises NotImplementedError; no entropy-fixed run exists | CHECKED |
| A dry cell (h = 0): exact run raises ZeroDivisionError; the float64 run returns NaN cells and PyClaw *accepts* the step, cfl = 0.0 | CHECKED |
| HLL is "positively conservative" ([122] in L02) | CITED: [122] pp.282-283, for the Euler equations, not shallow water. Its proof states no CFL number (section e) |

## a. The one-step update and PyClaw's CFL

### The update (classic/solver.py)

`step1` (Python kernel, order 1) takes `q_l = q[:, :-1]`, `q_r = q[:, 1:]` over the cells and ghost cells
(l.320-321). One Riemann call solves all N+3 adjacent padded pairs. In real arithmetic the update is (l.338-344)

    q_i^{n+1} = q_i^n - λ (apdq_{i-1/2} + amdq_{i+1/2}),        λ = dt/dx (dtdx, l.311-317).

With both periodic boundaries, setup and step together fill the ghosts (pyclaw/solver.py l.461-463, l.502-504).
Cell 0's left interface joins cells N-1 and 0. At N = 1 both fills matter for the outer ghosts.
Both Riemann solvers form the fluctuations the same way (Roe l.90-95, HLL l.158-163):

    amdq = Σ_p min(s_p, 0) W_p,     apdq = Σ_p max(s_p, 0) W_p.

Since s_1 W_1 + s_2 W_2 = f(q_r) - f(q_l) for both solvers (Roe: by the Roe property; HLL: by the definition of
Q_hat, CHECKED for h and hu with sympy), amdq + apdq = f(q_r) - f(q_l). The step is therefore conservative,
with interface flux F_{j+1/2} = f(q_j) + amdq_{j+1/2}, and

    h_i^{n+1} = h_i - λ (F^h_{i+1/2} - F^h_{i-1/2}).

### Roe (`shallow_roe_1D`, l.35-97), transcribed exactly

    ubar = (hu_l/sqrt(h_l) + hu_r/sqrt(h_r)) / (sqrt(h_l) + sqrt(h_r))                  l.69-70
    cbar = sqrt(0.5 * g * (h_l + h_r))                                                     l.71
    a1 = 0.5 * (-Δhu + (ubar + cbar) Δh) / cbar,  a2 = 0.5 * (Δhu - (ubar - cbar) Δh) / cbar   l.75-76
    W_1 = a1 (1, ubar - cbar), s1 = ubar - cbar;  W_2 = a2 (1, ubar + cbar), s2 = ubar + cbar   l.79-85

Here g is `problem_data['grav']`, and the only float constant is 0.5, which is exact in binary. Line 87 reads
`problem_data['efix']`. If it is true, the solver raises `NotImplementedError("Entropy fix has not been
implemented.")` (l.88). There is no entropy fix and no dry-state branch.

### HLL (`shallow_hll_1D`, l.99-165), transcribed exactly

    ubar, cbar as Roe                                                                      l.126-128
    u_r = hu_r/h_r, c_r = sqrt(g h_r), u_l = hu_l/h_l, c_l = sqrt(g h_l)                   l.129-132
    s1 = min(ubar + cbar, ubar - cbar, u_l + c_l, u_l - c_l)                               l.135-140
    s2 = max(ubar + cbar, ubar - cbar, u_r + c_r, u_r - c_r)                               l.141-143
    Q_hat = (f(q_r) - f(q_l) - s2 q_r + s1 q_l) / (s1 - s2), with f's 0.5 * g * h^2         l.146-151
    W_1 = Q_hat - q_l, W_2 = q_r - Q_hat                                                   l.154-155

These are the Einfeldt speeds of [L02] (15.60), p.328: s1 = min(ubar - cbar, u_l - c_l) and s2 = max(ubar + cbar,
u_r + c_r), since c ≥ 0. HLL does not read `efix`. It has no entropy fix and no dry-state branch.

**CHECKED**: the vendored step (exact, through PyClaw) equals the transcription above, cell for cell and in
cflmax, on 30 random periodic Roe cases and 30 random HLL cases.

### PyClaw's CFL

Take the [first periodic step](PERIODIC_STEP.md) in real arithmetic, serial, without hooks, source or gauges.
The defaults are cfl_max = 1.0 and cfl_desired = 0.9 (classic/solver.py l.86-87).

- Classic l.347-351 reduces both signs of λs over columns 0 through N+1. These cover every physical face
  with repeats. The last computed pair (N+2) is unused. The local argument at l.384 is thus ν = λ max|s|
  over physical faces. The serial cache is reset to zero at l.124 and then updated to ν (pyclaw/cfl.py l.19-29).
- `ClawSolver1D.step` returns False at ν ≥ 1 (classic l.134-135), skipping any remaining source work
  (source terms are NOT COVERED). `evolve_to_time` ignores that return and uses `accept_reject_step`
  (pyclaw/solver.py l.618-625, l.524-529). It rejects exactly when ν > 1, so **ν = 1 is accepted**
  (CHECKED for R1 and the 60 HLL runs at ν = 1).
- Fixed rejection records ν in `status['cflmax']` and raises with the trial still in `state.q`. Adaptive
  rejection restores the saved cells and time, leaving the trial CFL cached but out of that status maximum.
  A retry in this call needs a finite target still ahead and another attempt available. Even normal return
  can leave time unchanged or short of target. See [ATTEMPTS.md](ATTEMPTS.md) for the loop, dt selection
  and exact examples.
- `ClawSolver1D._check_cfl_settings` is a no-op (classic l.148-149). The base loop checks adaptive
  cfl_desired ≤ cfl_max (pyclaw/solver.py l.595-597). ClawSolver2D (classic l.454-463) does warn above
  0.5 for unsplit runs without transverse waves.

## b. HLL positivity

Throughout this section the update, wave speeds and both CFLs are evaluated in real arithmetic.

### Theorem (PROVEN by hand; each identity CHECKED with sympy)

Take a cell i with neighbours i-1 and i+1, h_{i-1}, h_i, h_{i+1} > 0, and interfaces L = i-1/2 and R = i+1/2.
Assume that at each of L and R the two speeds satisfy

    (H1)  s1 < s2,    (H2)  s1 ≤ u_l,    (H3)  s2 ≥ u_r,

where u_l and u_r are the velocities of that interface's left and right cells. Let ν_i = λ · max(|s1|, |s2|)
over L and R. Then the HLL depth update satisfies

    h_i^{n+1} = (1 - λK) h_i + λ α h_{i-1} + λ γ h_{i+1},   with α, γ ≥ 0 and K ≤ S := max |s| over L, R.

So h_i^{n+1} ≥ (1 - ν_i) h_i ≥ 0 when ν_i ≤ 1, and h_i^{n+1} > 0 when ν_i < 1. If (H2) and (H3) are strict, then
h_i^{n+1} > 0 also at ν_i = 1.

The exact wave CFL ν is at least every ν_i. Thus **in real arithmetic PyClaw's HLL step maps h > 0 to
h > 0 at ν ≤ 1**.

**Proof.** Write u = u_i. The HLL depth flux at an interface has three cases (CHECKED):

- s1 ≥ 0: F = h_l u_l;
- s2 ≤ 0: F = h_r u_r;
- s1 < 0 < s2: F = (s2 h_l u_l - s1 h_r u_r + s1 s2 (h_r - h_l)) / (s2 - s1).

At R put p = s2_R, m = -s1_R. Then F_R = out_R h_i - γ h_{i+1} with:

- s1_R ≥ 0: out_R = u, γ = 0;
- s2_R ≤ 0: out_R = 0, γ = -u_{i+1} ≥ -s2_R ≥ 0 by (H3);
- subsonic (p, m > 0): out_R = p(u + m)/(p + m), γ = m(p - u_{i+1})/(p + m) ≥ 0 by (H3).

At L put p = s2_L, m = -s1_L. Then F_L = α h_{i-1} - out_L h_i with:

- s1_L ≥ 0: out_L = 0, α = u_{i-1} ≥ s1_L ≥ 0 by (H2);
- s2_L ≤ 0: out_L = -u, α = 0;
- subsonic: out_L = m(p - u)/(p + m), α = p(u_{i-1} + m)/(p + m) ≥ 0 by (H2).

All 9 case pairs give the displayed form with K = out_R + out_L, and α, γ ≥ 0 in each (CHECKED with sympy,
using positive symbols for the subsonic p and m).

To bound K: (H2) at R and (H3) at L give s1_R ≤ u ≤ s2_L, so |u| ≤ S. We show out_R ≤ (S + u)/2 and
out_L ≤ (S - u)/2.

- Supersonic cases: out_R ∈ {u, 0} and out_L ∈ {0, -u}, and both bounds are equivalent to |u| ≤ S.
- Subsonic cases (CHECKED identities):

      (S + u)/2 - out_R = E/(2(p + m))   (p = s2_R, m = -s1_R),
      (S - u)/2 - out_L = E/(2(p + m))   (p = s2_L, m = -s1_L),
      E(p, m) = p(S - u) + m(S + u) - 2pm.

  E is bilinear in (p, m), and its values at the vertices of [0, S]² are 0, S(S + u), S(S - u) and 0 (CHECKED).
  These are all ≥ 0 because |u| ≤ S. A bilinear function on a box has its minimum at a vertex, so E ≥ 0 wherever
  0 < p, m ≤ S.

Hence K ≤ S and 1 - λK ≥ 1 - ν_i.

For the strict case at ν_i = 1, assume (H2) and (H3) are strict. Then γ > 0 unless s1_R ≥ 0, and α > 0 unless
s2_L ≤ 0. Both exceptions together would need s2_L ≤ 0 ≤ s1_R, which contradicts s1_R < u < s2_L. So
λ(α h_{i-1} + γ h_{i+1}) > 0. ∎

The bound K ≤ S is attained: on the rest state h = 1, u = 0 at ν = 1, K = S = 1 and h' = 1 > 0, coming from
α and γ alone (CHECKED).

### PyClaw's speeds satisfy the hypotheses (PROVEN; CHECKED on 200 random interfaces)

From the min/max at l.135-143: s1 ≤ u_l - c_l < u_l and s2 ≥ u_r + c_r > u_r when h > 0 and g > 0. So (H2) and
(H3) hold strictly. Also s1 ≤ ubar - cbar < ubar + cbar ≤ s2, since cbar > 0, which gives (H1). By the strict part
of the theorem, **in real arithmetic PyClaw's HLL keeps h > 0 at ν ≤ 1, including ν = 1 exactly**.

The often-quoted stronger hypothesis s1 ≤ min(u_l, u_r) is **not** implied (CHECKED). For h = (1, 1), u = (3, -3),
g = 1: s1 = -1 > u_r = -3. The proof above does not need it.

### The weight form (ν ≤ 1/2) against the per-cell form (ν ≤ 1)

The classic argument treats h_i^{n+1} as the cell average of the two approximate Riemann solutions. It is valid
when the waves entering cell i from L and from R do not overlap. It writes h_i^{n+1} as

    (1 - λ(s2_L⁺ + |s1_R⁻|)) h_i + (non-negative multiples of h_{i-1}, the middle depths ĥ_L, ĥ_R, h_{i+1}),

where ĥ = (h_r(s2 - u_r) + h_l(u_l - s1))/(s2 - s1) > 0 under (H1)-(H3) (CHECKED identity). Here s⁺ = max(s, 0)
and s⁻ = min(s, 0). This is a convex combination when **λ(s2_L⁺ + |s1_R⁻|) ≤ 1**, which is guaranteed by ν ≤ 1/2
(PROVEN: each term is ≤ ν), but not by ν ≤ 1.

At ν = 1 the weight fails:

- on the rest state the weight is 1 - (1 + 1) = -1 (CHECKED);
- in the 60 random vendored runs at ν = 1 it was negative in 98 of 232 cells (INFO line).

Yet every h' > 0 in those runs (CHECKED). The per-cell bound 1 - λK ≥ 1 - ν_i is the sharper statement. The
weight form counts the outflow through each side as up to ν, while K ≤ S shows that the two outflows together are
at most S.

### No HLL witness in real arithmetic at exact wave CFL ν in (1/2, 1]

The theorem rules out h' ≤ 0 throughout this interval because (H1)-(H3) hold strictly for PyClaw's exact
speeds. The [binary64 zero](HLL_FLOAT.md) comes from rounding and cancellation.

As a check, the vendored HLL step was run at ν = 1 exactly:

- 60 random periodic cases: every step accepted, every h' > 0 (CHECKED);
- the Roe witness data R1, R2, R3 and D below: every h' > 0 (CHECKED; see c).

Positivity at exact ν > 1 is **NOT COVERED**. PyClaw rejects a reported wave CFL above the default limit of 1.
A [rejected HLL trial](ATTEMPTS.md#exact-hll-replay) can have negative depth.
[HISTORY.md](HISTORY.md) extends strict positivity and conservation of mass and momentum to every
finite accepted prefix of the pinned periodic HLL loop in real arithmetic.

### The verifier's state CFL (PROVEN; CHECKED)

**Lemma.** At one interface, let w = c_l/(c_l + c_r). Then w c_l + (1 - w) c_r = (c_l² + c_r²)/(c_l + c_r)
(CHECKED identity). This is ≥ cbar = sqrt((c_l² + c_r²)/2), because the difference of the squares is
(c_l² + c_r²)(c_l - c_r)²/(2(c_l + c_r)²) ≥ 0 (CHECKED identity). Since ubar = w u_l + (1 - w) u_r
(sqrt(h) ∝ c), this gives

    ubar + cbar ≤ w(u_l + c_l) + (1 - w)(u_r + c_r),   ubar - cbar ≥ w(u_l - c_l) + (1 - w)(u_r - c_r).

So every Roe and Einfeldt speed at an interface has |s| ≤ max(|u_l| + c_l, |u_r| + c_r).

Consequences (each CHECKED on 300 random periodic cases, exact):

- **Roe**: PyClaw's ν ≤ state CFL.
- **HLL**: exact wave CFL ν = exact state CFL on a periodic grid. For each cell j, s1 at j+1/2 is ≤ u_j - c_j and s2
  at j-1/2 is ≥ u_j + c_j, so max|s| ≥ |u_j| + c_j for every j, and the lemma gives the reverse inequality.
- So in real arithmetic HLL is positive under the verifier's exact state CFL ≤ 1 as well.
- For whole runs on a row of cells with ghost copies at the ends, this is
  [proved in Lean](../next-paper/hll-run-lean/RESULTS.md).

On a single 3-cell stencil, the two interfaces' |s| are bounded by the state CFL of the three cells. An exact
sweep of 3000 random stencils at state CFL = 1 gave a stencil ν ≤ 1 in every case and min h'_1/h_1 = 0.0777
(CHECKED).

## c. Roe witnesses (h < 0 at a Courant number PyClaw accepts)

All data have g = 1, dx = 1 and periodic boundaries. All runs are the vendored PyClaw step with `efix = False`.
The signs are decided in exact arithmetic, and the h' values are exact. "Wet" means every interface's exact
Riemann solution has a positive middle depth, u_r - u_l < 2(c_l + c_r). ν* is the PyClaw Courant number where the
cell's h' reaches 0. h' is linear in λ, so ν* = h_i S / D_i with D_i = apdq_{i-1/2} + amdq_{i+1/2}.

**R1, the data of [L02] Fig. 15.3(b) (p.327-328).** h = 1, u = -9/5 | 9/5, made periodic with N = 4:
h = (1, 1, 1, 1), u = (-9/5, -9/5, 9/5, 9/5).

- At the jump, the Roe speeds are ±1, α1 = -9/5 and the Roe middle state is h_m = 1 + α1 = **-4/5** (CHECKED).
  This is L02's "ĥ_m < 0".
- The exact solution is wet (18/5 < 4).
- **It is not a cell witness for PyClaw** (CHECKED). The equal-state interfaces have |s| = |u| + c = 14/5, so
  ν = 14/5 · λ and the cell threshold is ν* = 14/9 > 1.
- At ν = 1 (λ = 5/14) the step is accepted with h' = (23/14, 5/14, 5/14, 23/14), all > 0.
- At fixed λ = 9/10 the trial has h'_1 = -31/50 and ν = 63/25. PyClaw raises 'CFL too large, giving up!'.
- The negative middle state in L02's figure is real; it does not reach a cell average at an accepted step.
- The same holds under the state CFL: here it equals PyClaw's ν.

**R2 (wet, wave CFL ν = 1/2).** N = 3, h = (961, 2401, 2401), u = (138, -21, -21). Wet: the largest u_r - u_l is 159 < 160.

The maximum absolute Roe wave speed is S = 6529/80 and M = max_j (|u_j| + c_j) = 169.
The state CFL is λM = ν M/S. We compare two time steps (CHECKED by [roe_wet.py](roe_wet.py)).

- At the **zero-depth threshold** ν* = 257249129/591050529 ≈ 0.4352, the state CFL is
  ν* M/S = 532701520/591050529 ≈ 0.9013 and h'_0 = 0 exactly.
- At **wave CFL ν = 1/2** the state CFL is M/(2S) = 6760/6529 > 1. PyClaw accepts the step
  (cflmax = 1/2) and **h'_0 = -76552271/535378 ≈ -142.987**.

So Roe breaks positivity in the region where the classic weight argument would hold for HLL.

**R3 (wet, state CFL exactly 1).** N = 4, h = (49, 289, 961, 289), u = (-155/2, -155/2, 31/2, 0), λ = 2/189.

- λ · max_j (|u_j| + c_j) = 1 exactly.
- The vendored step is accepted with cflmax = 181/189, and
  **h' = (15487/63, -121/400, 751420171/907200, 466475057/907200)**; h'_1 = -0.3025 (CHECKED).

**D (dry exact middle state, state CFL exactly 1).** N = 4, h = (1, 49, 289, 49), u = (-102, -102, 51/2, 0),
λ = 1/109.

- The step is accepted with cflmax = 107/109.
- h' = (5005/109, -5077763/90688, 25440547/90688, 25625/218); h'_1/h_1 = -1.1427 (CHECKED).
- The exact Riemann solution at 1/2 | 3/2 has a dry middle state. This case shows the size of the failure there;
  R2 and R3 show that a dry exact solution is not needed.

**HLL on the same data** at its own exact ν = 1 (CHECKED): every h' > 0.

| Data | HLL h' at ν = 1 |
|---|---|
| R1 | 1.64286, 0.357143, 0.357143, 1.64286 |
| R2 | 625.308, 3475.67, 1662.03 |
| R3 | 245.825, 246.128, 581.209, 514.838 |
| D | 45.9174, 34.6931, 189.844, 117.546 |

**With and without efix.** The source allows only `efix = False`:

- `efix = True` raises NotImplementedError (CHECKED).
- A missing `efix` key raises KeyError at l.87, although the docstring says false is assumed (CHECKED).
- So there is no entropy-fixed Roe step to test, and the witnesses are for efix off. HLL does not read `efix`
  (CHECKED: it runs with the key missing).
- Whether L02's entropy fixes (15.48)-(15.57), pp.325-327, would restore positivity is **NOT COVERED**: PyClaw
  implements none of them.

**float64 (CHECKED).** The vendored solver with numpy itself, on the same data, with no warnings in any run:

| Case | float64 h' | cflmax |
|---|---|---|
| R2, h'_0 | -142.9873304468992 | 0.5 |
| R3, h'_1 | -0.3025000000000091 | 0.9576719576719577 |
| D, h'_1 | -55.99156448482711 | 0.9816513761467891 |

Each is within 1e-12 relative of the exact value. The sign is not a rounding effect.

## d. Dry states (h = 0)

Neither solver has a dry-state branch. Both compute `q[1]/np.sqrt(q[0])` in ubar (l.69, l.126), and HLL also
computes `q[1]/q[0]` (l.129, l.131). Data: h = (1, 0, 1, 1), hu = 0, g = 1, periodic.

- **Exact run** (both solvers): 0/sqrt(0) raises ZeroDivisionError (CHECKED). The exception comes from Python's
  Fraction, our stand-in; PyClaw itself has no check.
- **float64 run** (both solvers, dt = 1/2 and dt = 100): no exception. numpy warns 'invalid value encountered in
  divide' (0/0 = NaN). h' = [nan, nan, nan, 1.0], and **PyClaw accepts the step with cfl = 0.0** (CHECKED).

  The reason is classic/solver.py l.347-351: `cfl = 0.0; smax1 = np.max(dtdx*s)` gives NaN, and Python's
  `max(0.0, nan, nan)` returns 0.0 because every comparison with NaN is false. The NaN speeds are invisible to the
  CFL check, so even dt = 100 passes.
- With `dt_variable = True` and `dt_old` set, cached cfl = 0.0 would propose dt_max = 1e99 at the next
  selection, if reached, before target adjustment (pyclaw/solver.py l.168, l.535-552). By inspection only.
- **After a negative depth** (CHECKED): a second float64 step from R2's h' (with h'_0 < 0) runs without exception.
  numpy warns 'invalid value encountered in sqrt', h'' = [nan, nan, nan], and cflmax = 0.0, so the step is again
  accepted.

[L02] p.328 says "The code will typically then fail when the sound speed is computed as √(gh)" (CITED). That
sentence is about a Fortran-style code. **PyClaw's Python kernel does not fail. It accepts the step and carries NaN
forward silently**, with only a numpy RuntimeWarning (CHECKED).

`shallow_fwave_1d` (l.168-235) has `dry_tolerance` handling (velocities set to zero below it, l.199-202). It is
not one of the two solvers in scope. NOT COVERED.

## e. Printed claims

### The vendored source (read in full, l.1-246)

The module lists Exact as an available Newton solver (l.6-10). The warning on `shallow_exact_1D` (l.242-243)
correctly says it is unimplemented. The function unconditionally raises `NotImplementedError` (l.246).

In case A of [PRINTED.md](PRINTED.md), replayed by [check_printed.py](check_printed.py), `q = (h,m)` with
`m = hu`, `q_l = (1,9)`, `q_r = (49,49)` and `g = 1`. Both velocities are positive (9 and 1). Roe's printed
`ubar` (l.39) gives `(√9 + √1)/(√1 + √49) = 1/2`. The code weights velocities by √h because `m/√h = √h u`
(l.69-70). The midpoint of the returned speeds recovers this average, `(−3 + 7)/2 = 2`.

The speed, direction and strength formulas (l.42-49) require the corrected `ubar`. Both speeds are labelled
`s_1`, though the second is `s_2 = ubar + cbar`. Read the columns as directions normalized to first component 1.
The code scales them by `a1` and `a2`, respectively, to return the waves (l.74-85).

HLL's speeds, `Q_hat` and waves (l.104-107) match l.126-155 if we read the undefined `lambda_roe_1` and
`lambda_roe_2` as the implemented Roe speeds `ubar − cbar` and `ubar + cbar`, and `c_l,c_r` as the sound
speeds `√(g h_l),√(g h_r)`.

Roe and HLL document `g` (l.52, l.110) but read `grav` (l.71, l.128). Roe promises a default of `efix=False`
(l.53-54), yet omitting `efix` raises `KeyError`. Setting `efix=True` raises `NotImplementedError` (l.87-88,
CHECKED). These docstrings give no positivity or CFL guarantee.

### [L02], read

- §15.3.3, pp.320-322: the Roe average for shallow water.
  - (15.32) h̄ = (h_l + h_r)/2; (15.35) û = (√h_l u_l + √h_r u_r)/(√h_l + √h_r); (15.36) λ̂ = û ∓ ĉ with
    ĉ = sqrt(g h̄) (p.322); (15.39) α¹, α².
  - They match l.69-76 (CITED, compared by hand).
- pp.325-327, (15.48)-(15.57): entropy fixes (CITED as existing; PyClaw implements none).
- §15.3.6, pp.327-328 (CITED):
  - "In some situations linearized Riemann solvers such as those based on the Roe average can fail completely,
    giving a nonphysical solution such as negative depth in the shallow water equation …". This "can happen in
    particular for data that is near the 'vacuum state' or in situations where there is a strong expansion".
  - Fig. 15.3: u_r = -u_l = 0.8 stays positive; for u_r = -u_l = 1.8, "the curves intersect at a negative value of
    ĥ_m", where the true h_m > 0. CHECKED as R1's middle state (-4/5).
  - The book shows a negative Roe middle state, not a negative cell average. On a PyClaw grid that data gives no
    cell witness (R1). R2, R3 and D above are cell-level witnesses at steps PyClaw accepts.
  - "The code will typically then fail when the sound speed is computed as √(gh)" (p.328). PyClaw's Python kernel
    does not (section d).
  - p.328: "For the Euler equations it has been shown by Einfeldt, Munz, Roe, & Sjogreen [122] that for certain
    Riemann problems there is no linearization that will preserve positivity". The method is called *positively
    conservative* "for the Euler equations if the density and internal energy always remain positive for any
    physical data", and [122] "also show this for methods based on the HLLE approximate Riemann solver" (CITED as
    L02's report; [122] is read below). **L02 states this for the Euler equations, not for shallow water.**
- §15.3.7, p.328 (CITED):
  - (15.58) is the HLL conservation condition and (15.59) is Q̂.
  - (15.60) gives the Einfeldt speeds, which match l.134-143.
- p.329: "It is also shown in [122] that this method is positively conservative …, and hence may be advantageous
  for problems where low densities are expected." CITED as L02's statement; the "previous section" is the Euler
  definition above. What [122] itself proves is below. Section b proves shallow-water depth positivity in real
  arithmetic for PyClaw's speeds at exact wave CFL ν ≤ 1.
- [L02] prints no CFL number for HLL positivity on the pages we read.

### [122], read

B. Einfeldt, C.-D. Munz, P. L. Roe, B. Sjögreen, "On Godunov-type methods near low densities", J. Comput. Phys. 92
(1991) 273-295. All of it is for the Euler equations of an ideal gas; shallow water is not treated. "Positively
conservative" means that density and internal energy stay positive (the set G in (2.4), p.276).

- p.282 (CITED): the HLLE scheme with speeds (4.5), min(a¹, u_l - c_l) and max(a⁴, u_r + c_r), where a¹ and a⁴ are
  the smallest and largest Roe eigenvalues, "is positively conservative". The proof takes averages of the exact
  Riemann solutions, "As long as no vacuum is present". It asserts, without an argument, that these speeds bound the
  physical ones.
- p.283 (CITED): weaker speed conditions (4.9) also suffice: (b_r - u_r)² ≥ β²c_r² and (u_l - b_l)² ≥ β²c_l², with
  β² = (γ-1)/(2γ). The Appendix (pp.290-294) proves this for the middle state, with b_r ≥ u_r and b_l ≤ u_l ((A4),
  p.292) and some algebra left out. The paper calls these conditions "the sharpest possible" only among speeds where
  each side's speed depends on that side's state alone: "(in the one-dimensional case) for" b_l = b_l(v_i) and
  b_r = b_r(v_{i+1}) (p.283), "of the form" a_l = a(q_l) and a_r = a(q_r) (p.294); no proof of that is written out.
- The proof states no time-step condition and no CFL number. Its cell average (4.3), p.281, takes each Riemann
  solution over half a cell. That the waves must stay within that half is our reading, not a sentence of the paper.
  The CFL bound 1/2 in (6.1), p.286, is the setting of the numerical tests.
- p.276, Prop. 3.1 (CITED): for some data no linearisation keeps the states positive. The proof (pp.277-278) is about
  the intermediate states, not cell averages.

None of this is a statement about depth. For shallow water we rely on section b.

### Named, not read (UNVERIFIED)

- [121] Einfeldt (1988) and [187] Harten, Lax and van Leer (1983), cited in [L02] p.328.
- The PyClaw and Clawpack web documentation (clawpack.org): not read. We make no claim about what it says on
  positivity, the CFL default or the exact solver.

## f. Lean statements (statements only, not compiled; no proofs written)

**Historical design note.** “No proofs written” describes the original sketches below. The current
[ShallowWaterHLL.lean](../../lean/PhysVerify/ShallowWaterHLL.lean) contains the HLL proofs and the Roe R3 example.

The statements work over an ordered field, with periodic cells `ZMod N` as in `lean/PhysVerify/Harten.lean`
(`hartenStep`, l.61-62). Square roots are abstracted as hypotheses: `c j` with `0 ≤ c j` and
`c j ^ 2 = g * h j`; `r j` (= sqrt h_j) with `0 ≤ r j` and `r j ^ 2 = h j`; `cb j` (cbar at j+1/2) with `0 ≤ cb j`
and `cb j ^ 2 = g * (h j + h (j + 1)) / 2`. Interface j is j+1/2, between cells j and j+1. Only the depth component
is stated. Its update needs only the depth components of amdq and apdq, which read hu through the speeds and
Q_hat's depth row.

```lean
variable {α : Type*} [LinearOrderedField α] {N : ℕ} [NeZero N]

/-- One classic order-1 step, depth row, dx = 1 (classic/solver.py l.342-344). -/
def stepH (lam : α) (h amdqH apdqH : ZMod N → α) (i : ZMod N) : α :=
  h i - lam * (apdqH (i - 1) + amdqH i)

/-- Roe velocity at j + 1/2 as PyClaw computes it (l.69-70 / l.126-127). -/
def roeU (r hu : ZMod N → α) (j : ZMod N) : α :=
  (hu j / r j + hu (j + 1) / r (j + 1)) / (r j + r (j + 1))

/-- HLL middle depth at j + 1/2 (l.147-148). -/
def hllHatH (h hu s1 s2 : ZMod N → α) (j : ZMod N) : α :=
  (hu (j + 1) - hu j - s2 j * h (j + 1) + s1 j * h j) / (s1 j - s2 j)

/-- Depth rows of amdq and apdq for HLL waves hat - q_l, q_r - hat (l.154-163). -/
def hllAmdqH (h hu s1 s2 : ZMod N → α) (j : ZMod N) : α :=
  min (s1 j) 0 * (hllHatH h hu s1 s2 j - h j) + min (s2 j) 0 * (h (j + 1) - hllHatH h hu s1 s2 j)
def hllApdqH (h hu s1 s2 : ZMod N → α) (j : ZMod N) : α :=
  max (s1 j) 0 * (hllHatH h hu s1 s2 j - h j) + max (s2 j) 0 * (h (j + 1) - hllHatH h hu s1 s2 j)

/-- PyClaw's Einfeldt speeds (l.134-143). -/
def hllS1 (h hu c r cb : ZMod N → α) (j : ZMod N) : α :=
  min (min (roeU r hu j + cb j) (roeU r hu j - cb j)) (min (hu j / h j + c j) (hu j / h j - c j))
def hllS2 (h hu c r cb : ZMod N → α) (j : ZMod N) : α :=
  max (max (roeU r hu j + cb j) (roeU r hu j - cb j))
      (max (hu (j + 1) / h (j + 1) + c (j + 1)) (hu (j + 1) / h (j + 1) - c (j + 1)))

/-- Section b's theorem, for any speeds with (H1)-(H3), at the cell's own Courant number. -/
theorem hll_depth_nonneg (lam : α) (hlam : 0 ≤ lam) (h hu s1 s2 : ZMod N → α) (hh : ∀ j, 0 < h j)
    (H1 : ∀ j, s1 j < s2 j) (H2 : ∀ j, s1 j ≤ hu j / h j) (H3 : ∀ j, hu (j + 1) / h (j + 1) ≤ s2 j)
    (i : ZMod N) (hcfl : ∀ j, (j = i - 1 ∨ j = i) → lam * |s1 j| ≤ 1 ∧ lam * |s2 j| ≤ 1) :
    0 ≤ stepH lam h (hllAmdqH h hu s1 s2) (hllApdqH h hu s1 s2) i

/-- The strict form: (H2), (H3) strict and lam > 0 give h' > 0, also at Courant number 1. -/
theorem hll_depth_pos (lam : α) (hlam : 0 < lam) (h hu s1 s2 : ZMod N → α) (hh : ∀ j, 0 < h j)
    (H1 : ∀ j, s1 j < s2 j) (H2 : ∀ j, s1 j < hu j / h j) (H3 : ∀ j, hu (j + 1) / h (j + 1) < s2 j)
    (i : ZMod N) (hcfl : ∀ j, (j = i - 1 ∨ j = i) → lam * |s1 j| ≤ 1 ∧ lam * |s2 j| ≤ 1) :
    0 < stepH lam h (hllAmdqH h hu s1 s2) (hllApdqH h hu s1 s2) i

/-- PyClaw's HLL with exact wave CFL lam * max |s| ≤ 1 over every interface keeps h > 0. -/
theorem pyclaw_hll_depth_pos (g lam : α) (hg : 0 < g) (hlam : 0 < lam) (h hu c r cb : ZMod N → α)
    (hh : ∀ j, 0 < h j) (hc : ∀ j, 0 ≤ c j ∧ c j ^ 2 = g * h j) (hr : ∀ j, 0 ≤ r j ∧ r j ^ 2 = h j)
    (hcb : ∀ j, 0 ≤ cb j ∧ cb j ^ 2 = g * (h j + h (j + 1)) / 2)
    (hcfl : ∀ j, lam * |hllS1 h hu c r cb j| ≤ 1 ∧ lam * |hllS2 h hu c r cb j| ≤ 1) (i : ZMod N) :
    0 < stepH lam h (hllAmdqH h hu (hllS1 h hu c r cb) (hllS2 h hu c r cb))
      (hllApdqH h hu (hllS1 h hu c r cb) (hllS2 h hu c r cb)) i

/-- The speed-bound lemma: under the verifier's state CFL, PyClaw's HLL Courant number is ≤ 1. -/
lemma hll_speed_le_state (g lam : α) (hg : 0 < g) (hlam : 0 ≤ lam) (h hu c r cb : ZMod N → α)
    (hh : ∀ j, 0 < h j) (hc : ∀ j, 0 ≤ c j ∧ c j ^ 2 = g * h j) (hr : ∀ j, 0 ≤ r j ∧ r j ^ 2 = h j)
    (hcb : ∀ j, 0 ≤ cb j ∧ cb j ^ 2 = g * (h j + h (j + 1)) / 2)
    (hstate : ∀ j, lam * (|hu j / h j| + c j) ≤ 1) (j : ZMod N) :
    lam * |hllS1 h hu c r cb j| ≤ 1 ∧ lam * |hllS2 h hu c r cb j| ≤ 1

/-- Roe's depth rows (l.75-95, efix False), cb abstracted as above. -/
def roeA1 (h hu r cb : ZMod N → α) (j : ZMod N) : α :=
  (-(hu (j + 1) - hu j) + (roeU r hu j + cb j) * (h (j + 1) - h j)) / (2 * cb j)
def roeA2 (h hu r cb : ZMod N → α) (j : ZMod N) : α :=
  ((hu (j + 1) - hu j) - (roeU r hu j - cb j) * (h (j + 1) - h j)) / (2 * cb j)
def roeAmdqH (h hu r cb : ZMod N → α) (j : ZMod N) : α :=
  min (roeU r hu j - cb j) 0 * roeA1 h hu r cb j + min (roeU r hu j + cb j) 0 * roeA2 h hu r cb j
def roeApdqH (h hu r cb : ZMod N → α) (j : ZMod N) : α :=
  max (roeU r hu j - cb j) 0 * roeA1 h hu r cb j + max (roeU r hu j + cb j) 0 * roeA2 h hu r cb j

/-- Witness R3 (g = 1): the roots are the roots, PyClaw accepts the step (every |s| * lam ≤ 1), and cell 1's
    depth is negative (-121/400). Intended proof: `decide` (or `norm_num [defs]`); not written or run. -/
example :
    let h : ZMod 4 → ℚ := ![49, 289, 961, 289]
    let hu : ZMod 4 → ℚ := ![-7595/2, -44795/2, 29791/2, 0]
    let r : ZMod 4 → ℚ := ![7, 17, 31, 17]
    let cb : ZMod 4 → ℚ := ![13, 25, 25, 13]
    let lam : ℚ := 2/189
    (∀ j, r j ^ 2 = h j) ∧ (∀ j, cb j ^ 2 = (h j + h (j + 1)) / 2) ∧
    (∀ j, lam * |roeU r hu j - cb j| ≤ 1 ∧ lam * |roeU r hu j + cb j| ≤ 1) ∧
    stepH lam h (roeAmdqH h hu r cb) (roeApdqH h hu r cb) 1 = -121/400
```

`![…]` on `ZMod 4` is written as shorthand for the four cell values. A compiled version would go through
`Fin 4` (ZMod 4 is Fin 4 definitionally), as the existing Lean files do.

## g. What the verifier would print

**Historical design note.** The verdicts, gaps and search status below describe the original proposal.
See [docs/systems.md](../../docs/systems.md) for the current HLL Lean citation and Roe counterexamples.

The verifier's systems (docs/spec-format.md §1.2, l.108-120) are given by a three-point `scheme.numerical_flux` or
`scheme.update` in `hL, mL, hR, mR` (or `hm1, h0, hp1, …`). The domain is at most `{"h": "positive"}`, the only
constraint accepted (l.116-117). Depth positivity is the claim kind `positive_depth_under_cfl`:

- it is checked by `depth_positivity_exact` (equivalent, E) and `depth_positivity` (float, N), for shallow water
  and three points only (l.123-125, l.604);
- its key is `riemann.cfl` (l.467).

docs/systems.md l.36-45 gives the exact check:

- it certifies one induction step under g > 0, h_j > 0 and λ(|u_j| + sqrt(g h_j)) ≤ c at the three stencil cells;
- it keeps z_j = λ sqrt(g h_j) as a variable with only z_j > 0;
- each coefficient of h_i^{n+1} = Σ c_j h_j is shown ≥ 0 by an exact LP Farkas certificate;
- REFUTED needs an exact positive stencil state within the bound whose step gives h ≤ 0;
- a wet/dry domain is NOT_APPLICABLE.

The CFL there is the state CFL, not PyClaw's ν.

| Claim | Verifier verdict at the time of the proposal | Why |
|---|---|---|
| "In real arithmetic PyClaw's HLL step keeps h > 0 under exact CFL ≤ 1" (state CFL, which equals PyClaw's ν for HLL by section b) | **UNKNOWN** at the time: no Lean citation of section f's theorem existed, and the LP check cannot express the speeds (gaps 1-3). **Superseded:** the verifier now cites `pyclaw_hll_depth_pos` and returns VERIFIED for the pinned HLL flux | At the time, VERIFIED needed either a compiled `pyclaw_hll_depth_pos` / `hll_speed_le_state` cited, or the exact check to accept the HLL flux. The first now exists. It covers one step in real arithmetic, with positive input depths, g > 0, λ > 0 and state CFL ≤ 1. It does not cover other fluxes or rounded binary64 updates ([docs/systems.md](../../docs/systems.md)) |
| the same at CFL ≤ 1/2 | UNKNOWN, same reasons | the weight form is easier but not simpler for the LP: same square roots |
| "PyClaw's Roe step keeps h > 0 under CFL ≤ 1" | **REFUTED** once a Roe spec can be stated: R3 is an exact positive 3-cell stencil state, (49, 289, 961), u = (-155/2, -155/2, 31/2), λ = 2/189, at state CFL exactly 1, with h'_1 = -121/400. The run replays through the vendored solver (the test does this) | the cells i-1, i, i+1 of R3 give the same h'_1 as the periodic run, because h'_1 reads only interfaces 1/2 and 3/2. D is a second stencil, (1, 49, 289), u = (-102, -102, 51/2), λ = 1/109 |
| "… under CFL ≤ 1/2" (Roe) | REFUTED by R2 at wave CFL ν = 1/2, where the state CFL is 6760/6529 > 1 and h'_0 < 0. R2 reaches h'_0 = 0 at state CFL ≈ 0.9013. State CFL ≤ 1/2 was NOT COVERED (not searched at the time) | the verifier's CFL is the state CFL, so the claim must say which one |
| HLL positivity with a dry cell, h ≥ 0 | NOT_APPLICABLE (domain must be h > 0) | section d: PyClaw returns NaN there, so no depth claim survives a dry cell |
| "HLL is positively conservative" ([L02] p.329, from [122]) | UNKNOWN: [122] proves it for the Euler equations only, and states no CFL number (section e) | section b is the shallow-water proof |

Gaps, without inventing spec keys:

1. **Square roots of sums.** The HLL and Roe fluxes use cbar = sqrt(g(h_l + h_r)/2) and sqrt(h_l), sqrt(h_r) inside
   ubar. The exact check keeps only z_j = λ sqrt(g h_j) > 0 per cell. λ·cbar would have to be a fresh variable with
   (λ cbar)² = (z_l² + z_r²)/2, a quadratic relation. A linear Farkas certificate forgets it, and without it the
   bound |s| ≤ max(|u| + c) (section b's lemma) is not derivable. A weaker-hypothesis certificate might therefore
   fail where the claim is true (UNKNOWN, not wrong).
2. **min/max speed selection.** s1 and s2 are minima and maxima of four expressions, and the fluctuations split on
   the sign of each speed. This is many sign cells, as |x| already is (Rusanov has 32). Whether
   `scheme.numerical_flux` accepts `min`/`max` at all is UNVERIFIED; we did not check the expression syntax.
3. **Writing the spec.** Whether a Roe or HLL shallow-water spec can be written in today's format, as a
   `numerical_flux` in hL, mL, hR, mR, is UNVERIFIED and NOT COVERED here. Any new spec goes outside `schemes/`
   (for example `specs/`), and no new keys are proposed here.
4. **CFL definition.** The verifier's bound is the state CFL. PyClaw's is λ max|s|. In real arithmetic they coincide
   for HLL on a periodic grid. For Roe the state CFL is the larger, so a Roe REFUTED under the state CFL is also a
   refutation at an accepted PyClaw step (R3: cflmax 181/189). The converse needs PyClaw's ν, which is not a spec quantity.
5. **Dry states** are NOT_APPLICABLE by design, and section d's NaN behaviour is outside every claim kind.
6. **The empirical check** (`depth_positivity`, systems.md l.55-60) runs the dam break and a near-dry double
   rarefaction for the spec's own scheme. Running it on PyClaw's Roe and HLL is NOT COVERED: no spec exists.

NOT COVERED overall:

- a positivity guarantee at ν > 1;
- order 2 (limiters) for shallow water;
- the f-wave solver;
- entropy fixes;
- 2D;
- the hu component (momentum has no sign constraint);
- any claim about convergence.

## Open questions

**Resolved for one Roe step.** With positive input depths alone, [ROE_CFL.md](ROE_CFL.md) gives negative
depth at arbitrarily small positive state CFL. If every exact interface solution is wet,
[ROE_WET.md](ROE_WET.md) proves strict positivity at state CFL ≤ 1/2. In R2, cell 0 reaches zero depth at
state CFL ≈ 0.9013. At wave CFL 1/2 its depth is negative and the state CFL is 6760/6529 > 1.

**Resolved for two Roe steps.** Use the first-order Roe update in real arithmetic with
`efix = False`, g = dx = 1, no sources and no capacity scaling. Start on a finite periodic
grid with positive depths and every exact fan wet, including the closure.
Choose each dt ≥ 0 with state CFL ≤ 1/2 on that step's own input. Only the initial fans
must be wet. The [examples in ROE_STEPS.md](ROE_STEPS.md#loss-of-wetness-at-arbitrarily-small-cfl)
show that an exact fan can become dry after one step at arbitrarily small positive state CFL.
Yet the [hand proof in ROE_HALF.md](ROE_HALF.md) shows that every cell depth stays strictly
positive through two steps on every such grid.

**Three cells and three steps are separately minimal for loss of positivity.** Under the same
assumptions, the [hand proof in ROE_TWO_CELLS.md](ROE_TWO_CELLS.md) gives strict positivity
on one or two cells for every finite number of steps. Thus smaller grids cannot fail, and
the two-step result excludes earlier loss on any grid. A floating-point search suggested
the three-cell data in [ROE_LATER.md](ROE_LATER.md). The [interval certificate](roe_later.py) puts
the depth at cell index 1 in [−0.029, −0.028] after the third Roe step. For the same initial data
and prescribed dt = (1/11, 1/13, 1/24), [HLL keeps all depths positive](ROE_LATER.md#hll-on-the-same-schedule).
Each solver has state CFL strictly below 1/2 on each of its own three inputs.
We make no claim that failure occurs at every smaller CFL bound. The minimality result
concerns the updates alone and gives no time-step controller guarantee.

**One adaptive call reaches the same Roe failure.** [ROE_CONTROLLER.md](ROE_CONTROLLER.md)
shows by hand with the interval certificate that the pinned loop selects and accepts those
three Roe steps in real arithmetic. It tests wave CFL. The state CFL bound is separate.
In the binary64 replay Roe returned negative depth at the target. With the same settings HLL
reached it in four steps and kept all depths positive.
[ROE_OUTPUTS.md](ROE_OUTPUTS.md) bounds the one-call depth threshold in real arithmetic
and shows that prescribing an extra target at 41/400 changes the final Roe depth in cell 1
at 41/200 from negative to positive. These results give no floating-point guarantee or
Lean proof.

**Other questions from the original proposal.** The HLL spec now exists. The LP check returns
`UNKNOWN` on division by a square root ([docs/systems.md](../../docs/systems.md)).

- Does the gap-1 relation make the LP check fail on HLL, or would z_j alone already suffice for a weaker bound
  (e.g. ν ≤ 1/2 with the max over the stencil)?
- What does [122] prove, under what CFL? **Answered** (CITED, section e): for the Euler equations, HLLE keeps density
  and internal energy positive with the speeds (4.5), if no vacuum forms (p.282), or under the weaker speed
  conditions (4.9) (p.283). The proof states no CFL number.
