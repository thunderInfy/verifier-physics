# Variable Δt: primary-source theorem quotes (H7, adaptive Clawpack run)

Written 2026-12-18. Reading and quoting only. The coverage question at the end was settled on 2026-12-22: a route that cites
[OS] Theorem 3 is built (section "Coverage proposal").

The run in question is the adaptive Clawpack setup of CONVERGENCE_SCOPE.md §3 ("Variable Δt"):
tests/fixtures/clawpack/setup_variable_step.py, Riemann data u0 = −1 for x ≤ 0, 1 for x > 0 on [−1, 1], 200 cells
(Δx = 0.01), Godunov flux for Burgers (efix on, order 1, no limiter, Python kernel), extrapolation at both ends,
t_end = 0.5, cfl_desired 0.9, cfl_max 1.0, 60 accepted steps (1 rejected), k_− ≈ 0.005, k_+ ≈ 0.009. The H7v row
gives, exactly on the logged accepted steps, max c_n ≈ 9/10 and max c_n* ≈ 0.90000000000000013 (c_n = Δt_n/Δx·s_n,
s_n the largest |f'| on the step's values; c_n* = Δt_n/Δx·s_0*, s_0* = ‖u0‖∞ = 1 for Burgers), all < c_mono = 1.
[V] (Vila 1994) does not cover it, because (1.8) in 1D asks for max c_n* < 1/2.

The question: is there a cited convergence theorem for variable Δt at CFL ≤ 1 in 1D? We read four candidates. Quotes
are verbatim up to typesetting: Greek letters and sub/superscripts are rewritten, and line breaks and hyphenation are
removed. Displayed formulas are as printed, except where a note says otherwise. Labels: [OS] Osher-Sanders 1983, [Sa]
Sanders 1983, [CCL] Cockburn-Coquel-LeFloch 1994, [CM] Crandall-Majda 1980 ([CM] as in CONVERGENCE_SCOPE.md §2). [S] in
CONVERGENCE_SCOPE.md is Şabac, not Sanders. Textbooks were not needed and were not consulted.

Access: the AMS copies of [OS], [Sa] and [CM] return HTTP 403 to this machine, and archive.org cannot be reached from
it. On 2026-12-18 we read the full texts as OCR text through `office extract` of the Wayback copies (URLs below). On
**2026-12-22** we read them on **page images** of scans: [CM] and [Sa] in full, [OS] on pp. 321-322 and 325-332. Every
passage and formula quoted below from these three was checked there. [CCL] was read from the page images of a scanned
copy.

Corrected on 2026-12-22 from the page images: [OS] (3.20), (3.23), (4.5)-(4.7), flux (A)'s "t ≥ t_0" and the names 𝒞^n
and w_0; [Sa] (2.4) (≤, with separate w, z in its two terms), (2.7), the order of the u_0 class, the balls B^n_{j,k} in δ and
Theorem IV; [CM] Theorem 1's "bounded t ≥ 0" (we had t > 0), (1.2) (≤) and (1.10). No conclusion below changes.

## [OS] S. Osher and R. Sanders, 1983

S. Osher and R. Sanders, "Numerical approximations to nonlinear conservation laws with locally varying time and space
grids", Math. Comp. 41 (1983), no. 164, 321-336.

- URL read: https://web.archive.org/web/2023id_/https://www.ams.org/journals/mcom/1983-41-164/S0025-5718-1983-0717689-8/S0025-5718-1983-0717689-8.pdf
  (the AMS original, same path on www.ams.org, returns 403).
- Access: **full text** in OCR (2026-12-18); pp. 321-322 and 325-332 **read on page images, 2026-12-22**. That covers
  everything quoted here. Pages 323, 324 and 333-336 (the rest of Theorem 3's proof is there) were read in OCR only.

Abstract (p. 321): "An explicit time differencing technique is introduced to approximate nonlinear
conservation laws. This differencing technique links together an arbitrary number of space regimes containing fine
and coarse time increments. Previous stability requirements, i.e. the CFL condition, placed a global bound on the size
of the time increments. For scalar, monotone, approximations in one space dimension, using this variable step time
differencing, convergence to the correct physical solution is proven given only a local CFL condition."

§3 (p. 326-327). The flux functions: "(A) The Godunov scheme [6]. Here the true solution to the Riemann initial value
problem is computed and evaluated at x = x_{j−1/2}, t ≥ t_0 for t − t_0 small." with (3.14) h_f(u_j, u_{j−1}) =
f(w(x_{j−1/2}, t_0^+)); (B) Engquist-Osher (3.16); (C) Lax-Friedrichs (3.17). For a time grid with Δt^n = t^{n+1} − t^n
(p. 327): "The analogues of Theorem 1, Theorem 2 and Remark 1 above can be proven [14], [15] under the restriction:
(3.20) max_j (Δt/|Ω_j^Δ|) ∫_{∂Ω_j^Δ} (∂/∂u̲)(h_{F·n})(x, t, ū, u̲) ds ≤ 1. (For F explicitly independent of x, t, the
condition need only be checked for all u contained in the convex hull of the initial data. For nondifferentiable but
Lipschitz continuous flux functions, the derivative may be replaced by the Lipschitz constant.) This global
restriction, (3.20), is what we shall remove below by using local explicit time discretization." Here u̲ is the trace
from inside the cell Ω_j^Δ and ū the one from outside (p. 325), so (3.20) bounds the numerical flux's derivative in its
inner argument, integrated over the cell's boundary.

§3.2 (p. 328), the local scheme: "𝒞^n is any subset of the integers (possibly dependent on n)"; points in 𝒞^n take the
whole step Δt^n, the others M substeps σ_k Δt^n with "{σ_k}_{k=1}^M ... a sequence of positive numbers such that
Σ σ_k = 1"; λ_j^n = Δt^n/Δx_j. "We note that if j − 1, j and j + 1 all belong to 𝒞^n the algorithm reduces to (3.23)
u_j(t^{n+1}) = u_j(t^n) − λ_j^n Δ_+ h_f(u_j(t^n), u_{j−1}(t^n))." So with 𝒞^n = ℤ for every n, the scheme is the usual
explicit update with one Δt^n per step, varying from step to step. That is our run's update (Δ_+ the forward
difference in j, h_f(right, left) the argument order of [OS]).

§4 (p. 330), the setting of Theorem 3: "We shall restrict our attention to the equation (4.1) ... where w(x, t) is a
scalar, f(w) is locally Lipschitz continuous and the initial data are in the space L∞ ∩ L1 ∩ BV." "The superscript Δ on
u^Δ(x, t) denotes a measure of grid refinement, Δ = max_{j,n}(Δx_j, Δt^n)." "Throughout this section, we assume that
the numerical flux function, h_f(u_1, u_2), is monotone, (that is, h_f is nonincreasing in u_1 and nondecreasing in
u_2), locally Lipschitz continuous in both u_1 and u_2 and consistent (that is, h_f(u, u) = f(u))." Since h_f takes
(right, left), these monotonicity directions are the standard ones.

**Theorem 3** (§4, p. 331): "Let u^Δ(x, t) be defined by (4.2), (4.3) and (4.4). Further assume that a local CFL type of
restriction is satisfied. That is, (4.5) Λ_j^{n+η_k} [(h_f(u, v_1) − h_f(u, v_2))/(v_1 − v_2) − (h_f(v_1, w) −
h_f(v_w, w))/(v_1 − v_2)] ≤ 1, for all u, w, v_1, v_2 between the values of u_{j+1}^{n+η_k}, u_j^{n+η_k},
u_{j−1}^{n+η_k} and Λ_j^{n+η_k} is defined by (4.6) Λ_j^{n+η_k} = Δt^n/Δx_j if j or j ± 1 ∈ 𝒞^n, σ_{k+1}Δt^n/Δx_j
otherwise. Then, the lim_{Δ↓0} u^Δ(x, t) exists in L1_loc(ℝ) on any bounded strip [0, T], and this limit is the entropy
satisfying solution of (4.1)."

In (4.5) the page prints "h_f(v_w, w)". We read v_w as a misprint for v_2: the proof (Fact I, (4.13), p. 332) uses (4.5)
with h_f(v_2, w). The bracket is a difference of two quotients. Since h_f is nonincreasing in its first argument, it
equals the sum of their absolute values.

Remark 2 (p. 331, **a remark, outside the theorem**): "For the numerical flux functions A, B and C (see Eqs. (3.14),
(3.16) and (3.17), resp.), the restriction (4.5) above reduces to (4.7) Λ_j^{n+η_k}|f'(u)| ≤ 1, for all u between the
values of" the same three neighbours.

From the proof (p. 331): (4.8.1)-(4.8.4), (4.8.4) reading ‖u^Δ(·, t^n + τ) − u^Δ(·, t^n)‖_{L1(ℝ)} ≤ C_4(τ + Δ); "At t =
0, (4.8.1) through (4.8.3) are valid for all Δ > 0 if w_0(x) ∈ L∞ ∩ L1 ∩ BV and if u^Δ(x, 0) is defined by averaging"
(w_0 is the initial value in (4.1)).

**Hypothesis on the time steps.** Inside the theorem: Δt^n varies with n, and only the local CFL bound (4.5) restricts
it, from above. No fixed ratio, no lower bound on Δt^n and no bound of Δt^n/Δx_j from below. Refinement is Δ → 0,
which sends both Δx_j and Δt^n to 0.

**1D CFL constant, Godunov flux of Burgers (our derivation from Remark 2).** On a uniform grid with 𝒞^n = ℤ,
Λ_j^{n+η_k} = Δt^n/Δx, and (4.7) reads (Δt^n/Δx)|u| ≤ 1 for u between u_{j−1}^n, u_j^n, u_{j+1}^n. The worst j
gives (Δt^n/Δx)·max_j |u_j^n| ≤ 1, which is H7v's local c_n ≤ 1 (for Burgers, s_n = max |u| over the step's values).
**Constant 1, local, per step.** The run has max c_n ≈ 9/10, which meets it.

**Other hypotheses vs H-rows.** f locally Lipschitz: H1 (f = u^2/2). h_f monotone: H5 (H7v checks c_n < c_mono = 1 per
step, H5's range). h_f locally Lipschitz: H4. Consistent: H3. That the run computes this h_f: H9. Data in L∞ ∩ L1 ∩
BV, initialised by cell averaging (stated in §4 and in the proof, not in the theorem's text): H10. Whole line ℝ: H11.
The family Δ → 0 with (4.5) holding for every member: class (c), as for the fixed run.

## [Sa] R. Sanders, 1983

R. Sanders, "On convergence of monotone finite difference schemes with variable spatial differencing", Math. Comp. 40
(1983), no. 161, 91-106.

- URL read: https://web.archive.org/web/2023id_/https://www.ams.org/journals/mcom/1983-40-161/S0025-5718-1983-0679435-6/S0025-5718-1983-0679435-6.pdf
  (the AMS original returns 403).
- Access: **full text**, all 16 pages **read on page images, 2026-12-22** (first read in OCR, 2026-12-18).

The brief asked only whether [Sa] says anything about time steps. It does: its explicit-scheme theorem (Theorem III)
has a variable Δt^n.

§2.1 (p. 92): "To simplify the analysis we restrict ourselves to two space dimensions. We lose no generality by doing
this." The flux is "locally Lipschitz continuous in both arguments" and (2.2): F_i(x, y) nonincreasing in x,
nondecreasing in y, F_i(u, u) = f_i(u); the update (2.1) uses (1/Δx_j)Δ_x^+ F_1(u_{j,k}, u_{j−1,k}), so x is the right
state. T_δ is the cell average operator (2.3). "Throughout this paper we assume u_0(x) ∈ L1 ∩ L∞ ∩ BV".

Time (p. 93): "We may also discretize in time. Define Δt^n = |t^{n+1} − t^n| and partition ℝ^2 × ℝ_+ as follows: ...
As a measure of refinement call δ = max_{j,k,n}(diam(B^n_{j,k}))", with B^n_{j,k} the smallest ball containing the
space-time cell Ω^n_{j,k} (our reading, from p. 92's B_{j,k} for Ω_{j,k}). D_t(v_δ(x, t)) = Δ_t^+ u^n_{j,k}/Δt^n.

CFL (p. 93): "The explicit difference scheme poses a technical difficulty not yet encountered. The method of lines and
the fully implicit difference scheme both have infinite domains of dependence. The explicit scheme does not. We
therefore must attach an additional restriction on the size of the ratios, Δt^n/Δx_j and Δt^n/Δy_k to guarantee that
the numerical domain of dependence contains the domain of dependence of the differential equation. This restriction is
commonly called the CFL condition. Define Λ^x = max_{j,n}(Δt^n/Δx_j), Λ^y = max_{k,n}(Δt^n/Δy_k) and for −‖u_0‖_{L∞} ≤
x, y, w, z ≤ ‖u_0‖_{L∞} define H_i^{w,z}(x, y) = |F_i(x, w) − F_i(y, w)| + |F_i(z, x) − F_i(z, y)| for i = 1, 2. The CFL
condition is equivalent to requiring that (2.4) Λ^x H_1^{w_1,z_1}(x, y) + Λ^y H_2^{w_2,z_2}(x, y) ≤ |x − y|."

The page prints ≤ in (2.4). In §2.2 (p. 94), whose examples are written in one space variable, the Lax-Friedrichs flux
satisfies it with equality: "ΛH^{w,z}(x, y) = Λ/2(2/Λ|x − y|) = |x − y|". That is under "(2.7) Λ|f'(u)| ≤ 1 for all
|u| ≤ ‖u_0‖_{L∞}" with Λ = max_{j,n}(Δt^n/Δx_j). §2.2 also shows that Engquist-Osher (2.8) satisfies (2.4). Godunov's
flux is not among its examples.

**Theorem III** (p. 93): "(Explicit difference scheme.) Suppose (2.4) is satisfied uniformly as positive δ tends to 0.
Then the solutions of the difference scheme (2.5) D_t(v_δ(x, t)) + D_x(F(v_δ(x, t^n))) = 0, v_δ(x, 0) = T_δ(u_0)(x)
converge in L∞(L1(ℝ^2); [0, T]), as positive δ tends to 0, to the unique entropy satisfying solution of (1.1)."

Theorem IV (p. 93, rate): "Let v_δ(x, t) be obtained from the schemes of Theorem I, Theorem II or Theorem III. Then for
T ≥ t_1 ≥ t_0 ≥ 0 we have ‖u(x, t_1) − v_δ(x, t_1)‖_{L1(ℝ^2)} ≤ ‖u(x, t_0) − v_δ(x, t_0)‖_{L1(ℝ^2)} + K√δ, where u(x, t) is
the unique entropy satisfying solution of (1.1). K depends linearly on the variation of the initial data and
|t_1 − t_0|."

**Hypothesis on the time steps.** In the theorem: Δt^n varies with n (the time grid of p. 93), bounded above only,
through Λ^x = max_{j,n} Δt^n/Δx_j in (2.4). No lower bound; refinement is δ → 0 (δ includes Δt^n).

**1D CFL constant, Godunov flux of Burgers (our derivation).** 1D is read from "We lose no generality by doing this"
(p. 92): drop the y terms. The proofs support this reading: for the explicit scheme "we restrict ourselves to one space
dimension to obtain the estimates of Proposition 3.1. The extension to higher dimensions is similar to the proofs in
Section 4.1" (§4.2, p. 99), and Theorem IV's proof says "We again lose no generality assuming d = 1" (p. 104). The
theorems and (2.4) are printed for ℝ^2 only. Sanders' F_1(x, y) is F_G(y, x), with F_G(u_L, u_R) = max(f(max(u_L, 0)), f(min(u_R, 0))),
f = u^2/2 (the link's GODUNOV_BURGERS in physverify/solvers/clawpack.py). Almost everywhere |∂F_G/∂u_L| ≤ max(u_L, 0)
and |∂F_G/∂u_R| ≤ max(−u_R, 0), so H^{w,z}(x, y) = |F_G(w, x) − F_G(w, y)| + |F_G(x, z) − F_G(y, z)| ≤ ∫ over [y, x]
of (max(−s, 0) + max(s, 0)) ds = ∫ |s| ds ≤ M|x − y|, M = ‖u_0‖∞. The bound is approached: with w = z = 0 and 0 < y <
x ≤ M, F_G(0, ·) = 0 on the positives and F_G(s, 0) = s^2/2, so H^{0,0}(x, y) = ((x + y)/2)|x − y|, and x + y → 2M.
So (2.4) ⇔ Λ^x·‖u_0‖∞ ≤ 1 ⇔ max_n Δt^n/Δx · s_0* ≤ 1, i.e. **max c_n* ≤ 1: constant 1**, in H7v's starred form.
The run: max c_n* ≈ 0.90000000000000013 ≤ 1 (H7v checks c_n* < 1 exactly at every logged accepted step). The fixed
run's max c_n* ≈ 0.50000000000000044 meets it as well.

**Other hypotheses vs H-rows.** F monotone (2.2.1-2): H5. F locally Lipschitz: H4. F(u, u) = f(u): H3. The run computes
F: H9. Explicit one-step conservative update (2.5): H2, H8. u_0 ∈ L1 ∩ L∞ ∩ BV, initial values T_δ(u_0) = cell averages:
H10. Posed on all of ℝ^2 (ℝ in our 1D reading): H11. "(2.4) ... uniformly as positive δ tends to 0": class (c) (one
run is one δ; for that run, (2.4) is decided by H7v as above).

## [CCL] B. Cockburn, F. Coquel and P. LeFloch, 1994

B. Cockburn, F. Coquel and P. G. LeFloch, "An error estimate for finite volume methods for multidimensional
conservation laws", Math. Comp. 63 (1994), no. 207, 77-103.

- URL read: https://www.math.umd.edu/~tadmor/references/files/Cockburn_Coquel_LeFloch_FV_MathComp94.pdf (a scan).
- Access: **full text**, read from the page images (its OCR layer is partly garbled).

§2 (p. 80): "Let t_n = nτ, n = 0, 1, ..., be a uniform mesh for the discretization of ℝ_+". "We assume the following
conditions on τ and T_h: (2.1) h/γ ≤ τ ≤ γh, and (2.2) h_K/ρ_K ≤ σ for all K ∈ T_h, where γ ≥ 1 and σ > 0 are
independent of h." p_K = Σ_{e⊂∂K} |e| is the perimeter of K.

(2.7), p. 81: "To guarantee the stability of the method, the Courant-Friedrichs-Levy number ν must be less than 1:
(2.7) ν = sup (τ p_K/|K|) |N_{e,K}·(df/du)(u)| ≤ 1, where the supremum is taken over all elements K, all faces e, and
all values u under consideration."

**Theorem 2.1** (p. 83): "Let u be the entropy solution to problem (1.1)-(1.2) with an initial data u_0 ∈ BV(ℝ^d) ∩
L∞(ℝ^d). Let u^h be the approximate solution defined by the (possibly high-order accurate) finite volume method (2.4),
(2.6). We assume that the conditions (2.1)-(2.3), (2.5), (2.7) and (2.15)-(2.19) hold. Then for all time t and any
positive scalars A and B with B large enough (i.e., larger than the maximum speed in the scheme), the following error
estimate holds: [estimate not quoted: an L1 bound on A_t with terms in h^{1/4} and h^{min{α, 1−β}/2}; the norm
subscripts are not read exactly] where A_t = {|x| ≤ A − tB} is a domain of influence/dependence". For monotone
two-point fluxes the constants C_1 = C_2 = 0 in (2.14)-(2.19) (p. 82), and the text after the theorem says the rate is
O(h^{1/4}) in L1.

Remark (p. 83, **outside the theorem**): "We emphasize that the uniformity of the time-discretization has been assumed
for the sake of simplicity. Theorem 2.1 remains true for nonuniform time-discretizations satisfying the standard
restrictions. ... The triangulations T_h themselves could also depend upon t_n, as is necessary for mesh refinement
techniques." The "standard restrictions" are not stated.

**Hypothesis on the time steps.** In the theorem: a fixed τ (uniform t_n = nτ), bounded above and below by (2.1),
h/γ ≤ τ ≤ γh. Variable τ only in the remark, under unstated restrictions.

**1D CFL constant (our reading, as in CONVERGENCE_SCOPE's [V] table).** In d = 1, |K| = Δx, a face is a point with
|e| = 1 (counting measure), so p_K = 2 and |N_{e,K}·f'(u)| = |f'(u)|. (2.7) reads 2τ max|f'|/Δx ≤ 1, i.e. λ·max|f'| ≤
1/2: **constant 1/2**, like [V] (1.8). The run's max c_n* ≈ 0.9 > 1/2 fails it; the fixed run (≈ 0.50000000000000044)
fails it by the float excess, as for [V].

**Other hypotheses vs H-rows.** (2.5a) conservation: H2. (2.5b) consistency: H3. Locally Lipschitz flux: H4. Monotone
two-point flux, for (2.15)-(2.19) with C_1 = C_2 = 0: H5. (2.1)-(2.3) mesh regularity: a uniform 1D grid, read from the
setup. u_0 ∈ BV ∩ L∞ (no L1: the estimate is local on A_t): H10's L∞ and BV parts. Initial projection P_h(u_0) (2.6a):
H10's cell averages. Whole ℝ^d: H11, but the estimate is on the bounded set A_t, so a finite window could be covered by
a cone argument. None of this helps the run, which fails (2.7) and has a variable τ.

## [CM] M. G. Crandall and A. Majda, 1980

M. G. Crandall and A. Majda, "Monotone difference approximations for scalar conservation laws", Math. Comp. 34
(1980), no. 149, 1-21.

- URL read: https://web.archive.org/web/2023id_/https://www.ams.org/journals/mcom/1980-34-149/S0025-5718-1980-0551288-3/S0025-5718-1980-0551288-3.pdf
  (the AMS original returns 403).
- Access: **full text**, all 21 pages **read on page images, 2026-12-22** (first read in OCR).
  CONVERGENCE_SCOPE.md section 3 matches Theorem 1 with H1-H11.

Introduction (p. 1-2): "For notational simplicity in the sequel we restrict the presentation to the case N = 2 for the
most part. The corresponding definitions and results for the general case will be clear from this." With "the standard
notations λ^x = Δt/Δx, λ^y = Δt/Δy": "(We are ignoring λ^x, λ^y dependence for the moment, as these quantities will
typically be fixed.)" (p. 2)

**Theorem 1** (p. 3): "Suppose u_0 ∈ L1(ℝ^2) ∩ L∞(ℝ^2) and a ≤ u_0 ≤ b a.e. Let (0.2) be a consistent
conservation-form difference approximation to (0.1)(i) which is monotone on [a, b] and which has Lipschitz continuous
numerical fluxes g_i, i = 1, 2. Let u^Δt be given by (0.2), (0.6), (0.7). Then as Δt → 0 with λ^x, λ^y fixed, u^Δt
converges to S(t)u_0 in L1(ℝ^2) uniformly for bounded t ≥ 0. More precisely, (0.8) lim_{Δt→0} sup_{0≤t≤T} ∬_{ℝ^2}
|u^Δt(x, y, t) − S(t)u_0(x, y)| dx dy = 0 for each T > 0."

§4 (p. 15): "The ratios λ^x, λ^y will be held constant (so Δx, Δy depend on ℓ)." §5 (p. 17): "because λ^x, λ^y are
fixed, it is easy to see that there is a c_0 > 0 such that if u_0 vanishes for |x| + |y| ≥ R, then (5.2) u^Δt = 0 for
|x| + |y| ≥ R + c_0 + c_0 t".

CFL, §1 (p. 4-6): the Lax-Friedrichs scheme "is also monotone on [a, b] provided that the C.F.L. condition (1.2) λ^x
max_{a≤u≤b} |f'(u)| ≤ 1 holds". "The last scheme we mention for N = 1 is Godunov's method. Here we consider only the case
in which f'' > 0", (1.10) u_j^{n+1} = u_j^n − λ^x Δ_+^x g(u_{j−1}^n, u_j^n) with g given by (1.11). "Provided that, as we now
assume, (1.2) holds", the exact solution's average on cell j after Δt depends only on u_{j−1}^n, u_j^n, u_{j+1}^n, and from
that [CM] concludes, a few lines later, that the scheme is monotone (p. 6).

**Hypothesis on the time steps.** λ^x = Δt/Δx **fixed**, in the theorem ("as Δt → 0 with λ^x, λ^y fixed").

**1D CFL constant, Godunov of Burgers.** (1.2) with [a, b] = [min u_0, max u_0]: λ·max|u_0| ≤ 1, **constant 1**
(stated by [CM] for f'' > 0, which Burgers meets). For the variable run, no λ is fixed, so Theorem 1 does not apply.

**Other hypotheses vs H-rows.** Consistent: H3. Conservation form: H2. Monotone on [a, b]: H5 with H6. Lipschitz
numerical flux: H4. u_0 ∈ L1 ∩ L∞: H10. ℝ^N: H11. Fixed λ: H7. This is the theorem the fixed run already cites.

## Summary

| candidate | variable dt in theorem? | λ hypothesis | 1D CFL constant (Godunov, Burgers) | other hypotheses vs H-rows | usable for cfl 0.9 |
|---|---|---|---|---|---|
| [OS] Thm 3 | yes: Δt^n varies with n (and locally in space, via 𝒞^n) | bounded above only, locally, per step: (4.5) (for Godunov, Remark 2's (4.7) Λ_j^n\|f'(u)\| ≤ 1 on neighbouring values); no lower bound; Δ = max(Δx_j, Δt^n) → 0 | 1, local: max_j c_n ≤ 1 per step, H7v's c_n (run: ≈ 0.9) | H1, H3, H4, H5, H9 as for the fixed run; L∞ ∩ L1 ∩ BV data by cell averaging (§4, not inside the theorem): H10; whole line: H11; the family Δ → 0: (c) | yes, for Riemann data: built 2026-12-22 (H10's L1 reduction argued, H11 with the logged step count) |
| [Sa] Thm III | yes: Δt^n = \|t^{n+1} − t^n\| | bounded above only: Λ^x = max_{j,n} Δt^n/Δx_j in (2.4), "uniformly as δ → 0"; no lower bound | 1, global: (2.4) ⇔ max c_n* ≤ 1, H7v's starred form (run: ≈ 0.90000000000000013) | H2-H5, H8, H9; L1 ∩ L∞ ∩ BV data, T_δ cell averages: H10; ℝ^2 (ℝ, our 1D reading of "We lose no generality"): H11; uniformity in δ: (c) | the same reductions would serve; not built, [OS] is the one cited |
| [CCL] Thm 2.1 | no (uniform t_n = nτ); a remark says it "remains true for nonuniform time-discretizations satisfying the standard restrictions", unstated | τ bounded above and below, (2.1) h/γ ≤ τ ≤ γh | 1/2 (p_K = 2 in 1D, (2.7)) | H2-H5; BV ∩ L∞ (no L1, local estimate on A_t): H10; mesh (2.1)-(2.3): the uniform grid | no (0.9 > 1/2; τ fixed in the theorem) |
| [CM] Thm 1 | no | fixed λ^x | 1 ((1.2), λ max\|f'\| ≤ 1 on [a, b]) | H2-H6, H10, H11; fixed λ: H7 | no (the run has no fixed λ) |

## Does a cited theorem cover the run?

Yes, since 2026-12-22, for Riemann data and with argued steps: [OS] Theorem 3. Two primary sources cover the time-step part at CFL 1: [Sa] Theorem III, whose CFL condition (2.4) for
the Godunov flux of Burgers is max c_n* ≤ 1, decided exactly by H7v's starred form, and [OS] Theorem 3, whose local
condition is H7v's c_n ≤ 1 per step (via Remark 2, a remark, for the reduction to |f'|). Neither asks for a fixed λ or
a lower bound on Δt^n, so a short clipped final step does not matter, unlike [V] (1.11). Both require u_0 ∈ L∞ ∩ L1 ∩
BV on the whole line with cell-average initial values. The run's Riemann data (−1, 1) are not in L1, and the run has a
finite domain with extrapolation boundaries. For the fixed run the link closes that gap with H10's argued reduction
(H10_REDUCTION.md, cones at fixed λ) and H11's `bc_certificate` (N = T/Δt). For the variable run the convergence report
does the same in its second route: H11 with N = the logged accepted steps, and H10 by the comparison in H10_REDUCTION.md,
"Unequal time steps". The report then says COVERED through [OS] Theorem 3. The link on its own still says NOT COVERED: it
decides the fixed-step theorem, and it runs nothing, so it has no step log.
The reading also has a limit: [Sa] prints its theorems for ℝ^2, and our 1D reading rests on its "We lose no generality by
doing this" and on its proofs, which are partly written in 1D (section [Sa]).

## Coverage proposal (2026-12-18; replaced by a built route, 2026-12-22)

**Status.** Built, with [OS] Theorem 3 in place of [Sa] Theorem III: `os_route` in physverify/solvers/clawpack.py and
`with_os_route` in physverify/spec/convergence.py. The reasons are in VARIABLE_DT_STATEMENT.md. Item by item: 1 built; 2 built;
3 **outdated**, corrected in place below; 4 replaced ([OS] is cited, [Sa] is not used); 5 built with [OS]'s local bound, plus the
global bound that the reduction needs. The text below is the proposal as written, except item 3. It is kept as a record.

1. **H11 for a variable step.** The `bc_certificate` proof (physverify/solvers/hypotheses.py, module docstring) counts
   steps. It asks that each step update cell i from cells i − 1, i, i + 1 by the same floating-point operations at
   every cell, and nowhere that Δt be the same from step to step. Within one step of the variable run every cell
   uses that step's Δt_n, so the proof carries over with N = the number of logged accepted steps, read from the H7v
   step log, in place of T/Δt. The run: N = 60 ≤ 100 constant cells on each side of x0 = 0, so CERTIFIED. To check
   when it is built: that a rejected attempt leaves q unchanged (the step is redone from the saved state), so that
   only accepted steps count. H7v already assumes this ("their result was thrown away").
2. **H10's reduction for one run.** H10_REDUCTION.md step 1 (the certificate) and steps 3, 5 and 6 do not use Δt.
   Step 6's L1 contraction holds step by step for each Δt_n at which the step is monotone (c_n ≤ 1, from H7v). Both
   cones are computed as now, with N from the log. Scheme cone: N·Δx = 60 · 1/100 = 0.6. PDE cone: max|f'|·T = 1 · 1/2
   = 0.5. Both lie inside [−1, 1] on each side of x0 = 0. Then `data_class` can be decided for the variable run, as
   it is for the fixed run: L∞ and BV exactly, L1 argued.
3. **Step 2 of the reduction needs a family hypothesis.** *Corrected 2026-12-22: it does not need N_h·Δx_h bounded. A weighted
   comparison of the two runs uses only ΣΔt_n = T (H10_REDUCTION.md, "Unequal time steps"). PyClaw's steps keep N_h·Δx_h bounded
   anyway for Riemann data with `dt_max`, `cfl_desired` and the output times fixed (VARIABLE_DT_STATEMENT.md, C2). The family
   does need a condition for the finite domain, T·M/`cfl_desired` < the distance from x0 to each end (C3), which the route
   checks. The old text:* It fixes R > (U − L) + T/λ, "one R [for] every Δx of a
   refinement at that λ". For a variable step the bound becomes R > (U − L) + sup_h N_h·Δx_h over the refinement
   family. [Sa] puts no lower bound on Δt^n, so a family whose steps shrink faster than Δx has N_h·Δx_h → ∞, and no one
   R works. The reduction therefore needs its own hypothesis: N_h·Δx_h bounded over the family (for instance, Δt_n/Δx
   bounded below except for a final step clipped to hit T). That is class (c), like H7's "refinement at fixed λ".
   For one run it is the number 0.6 above.
4. **Cite [Sa] Theorem III for v0** in H10_REDUCTION.md step 4: the run from compactly supported v0 converges in
   L∞(L1(ℝ); [0, T]) when (2.4) holds uniformly as δ → 0. For the Godunov flux of Burgers, (2.4) ⇔ max c_n* ≤ 1, the
   H7v starred form with s_0* = ‖v0‖∞ = ‖u0‖∞. That is exact on the run's logged steps (max c_n* ≈
   0.90000000000000013), and "uniformly as δ → 0" is class (c). [OS] Theorem 3 is the local alternative (H7v's c_n ≤ 1
   per step), but its reduction to |f'| is a remark (Remark 2) for its (4.5). Convergence only: [Sa] Theorem IV's
   estimate is now read (K√δ), but we claim no rate for our run, because the reduction in item 2 has not been done for a
   rate.
5. **A route in the report, not a new verdict for H7.** H7 (fixed λ) stays REFUTED for the variable run. The run
   would be covered through an alternative H7 route, "[Sa] Theorem III: variable Δt^n with (2.4)", holding when H7v's
   starred form passes with c_max ≤ 1, H11 is CERTIFIED with N from the log, and H10 passes as in item 2. The H6 line
   (`cfl_bound`, fixed ratio) would be replaced by H7v's starred form on that route. The hypotheses shared with the
   fixed run (H1-H5, H8, H9) are unchanged.

Doubts listed on 2026-12-18 (the 1D reading and the global speed of [Sa] no longer matter, as [OS] is 1D and local):

- ~~The formulas read in OCR only: [Sa] (2.4) (≤ or <), its u_0 class and Theorem IV, and [OS] (4.5)-(4.7).~~ Settled
  2026-12-22 on page images: (2.4), (4.5) and (4.7) are all printed with ≤, the class is L1 ∩ L∞ ∩ BV, and Theorem IV's
  rate is K√δ. [OS] (4.5) has one apparent misprint, v_w for v_2 (section [OS]).
- The 1D reading of [Sa]. Its theorems and (2.4) are printed for ℝ^2. Its remarks and proofs (pp. 92, 99, 104) support
  1D, but it prints no 1D statement of Theorem III or (2.4). [OS] is 1D.
- [Sa]'s condition takes its speed over ‖u0‖∞ for all n (c_n*). PyClaw's cfl_desired controls a wave-speed Courant
  number per step, closer to c_n. For this run the two maxima are both ≈ 9/10 (tests/test_per_step_cfl.py checks
  s_n ≤ s_0* = 1 at every step and max c_n* ≥ max c_n), but under the same setting a decaying solution can take steps with c_n* > 1.
  Then [Sa] fails and only [OS]'s local form could serve.
- Float rounding inside a step is not modelled, as for the fixed run.
