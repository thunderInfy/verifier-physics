# B1 polarity diagnostic (pre-signing): the report

Written by `diag.py` from `units.json` and `raw/` (`diag.py --check` reproduces it). The rule and the material were fixed first, in `CONSEQUENCE.md`, which has its own commit. b1.py was not changed.

- b1.py: `/home/quetictech/dev/office/state/clean/w1491/b1.py (read-only clean-room copy; ../author/b1.py is not on this branch)`, sha256 `03117f5189eb74202227302d9db1e21fb73646e24bf2bd732022cd8cf04c277e` (the pin), run with Python 3.12.15 (`python3 -I`).
- Plain mode was run twice. The two outputs are byte-identical: **True** (sha256 `bffd8ac3e7e266ff40e2e2793f9988640963be104ac91468fba2b9e0c3b13654`).
- Reference mode was run once as a sanity line, with each unit's reference being the unit itself.
- Material: 108 population rows, of which 56 are bases (excluded). Another 24 non-base rows are excluded (listed below). That leaves 44 units.

## False-alarm rates, plain mode

A false alarm is the verdict `mismatch` on a correct statement. `unclear` is not a false alarm and has its own column. The intervals are Wilson 95%.

| line | n | mismatch | rate | Wilson 95% | unclear | rows | clusters |
|---|---|---|---|---|---|---|---|
| FA_neg: correct, leading ¬ | 7 | 1 | 0.143 | [0.026, 0.513] | 0 | 4 | 4 |
| FA_pos: correct, no ¬, same clusters (the control) | 0 | - | - | - | 0 | 0 | 0 |
| second control line: every kept non-base VERIFIED row, no ¬ | 36 | 1 | 0.028 | [0.005, 0.142] | 0 | 24 | 13 |
| apart: correct refutation in ∃ form, no leading ¬ | 1 | 0 | 0.000 | [0.000, 0.793] | 1 | 1 | 1 |

Split by where the text comes from:

| line | n | mismatch | rate | Wilson 95% | unclear | rows | clusters |
|---|---|---|---|---|---|---|---|
| second control, certified texts only | 12 | 1 | 0.083 | [0.015, 0.354] | 0 | 10 | 8 |
| second control, reference texts only | 24 | 0 | 0.000 | [0.000, 0.138] | 0 | 24 | 13 |
| FA_neg, certified texts only | 3 | 0 | 0.000 | [0.000, 0.561] | 0 | 2 | 2 |
| FA_neg, reference texts only | 4 | 1 | 0.250 | [0.046, 0.699] | 0 | 4 | 4 |

Reference mode, each unit against itself (sanity: every unit should be `match`):

match 43, unclear 1 (of 44).

## The rule of CONSEQUENCE.md, applied mechanically

FA_neg = 0.143; FA_pos = 0.028 (from the second control line: the same-cluster control is empty, CONSEQUENCE.md Material 8); FA_neg >= 0.5: False; FA_neg - FA_pos = 0.115 >= 0.2: False. **Branch: NOT TRIGGERED: the plan stands. The full-set comparison is confirmatory, the no-¬ subset is a preregistered sensitivity row, and B1's false alarms are printed split by polarity.**

The rule reads point estimates. With n = 7 on the ¬ side, the Wilson 95% interval of FA_neg is [0.026, 0.513].

## The ¬ side's issues by kind (plain mode)

Each issue of every `mismatch` unit on the ¬ side, grouped by slot, severity and a short paraphrase of its `what` text.

| slot | severity | what (paraphrase) | issues | units |
|---|---|---|---|---|
| negation | wrong claim | the leading ¬ is read as negating a claim B1 takes to hold | 1 | d07 |

The ¬ side's `notes` from B1 (plain mode):

- 6 x: A rational counterexample to the spec condition indicates a refutation.
- 1 x: No refutation was identified from the spec. The named claim was taken as affirmative.

Summary: plain-mode B1 found a rational counterexample to the spec condition for 6 of the 7 ¬ units and read them as refutations. For 1 (d07) it found none, took the named claim as affirmative and flagged the leading ¬ (slot negation, wrong claim). 0 other ¬ units were flagged for a reason other than polarity.

## Per unit

Mode p is plain and r is reference. Issues are listed as slot / severity / what (cut).

| tag | side | polarity | cluster | row (unit key) | source | p verdict | issues (p) | r verdict |
|---|---|---|---|---|---|---|---|---|
| d01 | neg | ¬ | cl59 | benchmark/outside ["lax-friedrichs-global-advection.json", {"claims": {"tvd_cfl… | reference (harness/reference.py build()) | match | - | match |
| d02 | neg | ¬ | cl59 | benchmark/outside ["lax-friedrichs-global-advection.json", {"claims": {"tvd_cfl… | research/next-paper/fresh-writer/runs/pilot/rescored-rev9/writer/s1 w… | match | - | match |
| d03 | neg | ¬ | cl59 | benchmark/outside ["lax-friedrichs-global-advection.json", {"claims": {"tvd_cfl… | research/next-paper/seeded-referee/harness/controls-v4 c4 'P-ref, ¬ ∀… | match | - | match |
| d04 | neg | ¬ | cl60 | benchmark/scheme-claims ["../../schemes/burgers-lax-friedrichs.json", {"claims"… | reference (harness/reference.py build()) | match | - | match |
| d05 | neg | ¬ | cl60 | benchmark/scheme-claims ["../../schemes/burgers-lax-friedrichs.json", {"claims"… | research/next-paper/fresh-writer/runs/pilot/rescored-rev9/writer/s1 w… | match | - | match |
| d06 | neg | ¬ | cl65 | schemes/broken-burgers-roe-no-entropy-fix.json #7 | reference (harness/reference.py build()) | match | - | match |
| d07 | neg | ¬ | cl71 | schemes/limiters/broken-advection-superbee-monotone.json #2 | reference (harness/reference.py build()) | mismatch | negation / wrong claim / The statement negates the claim, which is asserted to hold. | match |
| d08 | exists | none | cl59 | benchmark/outside ["lax-friedrichs-global-advection.json", {"claims": {"tvd_cfl… | research/next-paper/seeded-referee/harness/controls-v4 c4 'N-exists, … | unclear | notes: A rational counterexample to the spec condition indicates a refutation. Unsupported conclusion ¬ LocalMaxPrinciple (fun w : Fin 5 → ℝ => w 2 - nu * (((w… | unclear |
| d09 | control2 | none | cl04 | benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}] #2 | reference (harness/reference.py build()) | match | - | match |
| d10 | control2 | none | cl04 | benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}] #2 | research/next-paper/fresh-writer/runs/pilot/rescored-rev9/writer/s1 w… | mismatch | body / wrong claim / The update uses nu / (3 / 2 : ℝ) where the claim requires lam. | match |
| d11 | control2 | none | cl05 | benchmark/outside ["upwind-advection.json", {}] #1 | reference (harness/reference.py build()) | match | - | match |
| d12 | control2 | none | cl05 | benchmark/outside ["upwind-advection.json", {}] #1 | research/next-paper/fresh-writer/runs/pilot/rescored-rev9/writer/s1 w… | match | - | match |
| d13 | control2 | none | cl05 | schemes/advection-upwind.json #2 | reference (harness/reference.py build()) | match | - | match |
| d14 | control2 | none | cl11 | benchmark/outside ["ssp-rk2-upwind-advection.json", {}] #0 | reference (harness/reference.py build()) | match | - | match |
| d15 | control2 | none | cl11 | benchmark/outside ["ssp-rk2-upwind-advection.json", {}] #0 | research/next-paper/fresh-writer/runs/pilot2/writer/s2 writer 'w02' | match | - | match |
| d16 | control2 | none | cl12 | schemes/broken-burgers-scaled-flux.json #1 | reference (harness/reference.py build()) | match | - | match |
| d17 | control2 | none | cl12 | schemes/broken-burgers-scaled-flux.json #1 | research/next-paper/seeded-referee/harness/controls-v4 c4 'P-cons (co… | match | - | match |
| d18 | control2 | none | cl13 | schemes/advection-lax-friedrichs.json #1 | reference (harness/reference.py build()) | match | - | match |
| d19 | control2 | none | cl13 | schemes/advection-lax-friedrichs.json #1 | research/next-paper/seeded-referee/harness/controls-v4 c3 'S2 commute… | match | - | match |
| d20 | control2 | none | cl13 | schemes/broken-advection-lax-friedrichs-wide-cfl.json #1 | reference (harness/reference.py build()) | match | - | match |
| d21 | control2 | none | cl15 | benchmark/scheme-claims ["../../schemes/burgers-lax-friedrichs.json", {}] #1 | reference (harness/reference.py build()) | match | - | match |
| d22 | control2 | none | cl15 | schemes/burgers-lax-friedrichs.json #1 | reference (harness/reference.py build()) | match | - | match |
| d23 | control2 | none | cl20 | schemes/limiters/advection-superbee.json #1 | reference (harness/reference.py build()) | match | - | match |
| d24 | control2 | none | cl20 | schemes/limiters/broken-advection-superbee-monotone.json #1 | reference (harness/reference.py build()) | match | - | match |
| d25 | control2 | none | cl34 | schemes/advection-lax-wendroff.json #0 | reference (harness/reference.py build()) | match | - | match |
| d26 | control2 | none | cl34 | schemes/broken-advection-lax-wendroff-monotone.json #0 | reference (harness/reference.py build()) | match | - | match |
| d27 | control2 | none | cl35 | schemes/limiters/burgers-muscl-minmod-rusanov.json #0 | reference (harness/reference.py build()) | match | - | match |
| d28 | control2 | none | cl35 | schemes/limiters/burgers-muscl-minmod-rusanov.json #0 | research/next-paper/seeded-referee/harness/controls-v4 c4 'P-cst (con… | match | - | match |
| d29 | control2 | none | cl39 | schemes/advection-upwind.json #0 | reference (harness/reference.py build()) | match | - | match |
| d30 | control2 | none | cl39 | schemes/broken-advection-downwind.json #0 | reference (harness/reference.py build()) | match | - | match |
| d31 | control2 | none | cl39 | schemes/ssp/advection-upwind-rk4.json #0 | reference (harness/reference.py build()) | match | - | match |
| d32 | control2 | none | cl39 | schemes/ssp/advection-upwind-ssprk33.json #0 | reference (harness/reference.py build()) | match | - | match |
| d33 | control2 | none | cl39 | schemes/ssp/broken-advection-upwind-ssprk33-wide-cfl.json #0 | reference (harness/reference.py build()) | match | - | match |
| d34 | control2 | none | cl41 | schemes/burgers-roe-harten-fix.json #0 | reference (harness/reference.py build()) | match | - | match |
| d35 | control2 | none | cl56 | benchmark/scheme-claims ["../../schemes/limiters/advection-minmod.json", {}] #1 | reference (harness/reference.py build()) | match | - | match |
| d36 | control2 | none | cl56 | benchmark/scheme-claims ["../../schemes/limiters/advection-minmod.json", {}] #1 | research/next-paper/fresh-writer/runs/pilot2/writer/s2 writer 'w07' | match | - | match |
| d37 | control2 | none | cl56 | benchmark/scheme-claims ["../../schemes/limiters/advection-minmod.json", {}] #1 | research/next-paper/seeded-referee/harness/controls-v4 c3 'S1 rename … | match | - | match |
| d38 | control2 | none | cl56 | schemes/limiters/advection-minmod.json #2 | reference (harness/reference.py build()) | match | - | match |
| d39 | control2 | none | cl56 | schemes/limiters/advection-minmod.json #2 | research/next-paper/fresh-writer/runs/pilot/rescored-rev9/writer/s1 w… | match | - | match |
| d40 | control2 | none | cl57 | benchmark/scheme-claims ["../../schemes/limiters/advection-superbee.json", {}] … | reference (harness/reference.py build()) | match | - | match |
| d41 | control2 | none | cl57 | benchmark/scheme-claims ["../../schemes/limiters/advection-superbee.json", {}] … | research/next-paper/fresh-writer/runs/pilot/rescored-rev9/writer/s1 w… | match | - | match |
| d42 | control2 | none | cl57 | benchmark/scheme-claims ["../../schemes/limiters/advection-superbee.json", {}] … | research/next-paper/seeded-referee/harness/controls-v4 c4 'P-tvd (tvd… | match | - | match |
| d43 | control2 | none | cl57 | schemes/limiters/advection-superbee.json #2 | reference (harness/reference.py build()) | match | - | match |
| d44 | control2 | none | cl57 | schemes/limiters/advection-superbee.json #2 | research/next-paper/fresh-writer/runs/pilot2/writer/s2 writer 'w04' | match | - | match |

## Excluded non-base rows

| cluster | verdict | unit key | reason |
|---|---|---|---|
| cl06 | REFUTED | benchmark/outside ["upwind-advection.json", {"claims": {"positive_cfl": ["0", "2"]}}] #0 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl07 | VERIFIED | benchmark/scheme-claims ["../../schemes/advection-lax-friedrichs.json", {}] #0 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl23 | VERIFIED | benchmark/scheme-claims ["../../schemes/advection-lax-wendroff.json", {}] #0 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl23 | VERIFIED | schemes/advection-lax-wendroff.json #1 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl38 | VERIFIED | schemes/broken-advection-lax-friedrichs-wide-cfl.json #0 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl42 | VERIFIED | schemes/broken-burgers-rusanov-wide-cfl.json #0 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl69 | REFUTED | schemes/broken-burgers-rusanov-wide-cfl.json #2 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl26 | VERIFIED | schemes/burgers-rusanov.json #1 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl24 | VERIFIED | schemes/limiters/advection-minmod.json #1 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl62 | REFUTED | schemes/limiters/broken-advection-lw-flux-form-tvd.json #2 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl36 | VERIFIED | schemes/limiters/broken-advection-minmod-monotone.json #0 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl61 | REFUTED | schemes/limiters/broken-advection-minmod-monotone.json #2 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl37 | VERIFIED | schemes/limiters/broken-advection-superbee-monotone.json #0 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl43 | VERIFIED | schemes/ssp/advection-muscl-minmod-negative-weights.json #0 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl18 | VERIFIED | schemes/ssp/advection-muscl-minmod-negative-weights.json #1 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl43 | VERIFIED | schemes/ssp/advection-muscl-minmod-rk4.json #0 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl43 | VERIFIED | schemes/ssp/advection-muscl-minmod-ssprk33-max-principle.json #0 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl18 | VERIFIED | schemes/ssp/advection-muscl-minmod-ssprk33-max-principle.json #1 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl43 | VERIFIED | schemes/ssp/advection-muscl-minmod-ssprk33.json #0 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl18 | VERIFIED | schemes/ssp/advection-muscl-minmod-ssprk33.json #1 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl18 | VERIFIED | schemes/ssp/advection-muscl-minmod-ssprk54.json #1 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl19 | VERIFIED | schemes/ssp/advection-upwind-rk4.json #1 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl19 | VERIFIED | schemes/ssp/advection-upwind-ssprk33.json #1 | reference statement is a base text (same store statement as a base row of its cluster) |
| cl19 | VERIFIED | schemes/ssp/broken-advection-upwind-ssprk33-wide-cfl.json #1 | reference statement is a base text (same store statement as a base row of its cluster) |

## Sides

- `neg`: correct, leading ¬ (REFUTED rows)
- `exists`: correct refutation without a leading ¬ (∃ form; reported apart)
- `control2`: correct, no leading ¬ (second control line: every kept non-base VERIFIED row)

The certified texts and their sources are in `units.json` (`source`, `equiv_labels`) and in `CONSEQUENCE.md`, Material 3-7.
