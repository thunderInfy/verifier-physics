# Burgers pilot

**Shared update, different native questions.** The Dirichlet Lax–Friedrichs (LF)
example supports a derived finite-horizon range check. A Phocus CFL result and
a NumSpec order certificate cannot be scored as answers to the same question.

## Sources and observations

- [Paper](https://doi.org/10.1145/3763088), PACMPL 9, OOPSLA2, article 310.
  Section and equation numbers below follow the [full text](https://www.osti.gov/servlets/purl/3001899).
- [Phocus](https://github.com/jsl1994/Phocus/tree/0f3d7485fb59e7f5866fa4b425f88213e8e1614d),
  commit `0f3d7485fb59e7f5866fa4b425f88213e8e1614d`,
  Git tree `129ad30b309753e26421bc13e08b8f030815c7f3`, University of Illinois/NCSA
  Open Source License (`LICENSE.txt`). `README.txt` gives `python3 run_burgers.py`.
  The cited CodeDocumentation.pdf and ReusabilityGuide.pdf and a dependency
  lock are absent at this revision. Settings are Python lists, with no CLI flags here.
- NumSpec `d95dd93238ca7dce9dbd975f4f0ad31a95df5534`, MIT, physverify 0.1.0.
  Git tree of `physverify/` is `9d3b79685394ebc835996defe56b481231c6411d`.
  `schemes/burgers-lax-friedrichs.json` has Git blob `080c356a753e146eb3362973e31509dae40af143`.
  Use this archive even if the current branch has different examples.

The **restricted smoke** captured the unmodified entry point's arguments by
temporarily replacing `experiment.Driver` in memory. It called the native
`Compare_lax_friedrichs` synthesized solver and diagnostics directly. This skips
the driver's 10,000 random samples, naive baseline, plotting, other schemes,
timing and broad exception handlers (`experiment.py:69–166,168–359`).
No source patches. The 26 × 20 output gave **Safe** and final TV upper
**2.14986269240964**, agreeing at displayed precision with §6 Table 1
(Burgers LF D, 2.15). This reproduces two fields only. NumSpec's Python
consistency and monotonicity checks both returned VERIFIED. The additional
sharpness check below also returned VERIFIED. No full spec run or Lean replay.

## What was compared

Write λ = Δt/Δx > 0, f(u) = u²/2, with left, center and right values L, M, R.
Phocus §3.2.2 Eq. 5 and `iterative_solver.py:12–33,110–115` pass **R first**,
L second and coefficient λ/2 to the LF stencil (`finite_difference_schemes.py:114–201,367–373`,
`fluxes.py:8–21`). NumSpec's `physverify/schemes/checks.py:160–168` expands its
declared interface flux. Over the reals,

    F(a,b) = (a²+b²)/4 − (b−a)/(2λ)
    H(L,M,R) = M − λ[F(M,R)−F(L,M)]
             = (L+R)/2 − λ(R²−L²)/4.

The center cancels. Use old-row values simultaneously. In `run_burgers.py`
and `helpers.py:155–158`, xᵢ = 2i for i = 0,…,19, Δt = 1, Δx = 2, 25 updates.
B is the product of independent intervals of radius 1/20 about
3xᵢ max(15−xᵢ,0)/200 (the script's piecewise profile on this grid).
Each endpoint starts uncertain and keeps its own initial value forever.
The commented periodic option instead wraps all 20 sites. NumSpec's local predicate has no
boundary or horizon. Its separate sine convergence test uses λ = 1.
`replay.scalar_step` wraps, so a Dirichlet adapter must restore both endpoints.

| Question | Quantifiers and strength |
|---|---|
| Phocus reachable range (§4.7.1 Eq. 31) | For all initial vectors in B, bound each solution component through the run. A user can compare enclosures to global limits. |
| Phocus CFL (§3.2.5 Eq. 9, §4.7.2 Def. 4.12 Eq. 32) | At a given n require λ maxᵢ supᵥ abs(f′(v)) ≤ supplied Cmax over abstract cell values v. Burgers uses Cmax = 1 and checks both interval endpoints against ±2. `first_CFL_violation` scans n = 0,…,24, returning Safe or the first zero-based failed check. Excess enclosure alone gives no concrete violation. |
| Phocus TV (§4.7.3 Eq. 33) | Enclose the sum of absolute adjacent differences at n. The driver prints its upper endpoint at n = 25. Mixed affine subtraction precedes interval absolute value and addition. There are 19 edges even with periodic evolution. No comparison to each trajectory's own initial TV. |
| NumSpec `monotone_under_cfl` | For every λ > 0 and ordered triples s ≤ t with λ abs(u) ≤ supplied c at all six values, H(s) ≤ H(t). Here c = 1. The exact polynomial check certifies partials (1+λL)/2, 0, (1−λR)/2 on the box. This assumes the speed bound on inputs. |
| NumSpec `tvd_under_cfl` | For every periodic state u and every ν = aλ in the claimed range, TV(step(u)) ≤ TV(u) in one step, including the wrap edge. The fixed-step all-n claim adds induction. The LF Burgers spec requests neither. |
| Sharpness or inference | Finding a largest parameter requires a property and domain. We **supplied** c₀ = 1 and a new family to `physverify/parametric.py:49–101`. For every c > 1 take λ = 1, (0,0,1) ≤ (0,0,c). The update falls by (c−1)²/4. Together with monotonicity this establishes sharpness for this order predicate. Neither run inferred a timestep threshold for B. |

For these specific inputs λ max abs(u⁰) ≤ 0.445. An order certificate can
help propagate that hypothesis via constant states. The CFL test alone says
nothing about the signs of the update's partials. Nor does an upper bound of
2.15 show that every input's TV decreased.

Phocus diagnostics are in `cfl_checks.py:3–6`, `process_output.py:37–50,287–318`
and `MixedAAIA.py`. For NumSpec see `physverify/claimkinds.py:73,122,275` and
`physverify/schemes/` files `checks.py:1052,1257`, `claims.py:195,230,292`,
`__init__.py:647–671`, `replay.py:132–146`. The TVD routes use a Harten sufficient
condition, a TV-increase witness search and a linear decision procedure
(`limiters.py:335,488,534,669`, `linear.py:446,512`). The constant-speed
advection parameter cannot simply be replaced by the Burgers CFL.
`harten_class.py:325–358` separately treats flux classes given quotient bounds
and conditions. Instantiating such hypotheses requires its own argument.
Even tight bounds on two TV maxima would lose the pairing of input and output.

### Soundness scope

§3.3 requires continuous flux with at most a measure-zero nondifferentiable
set, enumeration of relevant nonsmooth points and derivative preimages, and
exact linear relations in the abstract domain (upwinding also needs second
derivative inversion). Burgers is smooth with f′(u) = u. §4.1 Algorithm 1
fits an affine stencil (code default 10 × 10 grid), bounds both residual signs
by endpoints and stationary points, adds a noise symbol and intersects with
a direct interval enclosure. §4.1 Thm. 4.1 concerns optimal **interval** bounds
(Eqs. 15–16) on a stencil box. §4.4 Thm. 4.9 states LF transformer soundness.
Neither promises optimal correlated trajectories. In particular, the projection
equality in Lemma 4.6 needs care beyond boxes. On x = y in [0,1], max abs(x−y)
is 0 while separate projections give 1. The latter is a valid upper bound
and suffices for enclosing residuals. §5 assumes ideal reals. The Python
float/NumPy, regression and Affapy computation lacks a rounding guarantee.

### Other paths inspected, excluded from scoring

`run_small_burgers.py` uses periodic spacing 40/19. Medium and large use 80
and 280 steps. Leapfrog uses history and passes λ even to its LF startup
(`iterative_solver.py:47–70`, `finite_difference_schemes.py:375–384`).
CIR is nonconservative, receives center/right/left in that order, and the
periodic endpoint calls reuse loop variable x for the center (lines 87–104
of the solver). The driver passes Δt = 1 for CIR versus Table 1's 0.475.
These need separate translation checks. The other periodic LF examples
include LWR (u−u², affine derivative, another candidate for checking order),
cubic, Chezy, Buckley–Leverett and trilinear (nonaffine or nonsmooth
derivatives outside the same affine-speed check). No solver impossibility
follows from these interface differences.

## Matched question for review

Freeze this **derived** question before any further cases. For every real
u⁰ ∈ B, every site and n = 1,…,25 under the Dirichlet update above, is
uᵢⁿ ∈ J = [−1/16, 7/8]? This deliberately excludes n = 0 (maximum 0.89).
The pilot informed this design and should stay outside any held-out set.

- **Phocus extension.** Compare every propagated interval at those rows to J
  (Eq. 31). The numerical smoke returned True. As an independent check,
  `interval_step` replays the direct interval rule over rationals, evaluating
  L/2+λL²/4 and R/2−λR²/4 at endpoints and at −1/λ and +1/λ respectively
  when present. The test recovered the same first-row extrema as below and
  J × J maps into J. This validates the property independently of rounding.
  The printed floating-point intervals remain uncertified.
- **NumSpec extension.** Combine the order and consistency rows with a grid
  argument. B lies within [−2,2]²⁰, so the componentwise low and high corners
  bracket the first update, including copied endpoints. Their exact global
  extrema are −1/20 and 16849/20000, both in J. Constants at J's ends are
  fixed, and J lies in the same CFL box. Induction traps all subsequent rows.
  This also gives a direct real-arithmetic proof. The grid argument is ours.

`pilot.py` tests the rational corner calculation and compares a factored
secant-speed formula to flux differencing. For five small dyadic states it
also checks both actual concrete paths cell by cell with **exact** equality
to the rational oracle, in both boundary modes. Cases cover a constant, an
off-center impulse, unequal endpoints, both sonic orientations, near zero
and CFL equality. A ramp distinguishes TV 2 from wrap TV 4. Synthetic boxes
check the final-row exclusion and first failure index. Only the initial
float profile comparison uses tolerance (absolute 1e−15). These checks can
catch translation errors without proving the implementations sound.

**Later protocol.** Freeze inputs, boundaries, horizons, thresholds, arithmetic,
adapter versions and oracle before selection. Require translation checks
first. Count every planned case per side, separating unsupported mapping,
translation failure, setup error, timeout, memory cap, unknown, numeric
inclusion only, validated inclusion and independently replayed concrete
counterexample. Report both total and jointly supported denominators.
Retain native diagnostics separately. An enclosure crossing a threshold
is inconclusive. On matched cases use identical fresh offline processes,
one CPU, 120 s wall and 2 GiB address space per side. Include parsing,
adapter, solving and validation in end-to-end wall/CPU and peak RSS, with
phases, setup effort and reusable certificates itemized. Charge first-use
proofs explicitly. Report censored runs and paired coverage at equal
evidence strength. No cohort or timing comparison here.

## Reproduce from the repository root

Linux x86-64, CPython 3.12.3, uv 0.13.4, bubblewrap 0.9.0. Quick checks need
only the standard library. Start with a fresh ignored scratch directory.

```sh
d=research/phocus-comparison
s="$d/.scratch"
mkdir -p "$s/home" "$s/cache" "$s/tmp"
export HOME="$PWD/$s/home" TMPDIR="$PWD/$s/tmp" XDG_CACHE_HOME="$PWD/$s/cache"
export UV_CACHE_DIR="$XDG_CACHE_HOME/uv" UV_PYTHON_DOWNLOADS=never
uv run --offline --no-project --python /usr/bin/python3 "$d/pilot.py" -v
```

For the optional smoke, use only the reviewed sources. Inspect imports and
scripts before execution. The original shallow clone matched the pin. For
replay even after HEAD moves, check out the commit explicitly in scratch.

```sh
git clone --no-checkout https://github.com/jsl1994/Phocus.git "$s/Phocus"
git -C "$s/Phocus" checkout --detach 0f3d7485fb59e7f5866fa4b425f88213e8e1614d
git -C "$s/Phocus" rev-parse HEAD 'HEAD^{tree}'
git -C "$s/Phocus" ls-tree HEAD
git archive d95dd93238ca7dce9dbd975f4f0ad31a95df5534 physverify schemes/burgers-lax-friedrichs.json | tar -x -C "$s"
uv venv --no-project --python /usr/bin/python3 "$s/env"
uv pip install --python "$s/env/bin/python" --only-binary :all: \
  affapy==0.1 mpmath==1.3.0 numpy==1.26.4 scipy==1.13.1 scikit-learn==1.5.2 matplotlib==3.9.2
```

Other resolved wheels here were cloudpickle 3.1.3, contourpy 1.3.3, cycler
0.12.1, fonttools 4.69.1, joblib 1.6.0, kiwisolver 1.5.1, packaging 26.4,
pillow 13.0.0, pyparsing 3.3.4, python-dateutil 4.0.0, threadpoolctl 3.8.0
and tzdata 2026.6. These are local choices, independent of the paper's setup.

The following uses the uv environment directly inside a network-isolated
sandbox. The empty certificate directory satisfies an import-time mkdir in
`lean_backend.py:143`. The initial attempt without its parent raised
FileNotFoundError. The sandbox mounts both source trees read-only.

```sh
d=research/phocus-comparison
s="$d/.scratch"
cpu=$(awk '/Cpus_allowed_list/ {split($2,a,/[-,]/); print a[1]}' /proc/self/status)
timeout -s KILL 120 taskset -c "$cpu" prlimit --as=2147483648 --cpu=120 -- \
  env -i PATH=/usr/bin:/bin HOME=/tmp MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1 \
  MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  bwrap --unshare-all --die-with-parent --ro-bind /usr /usr --symlink usr/lib /lib \
  --symlink usr/lib64 /lib64 --dev /dev --proc /proc --bind "$s/tmp" /tmp \
  --ro-bind "$s/env" /src/env --ro-bind "$s/Phocus" /src/Phocus \
  --ro-bind "$s/physverify" /src/physverify --ro-bind "$s/schemes" /src/schemes \
  --dir /src/lean/build_certs --ro-bind /etc/fonts /etc/fonts \
  --ro-bind "$d/pilot.py" /pilot.py --chdir /tmp \
  /src/env/bin/python -IB /pilot.py --smoke /src
```
