**Reproduced**, from a clean clone at 995d79d3462c2dce30741901a5e701e3cee5a340, on 2026-12-23, on a shared Linux VM (4 CPUs, 15 GB RAM).

# An outside reader's attempt at the Roe limit theorem

The reader was an AI session on the team's own machine. **This is not an independent reproduction by an outside group.**
Three more limits on what it shows:

- The task text named the theorem and gave the folder as a hint for later, so the search in step 1 was not blind.
- `git`, `uv`, `elan`, `lake`, Lean and GNU `time` were already installed. Installing them was not tested.
- Mathlib came from its public cache into an empty directory (`MATHLIB_CACHE_DIR` was set to one inside the scratch
  folder), so no Mathlib already on the machine was used. That variable is not in the README.

**The claim.** One step of Roe's scheme (no entropy fix) for the 1D shallow water equations, from admissible wet data,
keeps the depth positive for state CFL number c > 0 exactly when 864c³ − 1161c² + 738c − 343 ≤ 0 (about 0.885433).

## Obstacles, in order

None of them stopped the reproduction. The first five concern finding and understanding the result.

1. **The README does not mention the theorem.** Expected: a line or link for it. Happened: nothing on Roe's limit or this
   folder. Past it: guessed that `docs/systems.md` was the page for shallow water, then README → `docs/systems.md` →
   `ROE_CFL.md` → `ROE_WET.md` → `RESULTS.md`, four links. Fix: one README line linking `RESULTS.md`.
2. **`docs/systems.md` leaves the reader with the opposite impression.** It discusses Roe's scheme and depth at length and
   reports the Roe spec as REFUTED for positive depth. It gives neither the limit nor a link to `ROE_WET.md` or
   `RESULTS.md`. Past it: followed the links above. Fix: "for data satisfying the wet pair condition there is an exact
   limit, proved in Lean: see RESULTS.md".
3. **Two pages seem to disagree.** `ROE_CFL.md` says the depth can fail at an arbitrarily small CFL number; the theorem
   gives a positive limit. Both hold: the first assumes only positive depths, the second also the pair condition
   v_R − v_L < 2(√(g·h_L) + √(g·h_R)) at both faces. Past it: read the definition of `Admissible`. Fix: state the pair
   condition in the first paragraph of `RESULTS.md`, not only under "Not covered", and name it in `ROE_CFL.md`.
4. **The usual code search skips the folder.** `.gitignore` has `research/`, although these files are tracked. A search
   that honours `.gitignore` (ripgrep, many editors) gave 201 hits in 91 files, none under `research/`; the only useful one
   was `tests/test_roe_limit_lean.py`. Past it: `git grep` for the folder name or the cubic. Fix: stop ignoring the
   tracked research folders, or tell readers to use `git grep`.
5. **"The problem file" has no path in `RESULTS.md`.** Past it: the path is in `RoeProblem.lean` and `check.py`:
   `research/next-paper/derived-cfl/fixtures/problem.json`. Fix: link it at first mention.
6. **The run command does not say how to get `DIR`.** `RESULTS.md` says only "a .lake/packages with a built Mathlib". The
   README's Lean recipe is `lake exe cache get && lake build`. Past it: ran `lake exe cache get` in `lean/`, and passed
   `lean/.lake/packages`. **The full `lake build` was not needed**; it was not run. By its source, `check.py` uses that
   path by default (not tried without the option). Fix: "run `lake exe cache get` in `lean/` first; `lake build` is not
   needed, and `--packages` can then be left out".
7. **`check.py` does not check that Lean's bytes are those of `problem.json`.** The theorem is about a byte table inside
   `RoeProblem.lean`. `check.py` hashes `problem.json` but does not compare the two; `tests/test_roe_lean.py` does, as
   `RESULTS.md` says at its end. Past it: compared them with a script of our own (equal). Fix: compare in `check.py`.
8. **GNU time is an undocumented requirement.** `check.py` calls `/usr/bin/time`. It was present here, so nothing failed.
   Fix: list it beside the run command.

## Commands and times

| command | exit | time | peak memory |
|---|---|---|---|
| `git clone https://github.com/thunderInfy/verifier-physics` | 0 | 7.7 s | not measured |
| `uv sync` | 0 | 4.0 s | 0.04 GB |
| `lake exe cache get` (in `lean/`; 8,269 files) | 0 | 174.3 s | 0.95 GB |
| `uv run python research/next-paper/roe-limit-lean/check.py --packages lean/.lake/packages` | 0 | 108.9 s | 2.67 GB |
| our own compile of the seven modules, one at a time | all 0 | 84.4 s in all | 2.68 GB |
| our own file, `import Limit`, printing `result` | 0 | 2.9 s | 2.47 GB |

The clone is 427 MB and `lean/.lake` was 7.1 GB after the cache. Finding the page by links took 15 s by the clock and four
page hops; that is an AI's reading speed and says nothing about a person's.

`check.py` compiled all seven modules (exit 0). For each of the eight theorems it shows, including `result`, Lean printed
`[propext, Classical.choice, Quot.sound]`. All four mutants were rejected (exit 1), with the errors `RESULTS.md` lists:

| mutant | errors in |
|---|---|
| LowerBound (886/1000) | `safe_177_200` |
| FailingCase (177/200) | `fails_886_1000` |
| 343 to 344 in the cubic, everywhere | `b0_sq`, `T_r0`, `tangent`, `mul_T_le_at_root` |
| c * T r < 1 in the equivalence for LowerBound | `lowerBound_iff` |

## What the theorem says (written before any run)

Reading the 1309-byte table gives a problem p. For p and every c > 0:

- `LowerBound c` ⇔ the cubic is ≤ 0. `LowerBound c`: for **all** admissible data and all λ = dt/dx > 0 with λS ≤ c, the
  new middle depth is > 0. S is the largest of |m/h| + √(gh) over the three cells.
- `FailingCase c` ⇔ the cubic is > 0. `FailingCase c`: **some** such data, with λS ≤ c, give a new depth < 0.
- Both are also stated through c·T(r) ≤ 1 for all r > 0, with b = √((1+r²)/2) and
  T = (b(1−r²) + 2r(1+r))/(1+b+2r). When this holds, a bound on the speed of the middle cell alone is enough.
- `LowerBound (177/200)` and `FailingCase (886/1000)`.

Admissible: g > 0, three positive depths, and the pair condition at both faces. Both properties also ask that no divisor is
zero and no root is of a negative number; the theorem `defined` derives this from admissibility. The step is
h₂ − λ(F(U₂,U₃) − F(U₁,U₂)), with F the first component of the file's `numerical_flux`. We reduced F by hand to
f_L + Σ min(λ_k,0) α_k r_k with Roe averages, which is Roe's flux without an entropy fix.

**Not resolved from Lean alone.** Nothing in Lean says that the file is shallow water or that F is Roe's flux; a person must
see that. No symbol was left undefined.

**Not covered.** More than one step; the momentum (read, never updated); data that fail the pair condition; an entropy fix;
two dimensions, bed slope, boundaries; floating point; any existing code; wave CFL.

## Checks of our own

- `#print` of `result`, `LowerBound`, `FailingCase` and `Admissible` from our own compile matches the reading above, with
  the same three axioms. A first try failed: we had guessed the names without their `Problem` namespace.
- The byte table equals `problem.json`: 1309 bytes.
- A floating-point search, using the formulas of `problem.json` directly, looked for the smallest λS that makes the depth
  zero. It found 0.88543342; the root of the cubic is 0.88543308. This is a test, not a proof.

## Comparison

- **The claim matches the Lean statement**, read as "λS **at most** c" and "for all such data". Above the limit some data
  fail, not all.
- **0.885433 is not in the Lean text.** Lean has the cubic and the two decimals 0.885 and 0.886. That the cubic is strictly
  increasing and has a root is proved in `Limit.lean`, but is not part of `result`.
- **`RESULTS.md` agrees with the Lean text**: the quoted statements, axioms and mutant table all match.
- **The README agrees only in that it says nothing** about this theorem.

## Not checked

The proofs line by line; Lean, Mathlib and the cached Mathlib files, which we trusted; installing the tools; a full
`lake build`; another operating system or machine; the hand proof in `ROE_WET.md`; the claims there about wave CFL.
