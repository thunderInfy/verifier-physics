# R7 diagnosis: why 10 in-domain claims were not reached (XCALibre.jl 7, Trixi.jl 3)

Status: read-only analysis. Nothing was built, installed, probed or rerun. No writer, rewrite or clean-room session
was started. This file pins nothing and is not a preregistration entry.

Labels:
- **[record]**: read from a committed file (path given).
- **[upstream]**: read from the cached clone `/tmp/harvest/clones/<repo>/` at the commit the round 5 attempt records
  (`record_commit` in each `attempt.json`; the clone HEADs match: XCALibre.jl `e22f1a3`, Trixi.jl `bf8b8f7`).
- **[proved]**: a short derivation given here.
- **[conjecture]** / **unknown**: not checked.

## Summary

- All 10 stopped at the same place: the **round 5 adapter writer's resolution step** (attempt 1, no rewrite) wrote
  `status: "NOT REACHED"` with no adapter. Round 6 ran **no writer** for any of them. Its queue replay
  (`benchmark/adapters_r6/queue_r6.py`, `classify`) carried the round 5 resolution forward, and the run manifest
  records `origin: "none"`, `adapter: null` for all 10 [record: `benchmark/claims_r6/MANIFEST_R6_RUN.json`,
  `entries`].
- The environment, the compiled pre-check and the claim resolver did **not** stop any of them. The round 3 harvest
  environments for both repositories are `OK` at the recorded commits (`using XCALibre ok`, `using Trixi ok`)
  [record: `benchmark/stepmap/out/harvest_env/status.json`, `logs/*.log`]. The pre-check removed nothing (`d3.removed:
  false`, `compiled_files: []`) [record: `benchmark/adapters_r6/REPLAY_R5.json`, `claims`].
- There are three causes, and no single fix covers more than one of them:
  - **XCALibre.jl, 7 claims**: the RK steps are wired to the compressible finite-volume residual. There is no
    right-hand side to inject, so the ODE-step contract cannot be met. This is a property of the target code.
  - **Trixi.jl #0, #1**: the docs name the member (S = 6 / S = 8 on the tutorial's `semi`), but that information is
    in the claim's evidence lines, and the writer only sees FUNCTION.txt and SCHEME.txt. This is a gap in our
    pipeline: the design decision exists (`DESIGN_FAMILY_CLAIMS.md` sections 4.3 and 7) but nothing implements it.
  - **Trixi.jl #2**: the docs name no data and only an open stage range. Under our own decisions 7(i) and 7(ii) it
    is under-specified. It is correctly unreachable.
- Two side findings bear on whether reaching XCALibre is worth it at all (section 4): 5 of its 7 claims have no order,
  so they are outside the stage B population even if reached. The 7 claims are also only 4 methods, because two
  writers' wordings of the same method were not matched.

## 1. Per-record table

Stage is where the record stopped. "R5 writer" means the adapter writer's resolution in
`benchmark/adapters_r5/adapters/<r5 key>/attempt1/resolution.json` (`status: "NOT REACHED"`, `adapter_file: null`,
`step_site: null`). "R6 replay" is the `queue_r6.classify` check that kept it unqueued. Class is D (defect in our
pipeline), P (property of the target code, correctly unreachable under our contract), or U (unknown).

| claim | R5 key (R6 key) | stage | cause | class | evidence path |
|---|---|---|---|---|---|
| mberto79/XCALibre.jl#3 | `mberto79__XCALibre.jl__RK2__53e3562b01` (`…__RK2__SSP-RK2-Heun-s-method__9f3327adcf`) | R5 writer: NOT REACHED; R6 replay check 2, "reason other than member not named" | `step!(::RK2, …)` takes its right-hand side from `compute_residuals!` (compressible flux residual), so there is no entry for a caller's f(t, y) | P | `benchmark/adapters_r5/adapters/mberto79__XCALibre.jl__RK2__53e3562b01/attempt1/resolution.json` `reason`, `call_path` (Solvers_4_Godunov.jl:1488, :1517) |
| mberto79/XCALibre.jl#4 | `mberto79__XCALibre.jl__RK3__683fa16633` (`…__RK3__RK3__22e3f7ca08`) | same | `step!(::RKJST{3}, …)`: every stage recomputes `compute_residuals!` and `refresh_stage!` on mesh fields, with a density clamp; no RHS hook | P | `…__RK3__683fa16633/attempt1/resolution.json` `reason` (Solvers_4_Godunov.jl:1455, :1475, :874-886) |
| mberto79/XCALibre.jl#5 | `mberto79__XCALibre.jl__RK4__2b0758db70` (`…__RK4__RK4__3705ffa12a`) | same | same Jameson step with N = 4 | P | `…__RK4__2b0758db70/attempt1/resolution.json` `reason` |
| mberto79/XCALibre.jl#6 | `mberto79__XCALibre.jl__RK5__5e8d0c43b8` (`…__RK5__RK5__476183d278`) | same | same Jameson step with N = 5 | P | `…__RK5__5e8d0c43b8/attempt1/resolution.json` `reason` |
| mberto79/XCALibre.jl#7 | `mberto79__XCALibre.jl__RK3__683fa16633` (`…__RK3__Multistage-Runge-Kutta-schemes-of-Jameso__798da02079`) | same (same R5 key as #4; R6 split it out, same resolution) | as #4; it is the same method as #4 in writer B's wording | P | as #4; `REPLAY_R5.json` `claims[…#7].r5_key_claims` = [#4, #7] |
| mberto79/XCALibre.jl#8 | `mberto79__XCALibre.jl__RK4__2b0758db70` (`…__RK4__Multistage-Runge-Kutta-schemes-of-Jameso__b3724b9bc6`) | same (R5 key shared with #5) | as #5 (same method, writer B's wording) | P | as #5 |
| mberto79/XCALibre.jl#9 | `mberto79__XCALibre.jl__RK5__5e8d0c43b8` (`…__RK5__Multistage-Runge-Kutta-schemes-of-Jameso__97b35c247f`) | same (R5 key shared with #6) | as #6 (same method, writer B's wording) | P | as #6 |
| trixi-framework/Trixi.jl#0 | `trixi-framework__Trixi.jl__Trixi-PairedExplicitRK2__7d96e1878f` (`…__PairedExplicitRK2__c150ee3534`) | R5 writer: NOT REACHED with the contract's "member not named" reason; R6 replay check 3, "(function, scheme) keying leaves the key's claims unchanged" | `num_stages` and the coefficients (file or spectrum) have no default. The docs name S = 6 on the tutorial `semi`, but that is in the claim's evidence, which the writer never sees (its only inputs are FUNCTION.txt and SCHEME.txt, and SCHEME = `PairedExplicitRK2` adds nothing) | D | `…__Trixi-PairedExplicitRK2__7d96e1878f/attempt1/resolution.json` `reason` (methods_PERK2.jl:152, :166, :177); `benchmark/adapters_r6/CONTRACT_R6.md` lines 12-13, 63-76; `DESIGN_FAMILY_CLAIMS.md` 4.3 |
| trixi-framework/Trixi.jl#1 | `trixi-framework__Trixi.jl__Trixi-PairedExplicitRK3__e7e5b732e7` (`…__PairedExplicitRK3__47cabb546e`) | same as #0 | same as #0, with S = 8 (docs line 192) | D | `…__Trixi-PairedExplicitRK3__e7e5b732e7/attempt1/resolution.json` `reason` (methods_PERK3.jl:152, :164, :173); `DESIGN_FAMILY_CLAIMS.md` 4.3 |
| trixi-framework/Trixi.jl#2 | `trixi-framework__Trixi.jl__Trixi-PairedExplicitRK4__bd5e2ce57e` (`…__PairedExplicitRK4__c2c079fa58`) | same as #0 | `num_stages` and the coefficients have no default. The docs give only "at least five stages" and no data, and no docs line or claim text links to an `examples/` file | P (under-specified under decisions 7(i)/7(ii)) | `…__Trixi-PairedExplicitRK4__bd5e2ce57e/attempt1/resolution.json` `reason` (methods_PERK4.jl:152, :164, :173); `DESIGN_FAMILY_CLAIMS.md` 4.3 "Link-chain check" |

Common evidence for all 10:
- Round 5 run log: `key <r5 key> NOT REACHED (resolution) 2026-12-08T06:54:16Z`
  [record: `benchmark/claims_r5/runs/stage_b_20261208/run.log` lines 38-44].
- One attempt each, `rewrite: false`; the resolution sha256 is pinned in `benchmark/adapters_r5/manifest_r5.json`
  (`entries.<r5 key>.attempts[0].resolution_sha256`), which `queue_r6.r5_resolutions` re-checks.
- `queue_r6.classify` (`benchmark/adapters_r6/queue_r6.py` lines 202-220). Check 2 requires the reason to start with
  the contract's fixed text "step needs a method/order the function string does not name". The XCALibre reasons do
  not, so they fail there. The Trixi reasons do, and fail check 3, because the R6 key has the same claims as the R5
  key.
- R6 manifest: `status: "NOT REACHED (resolution)"`, `origin: "none"`, `adapter: null`
  [record: `MANIFEST_R6_RUN.json` `entries`; `counts` = READY 10, NOT REACHED (resolution) 10, NO ADAPTER: compiled 1].
- Environment: both `OK`, with `record_commit` equal to `attempt.json`'s `record_commit`
  [record: `benchmark/stepmap/out/harvest_env/status.json`]. Lockfiles exist for both:
  `benchmark/stepmap/out/harvest_env/logs/mberto79__XCALibre.jl.Manifest.toml` (XCALibre v0.7.1) and
  `…/trixi-framework__Trixi.jl.Manifest.toml` (Trixi v0.18.7-DEV).

Claim fields (loaded with `run_r5.load_repos` and `resolve.resolve_repo`, as the report does):

| claim | function | scheme | order (source) | provenance |
|---|---|---|---|---|
| XCALibre.jl#3 | RK2 | SSP-RK2 / Heun's method | 2 (docs-stated) | both writers |
| XCALibre.jl#4 | RK3 | RK3 | null | single-writer (A) |
| XCALibre.jl#5 | RK4 | RK4 | 4 (order via closed list) | single-writer (A) |
| XCALibre.jl#6 | RK5 | RK5 | null | single-writer (A) |
| XCALibre.jl#7 | RK3 | Multistage Runge-Kutta schemes of Jameson | null | single-writer (B) |
| XCALibre.jl#8 | RK4 | Multistage Runge-Kutta schemes of Jameson | null | single-writer (B) |
| XCALibre.jl#9 | RK5 | Multistage Runge-Kutta schemes of Jameson | null | single-writer (B) |
| Trixi.jl#0 | Trixi.PairedExplicitRK2 | PairedExplicitRK2 | 2 (docs-stated) | both writers |
| Trixi.jl#1 | Trixi.PairedExplicitRK3 | PairedExplicitRK3 | 3 (docs-stated) | both writers |
| Trixi.jl#2 | Trixi.PairedExplicitRK4 | PairedExplicitRK4 | 4 (docs-stated) | both writers |

## 2. Groups and the smallest fix for each

### G1. Trixi.jl #0, #1: the docs-named member never reaches the writer (class D, 2 claims)

What happens: the writer contract says the adapter may use only what FUNCTION.txt and SCHEME.txt name
(`CONTRACT_R6.md` lines 12-13, 63-76). For PERK both strings are the bare type name, so the writer correctly writes
the fixed "member not named" reason. The member is in the claim's own evidence: writer A quotes docs line 163
("… with 6 stages for given simulation setup (`semi`)") for #0 and line 191 ("… with 8 stages …") for #1, and
lines 165 / 192 give the calls `Trixi.PairedExplicitRK2(6, tspan, semi)` / `Trixi.PairedExplicitRK3(8, tspan, semi)`.
The team decided on 2026-12-08 to treat these as one member each ((e) → (a), `DESIGN_FAMILY_CLAIMS.md` section 4.3
and table 5). Round 6 built only the (function, scheme) keying and the compiled pre-check (decisions 7(v), 7(vi)),
and keying cannot help when the scheme string equals the type name.

Smallest fix:
1. **Carry the member to the writer.** Add one input file per key (e.g. `MEMBER.txt`) holding the docs-named
   construction and its link chain (docs page:line of the call and of the setup: `docs/src/time_integration.md`
   92-118, 144, 163-165 / 191-192), built mechanically from the claim's evidence. The (function, scheme) key becomes
   (function, scheme, member). Touches: the queue builder (successor of `queue_r6.py`), the contract ("named" also
   covers MEMBER.txt), the writer brief, and the input bundle builder.
2. **Prereg entry** for the (e) → (a) rule and decision 7(i)'s link-chain record, before any round 7 writer runs.
3. **Environment.** The tutorial runs `using Convex, ECOS, NLsolve` (docs line 92). The `(num_stages, tspan, semi)`
   constructors need the `TrixiConvexECOSExt` extension, and PERK3 also needs `TrixiNLsolveExt` (methods_PERK3.jl:53;
   Project.toml `[extensions]`) [upstream]. None of Convex, ECOS or NLsolve is in the harvest Manifest (only
   `[[deps.Trixi]]` matches) [record]. So this needs a package install with network access, which this task was not
   allowed to try.

Cost: **medium**. One install (the round 3 Trixi precompile took 263 s on this VM [record: Trixi log]; the extras are
probably minutes more), two writer sessions, two smokes. The tutorial setup is small: 100 cells, polydeg 3, so about
400 DoF, and a 400 x 400 eigenvalue problem is cheap.

Risks, not checked:
- The coefficients come out of a float optimiser (ECOS, and NLsolve for PERK3), so `COEF_TYPE` will be `Float64`.
  PERK2's order conditions involve only `bS`, `cS` and the row sums. PERK3's order-3 conditions involve the optimised
  a-coefficients, so its result may come out "within the rounding bound, not certified" rather than certified
  [conjecture].
- Whether Trixi's own PERK integrator (`init` and `step!`, methods_PERK2.jl:217/244) accepts the caller's non-float
  state elements is **unknown**.
- Whether `ECOS_jll` installs as a prebuilt binary on this VM (no C++ compiler) is **unknown**.

Gain: up to 2 claims reached, from a second repository (the breadth we want), both with docs-stated orders, so
both would be in the stage B population.

### G2. Trixi.jl #2: under-specified (class P, 1 claim)

What happens: the same writer outcome as G1, but there is no member to carry. Docs line 220 says only "at least
five stages". The PERK4 docstring names no data. The `examples/` files that do name data
(`elixir_hypdiff_nonperiodic_perk4.jl:47`, S = 11) are linked from nothing the claim or the docs contain
[record: `DESIGN_FAMILY_CLAIMS.md` 4.3, link-chain check]. Under decisions 7(i) (only linked examples count) and 7(ii)
(open ranges are under-specified) this is bucket (c).

Smallest fix: **no reach fix**. Report it as UNDER-SPECIFIED, its own bucket (design section 2.2(c)), instead of
"NOT REACHED (resolution)": one classification rule in the replay/manifest step plus a prereg entry. Cost: **small**.
It removes 1 claim from the reach denominator rather than adding a reached one. Reaching it would mean reversing
7(i), which we do not recommend: the member would then be our choice.

### G3. XCALibre.jl #3-#9: PDE-bound stepper, no right-hand side to inject (class P, 7 claims)

What happens: every RK step in XCALibre.jl is a method of the density-based compressible solver `GODUNOV`. It
advances five conserved mesh fields with the stage operator fixed to `compute_residuals!`, calls `refresh_stage!`
between stages, and clamps density at 1e-10 [upstream: Solvers_4_Godunov.jl:874-886, :1455-1482; record: the four
resolutions]. Contract step 2 ("INJECT the right-hand side … A wrapper … contains no other arithmetic",
`CONTRACT_R6.md` lines 36-38) cannot be met without redefining package internals for fake types and writing
R = -V*f ourselves. All four resolutions decline to do that, and we think correctly. The code is fine; our probe kind
cannot reach it.

Fix options, smallest first:
- **G3a (classification, small).** Give the writer a second fixed NOT REACHED reason, e.g. "the step has no injectable
  right-hand side". Classify those keys before queueing as OUT OF DOMAIN (PDE-bound step), the way the compiled
  pre-check does. Today the reason is free text, so a mechanical rule needs the fixed string. Touches: the contract,
  the writer brief, the queue/replay classification, and a prereg entry. Gain: no reach, but an honest denominator
  (7 claims leave it).
- **G3b (coefficient-level adapter, medium to large).** A new adapter kind that returns the code's own coefficients
  (`_rk_alpha(RKJST{N}())`, Solvers_4_Godunov.jl:63-65, a callable function of the package). We would assemble the
  tableau from the docstring's update rule and check the order conditions on it. This is weaker evidence than a
  probe of the code's step (the assembly is ours), so it needs its own grade, a contract section and a prereg entry.
  It does not cover RK2 (#3), whose coefficients are written inline in `step!(::RK2, …)` and `_rk2_average!` with no
  coefficient function. Verdict gain is at most 1 claim (#5), see section 4.
- **G3c (PDE-level temporal self-convergence, large).** Run `GODUNOV` on a smooth case on a fixed mesh while refining
  dt. It needs mesh files and a case set-up, gives float-only empirical evidence, runs slowly on 2 CPUs, and is a new
  probe kind. Not recommended for these claims.

Recommendation: G3a only. G1 is the only fix here that adds reach and breadth.

## 3. Cross-check: one fix covering several?

No fix covers more than one group. G1 needs the member channel and an environment install. G2 needs a
classification. G3 needs either a classification or a new kind of evidence. The R6 levers, (function, scheme) keying
and the compiled pre-check, cover none of the 10, as the replay already said (`REACH_BASELINE.md` lines 50-51).

If we do G1 + G2 + G3a, round 7's in-domain denominator on these 23 claims becomes 23 - 1 (G2) - 7 (G3a) = 15. Reach
would be at most 10 + 2 = 12 of 15, before the 3 moose claims (outside this note). That is an upper bound: G1's
adapters may still fail to construct.

## 4. Side findings (not reach causes, but they change what reaching XCALibre would buy)

1. **5 of the 7 XCALibre claims have no order** (#4, #6, #7, #8, #9). The stage B population is "IN DOMAIN, order
   non-null" [record: `benchmark/claims_r5/RUN_R5.md` item 8; `verdict_r5.py` lines 235-236 refuse an order-null
   claim]. Even reached, they would get no verdict.
2. **The 7 claims are 4 methods.** #4/#7, #5/#8 and #6/#9 are the same `RKJST{N}` described by writer A (scheme
   "RKN") and writer B (scheme "Multistage Runge-Kutta schemes of Jameson"). The resolver did not match them, so each
   is single-writer. This duplicates rows in the denominator. Fixing it is a resolver change (scheme matching); this
   note proposes no fix.
3. **#5's order 4 comes from the closed-list fill, against the docs.** The scheme string "RK4" matches the closed
   list's RK4, so the fill set order 4 (`resolve.py` lines 15-18, 212). The docstring the writers saw says these
   schemes "are not time accurate" [record: `benchmark/claims_r5/docs/mberto79__XCALibre.jl/_docstrings/src/Solvers/
   Solvers_4_Godunov.jl.md` lines 52-57]. The fill rule cannot tell classical RK4 from a Jameson member that shares
   its name.
4. **What the Jameson steps' order actually is** [proved, from the docstring's update rule and the code's α]. Write
   K_k = f(W^(k-1)) and W^(k) = y + α_k h K_k, with α_N = 1. That is an explicit RK tableau with a_{k,k-1} = α_{k-1},
   c_k = α_{k-1} (c_1 = 0) and b = e_N. The order conditions give: sum b = 1; sum b c = α_{N-1}, which must equal 1/2;
   sum b c^2 = α_{N-1}^2 = 1/4, never 1/3. So the order is at most 2: exactly 2 when α_{N-1} = 1/2 (RK4 and RK5), and 1
   for RK3 (α_2 = 0.4). On linear constant-coefficient problems the stability polynomial's z^k coefficient is the
   product of the last k α's. That makes RK4 agree with e^z through z^4 (linear order 4), RK5 linear order 2
   (3/16 ≠ 1/6), and RK3 linear order 1. So if G3b were built, #5 (order 4 via the list) would be expected to come
   out REJECTED (order 2), and #3 (SSP-RK2 / Heun, a textbook order-2 method) ACCEPTED. This assumes the code applies
   exactly the docstring's update. The kernel at :874-886 matches it, apart from the density clamp.

## 5. Open questions and where the evidence is thin

- **No round 6 writer ran on these keys.** The 10 statuses are round 5 decisions that the R6 rules carried forward.
  We have not checked whether an R6 writer, with the R6 contract (coefficient type section, LSRK wrapper convention),
  would decide the same. For G3 and G2 we expect it would, because the contract's step 2 and its "must not choose"
  section did not change in substance [conjecture].
- **The writer session logs are not committed.** Each key has only `attempt.json` and `resolution.json`, so the
  writers' reasoning can be audited only through their `reason`, `notes` and `call_path` fields.
- **The harvest environment root itself was not inspected.** `status.json` names `/tmp/w0708/h3`, which this session
  cannot read. The environment findings rest on the committed `status.json`, the logs and the two Manifests.
- For G1, three things are **unknown**: whether the extension packages (Convex, ECOS, NLsolve; needs network) install on this VM, whether
  Trixi's PERK integrator accepts the caller's number types, and whether the PERK3 result can be certified exactly or
  only "within bound".
- "PERK2's order does not depend on the data" is still a **conjecture** (`DESIGN_FAMILY_CLAIMS.md` 7(iv)). It does
  not affect reach.
- The XCALibre class P rests on four independent writers' readings that agree with each other and with the upstream
  source quoted above. We did not attempt an injection, and per the contract should not.
