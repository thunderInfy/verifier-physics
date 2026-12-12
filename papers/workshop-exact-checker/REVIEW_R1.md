# Review round 1: text changes (notes N1-N7)

Line numbers are those of `main.tex` after this round. One commit per note. The body still ends on page 4
(`build.sh`); the new Appendix A adds one page after the references (6 -> 7 pages in all). The fault list of
Section 5 (lines 266-277), `docs/FAULTS.md` and the sentences on the Julia-source reader's faults were not touched:
another worker owns them, so the "now" wording inside the fault list (N5) is left to that worker.

## N1. Prior-tool search

- Intro, lines 81-87: "We know of no tool ...; our searches could have missed one" is replaced by what exists for
  parts of the problem (abstract interpretation of CFL and total-variation bounds [Phocus], a DSL pipeline that proves
  stability and conservation of the solvers it constructs [arXiv:2503.13877], CAD-derived von Neumann conditions
  [Levandovskyy and Martin], NodePy's SSP coefficients) and the scoped statement "In a literature search (December
  2026) we found none that takes a given scheme and a named property and returns an exact counterexample or a
  certificate a proof assistant replays."
- Related work, lines 100-105: the self-verifying finite-difference code generator (Correctness'17) is cited; Phocus
  and the DSL pipeline are placed against the checker (theirs: sound bounds for supported schemes / proofs for
  solvers built in the DSL; ours: a given update formula, an exact counterexample, a Farkas certificate Lean
  replays, or UNKNOWN when neither).
- `refs.bib`: `laurel2025phocus`, `shockconfidence2025` (no author field, by the naming rule), `nodepy2020`,
  `hueckelheim2017`, each checked against its DOI record (Crossref), arXiv or JOSS page. Differences from the brief:
  NodePy has five authors (Ketcheson, Ranocha, Parsani, Bin Waheed, Hadjimichael); Phocus has pages 1063-1091 in
  PACMPL 9(OOPSLA2), and we found no article number.
- **Long paper (not edited, for a decision):** `papers/scheme-claims/main.tex` makes the same claim twice:
  line ~1278, "We found no tool that returns a counterexample or an identity that a proof assistant checks for such
  a claim (two literature searches, below)", and line ~1296, "In two literature searches, which can miss things, we
  found no such checker and no benchmark of true/false claims about properties of numerical methods." Neither
  cites Phocus, the DSL pipeline or NodePy.

## N2. Self-contained sourcing

- Intro, lines 91-92: "our long manuscript names each source" is gone; the intro says "Appendix A lists the record
  and script behind every number."
- Appendix A, lines 304 to the end: one table, one row per key or group of keys, giving the record file (path in
  the repository) and the `paper_numbers.py` function (and the run script or test where there is one). Built from
  `AUDIT.md` section 4 and `paper_numbers.py`. It starts on its own page so the table stays with its heading.

## N3 + N4. Related work

- Lines 97-114, in the order the brief asks: the concession (SMT solvers and quantifier elimination decide the same
  sentences; z3 and cvc5 decided `diff.nc.unknown.coverage` cases left at UNKNOWN; "We contribute no new decision
  procedure."), then (a)-(d), one sentence each, then "These are supported on the cases tested." (d) points to
  Section 5 (`sec:limits`), where the blind spot is reported.
- (a) says the formal statements are written once "in one place a reviewer can read". The brief's wording was
  "written once and reviewed"; we did not write "reviewed", because What is trusted (line ~287) says no specialist
  reviewed the formal reading. If the claim-kind statements did get a review, (a) can say so.

## N4. No "X, not Y" constructions (rest of the paper)

- Abstract, lines 72-73: "this shows that a proof matches our formal statement, not that the statement means the
  claim" -> "Lean checks that each proof proves our formal statement; whether that statement captures the claim is a
  separate question (Section 4.3)."
- "tested, not proven" -> "tested, unproven": Fig. 1 caption (line 132), judge (line 141), replay module (line 149),
  What is trusted (line 285). The one in the fault list (line 270) is the record worker's.
- Design, line 207: the encoding is written "independently of the checker's checks".
- What is trusted, line 285: "not yet elsewhere (e.g. cell splitting)" -> "cell splitting has no such replay".
- "U instead of a guess" and "we only check a given bound" went with the related-work rewrite.
- Kept on purpose: the Lean section's "Acceptance guarantees ... It does not guarantee ..." (lines 249-251) is
  already two sentences, each stating one side of the guarantee boundary.

## N5. No project-status "now"

- Section 3, line 119: "We describe the checker at commit `cfae29c` (12 December 2026); the runs of Section 4 are
  earlier." `cfae29c` is the head of main when this round started; it is typed by hand because a commit of the
  text cannot name itself through a generated key. If main moves before the paper is frozen, this id must be
  updated by hand.
- "(47 kinds now" -> plain present tense (line 121); abstract "the checker now calls" -> "the fixed checker calls"
  (line 75); blind spot "This was fault 6, since fixed" -> "fixed before the commit Section 3 describes" (line 261).
- The "(now U)", "now padded outward", "now refused" etc. are all inside the fault list and are left to the record
  worker.

## N6. Sharpness of 1/3

- Workshop paper, lines 188-199: the paragraph "The bound 1/3 is ours, not a verdict" is replaced by "Every bound
  above 1/3 fails", the text of `PROPOSED_sharpness.md` edited to these rules (the file is deleted). Claims kept:
  proven (Lean) for every real c > 1/3, standard axioms only; the family is ours and neither the check nor Lean
  trusts it; the rational evaluations are tests only; `MonotoneOn3` glossed in one clause; the parametric check is
  outside the preregistered list of claim kinds. To fit the page, the Lean theorem is stated in words, without the
  display.
- Counts are generated: new keys `sharp.facts` (11), `sharp.theorems` (2) and `sharp.tested` (11) from
  `paper_numbers.py::rusanov_monotone_sharp` (reads the record and `tests/test_monotone_sharp.py`'s `CS`; asserts
  the row is VERIFIED and every axiom standard). `numbers.tex` of the long paper gains three lines; every old value is
  unchanged (lean_replay was re-run because `paper_numbers.py` is one of its hashed inputs, and gave its recorded
  values). The range of c tested (1/3 + 10^-12 to 1000) is not printed, so that no number is typed by hand.
- Long paper: the body (Section 2, after the Farkas identity) and the worked-example appendix say the same; "It did
  not certify that every bound above 1/3 fails" and "a derivation of ours, which no checker ran" are gone; the
  "what stays open" sentence drops the largest-bound item; the figure caption says the parametric check decides
  every c > 1/3. The test is renamed
  `test_sharpness_of_one_third_is_printed_as_the_parametric_check_proven_in_lean` and pins the new wording;
  `test_main_body_keeps_what_a_cut_may_not_remove` pins the new body label in place of the old one.

## N7. "Spellings"

- Design, line 203: "A case is one claim kind applied to one generated spec and parameter set." Blind spot, lines
  257 and 261: "spellings" -> "cases". `AUDIT.md` section 1 heading and table column follow; its quotations of the
  old text keep the old word.

## Also

- Small trims to keep the body on 4 pages (no claim removed): Fig. 1 caption, the Rusanov reading sentence (line
  171), the Farkas lead-in (line 183), "(irrational values)" (line 236), "from the standard axioms alone" (line
  250), Scope (line 280).
- `AUDIT.md` rows for N1, N3, N5 and N6 updated to the new text.
