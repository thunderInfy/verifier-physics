"""J0 prep: which paper sentences, numbers and doc rows rest on a verdict of the Julia-source reader, and the full list
of reader YES verdicts (VERIFIED / VERIFIED-UNDER) they rest on, with whether Julia has ever loaded the toy and run its
flux (a live end-to-end Julia label).

    uv run python benchmark/ec_s4/v4/j0_inventory.py            # writes out/j0/INVENTORY.md and out/j0/yes_verdicts.json
    uv run python benchmark/ec_s4/v4/j0_inventory.py --check    # exit 1 if either file differs from a fresh build

Read-only on every record. What is generated and what was traced by hand:
- The paper / doc locations (PAPER_ITEMS, DOC_ITEMS) were traced by hand: a person read the two papers and the docs and
  wrote one entry per sentence group, with a text anchor. The script finds each anchor (it must occur exactly once),
  prints its line, reads the macro values from the paper's numbers.tex and hashes every record the entry names.
- The YES verdicts are generated from the records: the A7 STEP 2 per-case rows (out/a7/step2_*.json: every toy set,
  C3 and the frozen reader's toy files, for main before A7 and main now), round 2 from the frozen rerun rows
  (a3prime/rerun/mutation/cases_<B>.jsonl, which A7's STEP 2 compares with) and, for the a4 stack, the change list of
  the latest a4 record (out/a4/sv/r2.json), the frozen reader's verdicts in out/a6/which.json, and the toys the papers
  cite as false yeses (CITED_FALSE, its keys traced by hand, its verdicts read from each toy's record on main).
- The Julia labels are generated from every Julia record under out/ and the round-2 differential rerun.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EC = HERE.parent
ROOT = EC.parents[1]
OUT = HERE / "out"
J0 = OUT / "j0"
YES = ("VERIFIED", "VERIFIED-UNDER")
SC = "papers/scheme-claims/main.tex"
WS = "papers/workshop-exact-checker/main.tex"
WSS = "papers/workshop-exact-checker-supplement/main.tex"   # the workshop paper's public supplement (its own numbers.tex)
PAPERS = (SC, WS, WSS)
# The reporting rule for VERIFIED-UNDER (amendment 20261211T134848Z part 5): every report naming that verdict carries
# this sentence verbatim (tests/test_ec_s4_v4_a4n.py, PHYSICAL).
PHYSICAL = ("hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common "
            "case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error "
            "bound would be its own amendment)")

# ---------------------------------------------------------------------------------------------- hand-traced locations
# kind: "yes-true"  = the text is true only if the yes verdicts it rests on are right (J0 reruns them);
#       "yes-false" = the text says these yes verdicts were false (Julia already showed it; J0 should refuse them);
#       "no-only"   = rests on REFUTED / UNKNOWN verdicts only (J0 does not rerun them);
#       "count"     = a count of faults or rows (rests on the fault rows, which rest on the toys above).
# rests: the verdict groups (keys of GROUPS below) the text rests on.

A4REC = "benchmark/ec_s4/v4/out/STEP2_A4.md"
PAPER_ITEMS = [
    dict(file=SC, anchor=r"and five in a reader under development, which were fixed by refusing", kind="yes-false",
         section="Abstract",
         text="We know of \\rn{faults.told} faults ..., and in a reader under development two false VERIFIED-UNDER "
              "verdicts and three false V verdicts (all six fixed).",
         macros=["faults.told"], rests=["fault8", "fault9", "fault10", "fault11", "fault12"],
         records=["docs/FAULTS.md"],
         note="The words 'two ... three ... (all six fixed)' are literals, not macros: they count fault rows, not "
              "toys (two VERIFIED-UNDER faults, 8 and 9; three VERIFIED faults, 10, 11 and 12, fault 12 being "
              "VERIFIED-UNDER in the A4 stack); 'six' adds the checker's 'one a false V' of the same sentence. The "
              "false REFUTED verdicts (fault 10's R16, the a7 toy D17 of fault 12) are not mentioned there."),
    dict(file=SC, anchor=r"\\emph\{Fault 8 \(2026-12-11\): a false", kind="yes-false", section="Trust: fault 8",
         text="Fault 8: A4 as merged gave VERIFIED-UNDER on W7, W8 (false); labels not true over their region on W1, "
              "W2 and at V1's sliver point; Julia's BigFloat point x=101/99, y=1 takes the series branch, "
              "\\rn{eca4.sliver} from the log mean.",
         macros=["eca4.sliver"], rests=["fault8", "a4v-V1"],
         records=["benchmark/ec_s4/v4/out/a4/a4v_on_main.json", "benchmark/ec_s4/v4/out/a4/julia_sliver_a4v.json",
                  A4REC]),
    dict(file=SC, anchor=r"none was found on an evaluation-set target, and on rerunning every set no", kind="yes-true",
         section="Trust: fault 8",
         text="none was found on an evaluation-set target, and on rerunning every set no verdict, reason, tag or "
              "label head changed.",
         macros=[], rests=["sets@a4-executed-threshold"], records=[A4REC]),
    dict(file=SC, anchor=r"The \\rn\{eca4\.merged\.wrong\} toys that A4 as merged answered", kind="no-only",
         section="Trust: fault 8",
         text="The \\rn{eca4.merged.wrong} toys that A4 as merged answered VERIFIED-UNDER are all U.",
         macros=["eca4.merged.wrong"], rests=["fault8"], records=[A4REC],
         note="True as printed rests on the four toys now being UNKNOWN; that they were VERIFIED-UNDER at merge is "
              "the yes-false half (fault8)."),
    dict(file=SC, anchor=r"\\emph\{Fault 9 \(2026-12-11\): a second false", kind="yes-false", section="Trust: fault 9",
         text="Fault 9: A4 gave VERIFIED-UNDER on Z2, Z4, Z5, Z6, Z7, false in Julia; 'on 11 of the 12 toys "
              "Z1--Z12'.",
         macros=[], rests=["fault9"],
         records=["benchmark/ec_s4/v4/out/a4/al/a4l_on_main.json",
                  "benchmark/ec_s4/v4/out/a4/al/julia_allowlist_a4l.json",
                  "benchmark/ec_s4/v4/out/a4/al/RESULTS_AL.md"],
         note="Literals: 'five', '11 of the 12'. The six VERIFIED-UNDER on Z1, Z3, Z8, Z9, Z11, Z12 at that time "
              "(Z10 was UNKNOWN) are yes-true by implication (not called false); none had a live end-to-end Julia label (Julia ran the "
              "helper only, on Z2/Z4-Z7)."),
    dict(file=SC, anchor=r"set no verdict, reason, tag or label changed, so no evaluated claim was affected under round 2's text-level",
         kind="yes-true", section="Trust: fault 9",
         text="on rerunning every set no verdict, reason, tag or label changed, so no evaluated claim was affected.",
         macros=[], rests=["sets@a4-allowlist"], records=["benchmark/ec_s4/v4/out/a4/al/RESULTS_AL.md"]),
    dict(file=SC, anchor=r"\\emph\{Fault 10 \(2026-12-11\): a false \\V\{\}, and once a false \\R", kind="yes-false",
         section="Trust: fault 10",
         text="Fault 10: twelve toys V (B1-B6, B9-B11, B13-B15), false in Julia; then main wrong on 15 of the 40 "
              "index-allowlist toys: false V on 14, false R on R16; 27 toys in all.",
         macros=[], rests=["fault10"],
         records=["benchmark/ec_s4/v4/out/a2x/toys_a2x_main.json", "benchmark/ec_s4/v4/out/a2x/julia_a2x.json",
                  "benchmark/ec_s4/v4/out/ix/toys_ix_main.json", "benchmark/ec_s4/v4/out/ix/julia_ix.json"],
         note="Literals: 'twelve', '15 of its 40', '14', 'R16', '27'. R16 (false REFUTED) is the one no-only item."),
    dict(file=SC, anchor=r"changed and round 2 has no false verdict under its text-level check \(fault 8\), so no evaluated claim was affected at",
         kind="yes-true", section="Trust: fault 10",
         text="On rerunning every set after each fix, no verdict on an existing set changed and round 2 has no false "
              "verdict, so no evaluated claim was affected; all 27 toys are U.",
         macros=[], rests=["sets@ix", "r2"],
         records=["benchmark/ec_s4/v4/out/ix/STEP2_IX.md", "benchmark/ec_s4/v4/out/a2x/STEP2_A2X.md"],
         note="'all 27 toys are U' is no-only."),
    dict(file=SC, anchor=r"\\emph\{Fault 11 \(2026-12-11\): a false \\V\{\} on a method", kind="yes-false",
         section="Trust: fault 11",
         text="Fault 11: K1, S1, S2 came out V; Julia has no method (MethodError).",
         macros=[], rests=["fault11"],
         records=["benchmark/ec_s4/v4/out/a6/s/main/toys_a6s.json",
                  "benchmark/ec_s4/v4/out/a6/s/main/julia_a6s.json"],
         note="Literal: 'three'."),
    dict(file=SC, anchor=r"evaluated claim was affected at that level\. It is fixed by refusing \(the entry's commit \\code\{3cf14112\}",
         kind="yes-true", section="Trust: fault 11",
         text="On rerunning every set, round 2 is unchanged and no set has a false verdict, so no evaluated claim was "
              "affected. ... Four of the new toys, whose method Julia does call, are refused too.",
         macros=[], rests=["sets@a6s", "r2"], records=["benchmark/ec_s4/v4/out/a6/s/STEP2_A6S.md"],
         note="'Four ... refused too' is no-only (UNKNOWN on toys whose Julia pick is the read method)."),
    dict(file=SC, anchor=r"\\emph\{Fault 12 \(2026-12-12\): false \\V\{\} verdicts where Julia", kind="yes-false",
         section="Trust: fault 12",
         text="Fault 12: the fifth-fault sweep (53 toys F1-F53, on main at ce26492b): a false yes on 17 of the 53 in "
              "each stack (16 in both, F48 full stack only, F2 A4 stack only), no false R; A7's own 35 toys: main "
              "false on 12 in each stack.",
         macros=[], rests=["fault12"],
         records=["benchmark/ec_s4/v4/out/f5/main/toys_f5.json", "benchmark/ec_s4/v4/out/f5/main/julia_f5.json",
                  "benchmark/ec_s4/v4/out/a7/main/toys_a7_main.json", "benchmark/ec_s4/v4/out/a7/julia_a7.json"],
         note="Literals: '53', '17', 'Sixteen', 'F48', 'F2', '35', '12'. Of the 12 a7 toys per stack, 11 are false "
              "yeses and D17 is a false REFUTED (section 3d)."),
    dict(file=SC, anchor=r"give no false verdict in either stack, and the seven yeses left in each are entropy",
         kind="yes-true", section="Trust: fault 12",
         text="Rerun under A7, with the index allowlist of fault 10, the 53 sweep toys give no false verdict in either "
              "stack, and the seven yeses left in each are entropy conservative in Julia.",
         macros=[], rests=["sets@a7"],
         records=["benchmark/ec_s4/v4/out/a7/f5/toys_f5_a7.json", "benchmark/ec_s4/v4/out/f5/main/julia_f5.json"],
         note="The seven yeses per stack are the f5 keys still yes in 'main now (A7)' (section 3b)."),
    dict(file=SC, anchor=r"more: on the toys V1, V4 and V5 of the A4 amendment", kind="yes-false",
         section="Trust: fault 12",
         text="A7's rerun of the existing sets found three more: on the toys V1, V4 and V5 of the A4 amendment, "
              "main's VERIFIED-UNDER certified a flux whose only ln_mean takes BigFloat or Float32 arguments "
              "(MethodError).",
         macros=[], rests=["fault12"],
         records=["benchmark/ec_s4/v4/out/a7/STEP2_A7.md", "benchmark/ec_s4/v4/out/a7/julia_existing.json",
                  "benchmark/ec_s4/v4/out/a7/A4V_SCORING.md"]),
    dict(file=SC, anchor=r"unchanged under A7, so no evaluated claim was affected", kind="yes-true",
         section="Trust: fault 12",
         text="Round 2 is unchanged under A7, so no evaluated claim was affected; three verdicts on evaluated sets "
              "became U ...",
         macros=[], rests=["sets@a7", "r2"], records=["benchmark/ec_s4/v4/out/a7/STEP2_A7.md"],
         note="'three verdicts ... became U' is no-only."),
    dict(file=SC, anchor=r"Faults 8 to 12 have one shape", kind="yes-false", section="Trust: faults 8-12 summary",
         text="Faults 8 to 12 have one shape: each time the reader certified code it had not read, or code Julia "
              "would not run ... five times, on 2026-12-11 and 2026-12-12, a rule that listed the bad cases let "
              "unread code through.",
         macros=[], rests=["fault8", "fault9", "fault10", "fault11", "fault12"], records=[]),
    dict(file=SC, anchor=r"on scratch sources; none changed an evaluated claim", kind="yes-true",
         section="Development: A reader of Julia source",
         text="This reader is a prototype under active fault-finding. In two days we found five fault families in "
              "it, faults 8 to 12 ...; none changed an evaluated claim.",
         macros=[], rests=["fault8", "fault9", "fault10", "fault11", "fault12", "sets@a4-executed-threshold",
                           "sets@a4-allowlist", "sets@ix", "sets@a6s", "sets@a7", "r2"],
         records=[A4REC, "benchmark/ec_s4/v4/out/ix/STEP2_IX.md", "benchmark/ec_s4/v4/out/a6/s/STEP2_A6S.md",
                  "benchmark/ec_s4/v4/out/a7/STEP2_A7.md"],
         note="'five fault families' counts fault rows (yes-false); 'none changed an evaluated claim' is yes-true on "
              "every set at each amendment's STEP 2."),
    dict(file=SC, anchor=r"the frozen reader says \\V\{\} of a method Julia", kind="yes-false",
         section="Development: A reader of Julia source",
         text="on our toy M6 ... the frozen reader says V of a method Julia never calls. The newer reader (v4 with "
              "A6) refuses that case (U).",
         macros=[], rests=["a6-M6"], records=["benchmark/ec_s4/v4/out/a6/toys_a6.json",
                                              "benchmark/ec_s4/v4/out/a6/julia_a6.json"]),
    dict(file=SC, anchor=r"Julia's \\code\{which\(\)\} for the \\rn\{ecdispatch\.n\}", kind="yes-true",
         section="Development: A reader of Julia source",
         text="checked against Julia's which() for the \\rn{ecdispatch.n} cases whose function has more than one "
              "method, \\rn{ecdispatch.k} verdicts depend on it, and \\rn{ecdispatch.nc} cases could not be checked.",
         macros=["ecdispatch.n", "ecdispatch.k", "ecdispatch.nc"], rests=["which"],
         records=["benchmark/ec_s4/v4/out/a6/which.json", "benchmark/ec_s4/v4/out/a6/WHICH_A6.md"],
         note="Rests on the frozen reader's decided verdicts on 99 C3 / round-2 cases (VERIFIED and REFUTED) and on "
              "Julia's which() (load + method pick, no flux value)."),
    dict(file=SC, anchor=r"The newer reader also has a verdict \\textsf\{VERIFIED-UNDER\}", kind="yes-true",
         section="Development: A reader of Julia source",
         text="the drop in v4's V is a relabelling to VERIFIED-UNDER, the same reading with its hypothesis now "
              "stated, not a loss.",
         macros=[], rests=["r2", "sets@a4-executed-threshold"], records=[A4REC]),
    dict(file=SC, anchor=r"are now \\U\{\} ``series branch'' \(\\rn\{eca4\.loss\.a\}", kind="no-only",
         section="Development: A reader of Julia source",
         text="on the not-EC cases of our second round ..., \\rn{eca4.loss} that were R are now U 'series branch' "
              "(\\rn{eca4.loss.a}, \\rn{eca4.loss.b} and \\rn{eca4.loss.c} in its three batches), with no false "
              "verdict among them.",
         macros=["eca4.loss", "eca4.loss.a", "eca4.loss.b", "eca4.loss.c"], rests=["r2-loss"], records=[A4REC]),
    dict(file=SC, anchor=r"This step gave a false \\textsf\{VERIFIED-UNDER\} on two of our toys", kind="yes-false",
         section="Development: A reader of Julia source",
         text="This step gave a false VERIFIED-UNDER on two of our toys in its first version (fault 8) and on five "
              "more ... (fault 9), and the reader's index rule gave a wrong verdict on 27 (fault 10), its method "
              "resolution on three (fault 11), and its reading of dispatch types, type annotations and package code "
              "on 17 of the 53 toys of a sweep in each stack and on three of this step's own toys (fault 12); all "
              "five were found by our own toys and fixed by refusing.",
         macros=[], rests=["fault8", "fault9", "fault10", "fault11", "fault12"],
         records=[A4REC, "benchmark/ec_s4/v4/out/a7/STEP2_A7.md"]),
    dict(file=SC, anchor=r"in the checking itself: ten fixed \(one of them latent, five in a reader under development\)",
         kind="count", section="Conclusions",
         text="... the \\rn{faults.told} faults we know of in the checking itself: ten fixed (one of them latent, five "
              "in a reader under development), one closed by a deny-list ...",
         macros=["faults.told"], rests=["fault8", "fault9", "fault10", "fault11", "fault12"],
         records=["docs/FAULTS.md"], note="Literals: 'ten', 'five'."),
    dict(file=SC, anchor=r"one on the Lean path, one on the trajectory tool, five on the Julia source reader \(faults 8 to 12\)",
         kind="count", section="Appendix: the rows of docs/FAULTS.md",
         text="The \\rn{faults.told} faults ... are \\rn{faults.told.rows} rows: ..., five on the Julia source reader "
              "(faults 8 to 12) ...",
         macros=["faults.told", "faults.told.rows", "faults.rows"],
         rests=["fault8", "fault9", "fault10", "fault11", "fault12"],
         records=["docs/FAULTS.md"]),
    # The workshop paper (SCLIT draft, w1311, 2026-12-12) keeps a compact "Known faults" paragraph; its full list and
    # its number sources moved to the supplement (WSS). Re-traced by hand: the same sentence groups, the same groups
    # rested on; the end-to-end run cited is now J0b's on round 2, stored (all yes cases labelled EC).
    # Re-worded after the review of 2026-12-13 (fault families, J0b sentence in plain words); same groups rested on.
    dict(file=WS, anchor=r"We list \\rn\{faults\.told\} fault families in the checking itself", kind="count",
         section="Known faults",
         text="We list \\rn{faults.told} fault families in the checking itself, selected from \\rn{faults.rows} "
              "fault-log rows (the list and the log: Supplement F). ... Faults (8)--(12) are in a prototype reader of "
              "Julia source outside this paper.",
         macros=["faults.told", "faults.rows"], rests=["fault8", "fault9", "fault10", "fault11", "fault12"],
         records=["docs/FAULTS.md"]),
    dict(file=WS, anchor=r"In a separate test of that reader, a runtime check kept all", kind="yes-true",
         section="Known faults",
         text="In a separate test of that reader, a runtime check kept all \\rn{ecj0b.rtwos.kept} of the "
              "\\rn{ecj0b.rtwos.yes} cases it had accepted and refused \\rn{ecj0b.rtwos.refused}; all "
              "\\rn{ecj0b.rtwos.ec} were labelled entropy-conservative, so this set cannot show how often the check "
              "catches a false acceptance. Beyond the wrong empty-domain VERIFIEDs above, we know of no other wrong "
              "VERIFIED or REFUTED in the audited runs that these faults cause.",
         macros=["ecj0b.rtwos.kept", "ecj0b.rtwos.yes", "ecj0b.rtwos.refused", "ecj0b.rtwos.ec"],
         rests=["sets@a4-executed-threshold", "sets@a4-allowlist", "sets@ix", "sets@a6s", "sets@a7", "r2"],
         records=[A4REC, "benchmark/ec_s4/v4/out/ix/STEP2_IX.md", "benchmark/ec_s4/v4/out/a6/s/STEP2_A6S.md",
                  "benchmark/ec_s4/v4/out/a7/STEP2_A7.md", "benchmark/ec_s4/v4/out/r2_stored/j0b/j0b_r2.json"]),
    dict(file=WSS, anchor=r"We list \\rn\{faults\.told\} fault families in the checking itself", kind="count",
         section="F. Known faults",
         text="We list \\rn{faults.told} fault families in the checking itself, selected from the \\rn{faults.rows} "
              "rows of the fault log: ... "
              "(8)--(12) Five faults of one shape in a prototype Julia-source reader ... that certified code it had "
              "not read or Julia would not run ... Found 2026-12-11/12, four by our toy sweeps.",
         macros=["faults.told", "faults.rows"], rests=["fault8", "fault9", "fault10", "fault11", "fault12"],
         records=["docs/FAULTS.md"]),
    dict(file=WSS, anchor=r"The reader's gate J0b, run end to end on round~2's stored cases", kind="yes-true",
         section="F. Known faults",
         text="each closed by default refusal; at the text level (no package load), no claim changed. The reader's "
              "gate J0b, run end to end on round 2's stored cases, keeps all \\rn{ecj0b.rtwos.kept} of the "
              "\\rn{ecj0b.rtwos.yes} yes cases and refuses \\rn{ecj0b.rtwos.refused}, but all \\rn{ecj0b.rtwos.ec} of "
              "these yes cases are labelled EC, so the run measures J0b's coverage, not its power to refuse a false yes.",
         macros=["ecj0b.rtwos.kept", "ecj0b.rtwos.yes", "ecj0b.rtwos.refused", "ecj0b.rtwos.ec"],
         rests=["sets@a4-executed-threshold", "sets@a4-allowlist", "sets@ix", "sets@a6s", "sets@a7", "r2"],
         records=[A4REC, "benchmark/ec_s4/v4/out/ix/STEP2_IX.md", "benchmark/ec_s4/v4/out/a6/s/STEP2_A6S.md",
                  "benchmark/ec_s4/v4/out/a7/STEP2_A7.md", "benchmark/ec_s4/v4/out/r2_stored/j0b/j0b_r2.json"]),
    dict(file=WSS, anchor=r"\\code\{faults\.rows\}, \\code\{faults\.told\} & the table of", kind="count",
         section="A. Where each number comes from",
         text="faults.rows, faults.told: the table of docs/FAULTS.md (known_faults).",
         macros=["faults.rows", "faults.told"], rests=["fault8", "fault9", "fault10", "fault11", "fault12"],
         records=["docs/FAULTS.md"]),
]

DOC_ITEMS = [
    dict(file="docs/FAULTS.md", anchor=r"\| 2026-12-11 \| A fault of the Julia source reader under development",
         kind="yes-false", text="Row: fault 8 (A4 as merged, false VERIFIED-UNDER on W7, W8).", rests=["fault8"]),
    dict(file="docs/FAULTS.md", anchor=r"\| 2026-12-11 \| A second fault of the Julia source reader", kind="yes-false",
         text="Row: fault 9 (false VERIFIED-UNDER on Z2, Z4-Z7).", rests=["fault9"]),
    dict(file="docs/FAULTS.md", anchor=r"\| 2026-12-11 \| A third fault of the Julia source reader", kind="yes-false",
         text="Row: fault 10 (false VERIFIED on B and R toys, false REFUTED on R16).", rests=["fault10"]),
    dict(file="docs/FAULTS.md", anchor=r"\| 2026-12-11 \| A fourth fault of the Julia source reader", kind="yes-false",
         text="Row: fault 11 (false VERIFIED on K1, S1, S2).", rests=["fault11"]),
    dict(file="docs/FAULTS.md", anchor=r"\| 2026-12-12 \| A fifth fault of the Julia source reader", kind="yes-false",
         text="Row: fault 12 (false VERIFIED / VERIFIED-UNDER on 17 of the 53 f5 toys per stack, 12 a7 toys per "
              "stack, a4v V1, V4, V5); also 'no evaluated claim affected', yes-true on every set at A7's STEP 2.",
         rests=["fault12", "sets@a7", "r2"]),
    dict(file="docs/TRUST.md", anchor=r"^### Known failures of the checking outside the package", kind="yes-false",
         text="Five bullets (faults 8-12), each also saying 'on no eval-set target (STEP 2: no verdict ... change on "
              "any set; no evaluated claim affected)', which is yes-true on every set.",
         rests=["fault8", "fault9", "fault10", "fault11", "fault12", "sets@a4-executed-threshold",
                "sets@a4-allowlist", "sets@ix", "sets@a6s", "sets@a7", "r2"]),
]

# The toys the papers cite as false yeses (hand-traced from the paper text): group -> (toy set, record on main,
# stack key in the row, entries). Each verdict is read from that record.
CITED_FALSE = {
    "fault8": ("a4v", "a4/a4v_on_main.json", None, ["W1", "W2", "W7", "W8"]),
    "fault9": ("a4l", "a4/al/a4l_on_main.json", None, [f"Z{i}" for i in range(1, 13)]),
    "fault10a": ("a2x", "a2x/toys_a2x_main.json", "a2", ["B1", "B2", "B3", "B4", "B5", "B6", "B9", "B10", "B11",
                                                            "B13", "B14", "B15"]),
    "fault10b": ("ix", "ix/toys_ix_main.json", "a2", ["R1", "R1i", "R2", "R3", "R4", "R5", "R6", "R9", "R10",
                                                         "R11", "R13", "R14", "R15", "R16", "R17"]),
    "fault11a": ("a6s", "a6/s/main/toys_a6s.json", "v4a6", ["S1", "S2"]),
    "fault11b": ("a6", "a6/toys_a6.json", "frozen", ["K1"]),
    "a6-M6": ("a6", "a6/toys_a6.json", "frozen", ["M6"]),
    # fault 12: the fifth-fault sweep on main at ce26492b (17 per stack), A7's own toys on main (12 per stack, D17 a
    # false REFUTED), and the a4v toys A7's STEP 2 found (its 'main before A7' rows)
    "fault12a": ("f5", "f5/main/toys_f5.json", "s6", ["F11", "F12", "F17", "F19", "F22", "F30", "F34", "F35", "F36",
                                                      "F38", "F39", "F47", "F48", "F49", "F50", "F52", "F53"]),
    "fault12b": ("f5", "f5/main/toys_f5.json", "s4", ["F2", "F11", "F12", "F17", "F19", "F22", "F30", "F34", "F35",
                                                      "F36", "F38", "F39", "F47", "F49", "F50", "F52", "F53"]),
    "fault12c": ("a7", "a7/main/toys_a7_main.json", "s6", ["D4", "D5", "D10", "D13", "D16", "D17", "N4", "N5", "P6",
                                                           "P7", "P9", "P12"]),
    "fault12d": ("a7", "a7/main/toys_a7_main.json", "s4", ["D5", "D6", "D8", "D10", "D13", "D17", "N4", "N5", "P6",
                                                           "P7", "P9", "P12"]),
    "fault12e": ("a4v", "a7/step2_toys.json", "step2:a4/a4v", ["V1", "V4", "V5"]),
}

# ------------------------------------------------------------------------------------------------------- helpers


def rel(p: Path) -> str:
    return str(p.resolve().relative_to(ROOT))


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def jload(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def manifests() -> dict:
    """set -> {id: entry} and set -> toy directory."""
    out, dirs = {}, {}
    cands = [d for d in sorted((HERE / "toys").iterdir()) if (d / "MANIFEST.json").exists()]
    cands.append(EC / "reader" / "toys" / "a3prime")
    for d in cands:
        m = jload(d / "MANIFEST.json")
        toys = m["toys"] if isinstance(m, dict) else m
        out[d.name] = {t["id"]: t.get("entry") for t in toys}
        dirs[d.name] = d
    return out, dirs


def numbers(paper: str) -> dict:
    t = (ROOT / paper).with_name("numbers.tex").read_text(encoding="utf-8")
    return {k: v for k, v, _ in re.findall(r"\\pnset\{([^}]+)\}\{(.*?)\}\{([^}]*)\}\s*$", t, re.M)}


def find_line(path: str, anchor: str) -> int | None:
    lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
    hits = [i + 1 for i, line in enumerate(lines) if re.search(anchor, line)]
    return hits[0] if len(hits) == 1 else None


# ------------------------------------------------------------------------------------------------- Julia labels


def julia_labels() -> dict:
    """(set, id) -> list of (class, label, record). Classes: E2E = Julia loaded the toy package and evaluated the
    claimed flux (label EC / not EC / error, or the reference comparison); DIFF = round-2 differential: Julia evaluated
    the toy's text at 20 points (Base only, registered helpers replaced by the exact log mean), no package load;
    WHICH = Julia loaded the package and gave which() for a call, no flux value; HELPER = Julia evaluated a helper
    alone at a point; SCOPE = Julia's macro scope only."""
    lab = collections.defaultdict(list)

    def add(s, i, cls, label, rec):
        lab[(s, i)].append((cls, label, rel(rec)))

    for s, p in (("f5", OUT / "f5/main/julia_f5.json"), ("a7", OUT / "a7/julia_a7.json")):
        for r in jload(p)["rows"]:
            add(s, r["id"], "E2E", r["got"]["label"], p)
    p = OUT / "a7/julia_existing.json"
    for r in jload(p)["rows"]:
        g = r["got"]["label"]
        add(r["set"], r["id"], "E2E" if g != "not a package" else "NONE", g, p)
    p = OUT / "a2x/julia_a2x.json"
    for r in jload(p)["toys"]:
        add("a2x", r["id"], "E2E", r["got"], p)
    p = OUT / "ix/julia_ix.json"
    for r in jload(p)["toys"]:
        add("ix", r["id"], "E2E", f"SVector: {r['svector']['got']}; vector: {r['vector']['got']}", p)
    for s, p in (("a6", OUT / "a6/julia_a6.json"), ("a6r2", OUT / "a6/r2/julia_a6r2.json"),
                 ("a6s", OUT / "a6/s/main/julia_a6s.json"), ("a6s", OUT / "a6/s/new/julia_a6s.json"),
                 ("a6s2", OUT / "a6/s/s2/julia_a6s.json")):
        for r in jload(p)["toys"]:
            add(s, r["id"], "WHICH", f"load {r['load']}", p)
    p = OUT / "a6/which.json"
    for r in jload(p)["cases"]:
        s = "c3" if r["set"] == "c3" else f"r2{r['set']}"
        add(s, r["id"], "WHICH", f"load {r['load']}, which agrees: {r['agree']}", p)
    for s, p in (("a4l", OUT / "a4/al/julia_allowlist_a4l.json"), ("a4s", OUT / "a4/sv/julia_survivors_a4s.json")):
        for k, c in jload(p)["checks"].items():
            add(s, c["toy"], "HELPER", f"{k}: helper value at one point", p)
    p = OUT / "a4/julia_sliver_a4v.json"
    add("a4v", "thr_lit_bigfloat_sliver", "HELPER", "series branch taken at x=101/99, y=1 (BigFloat)", p)
    p = OUT / "julia_scope_diff.json"
    for s, t in sorted({(r["set"], r["toy"]) for r in jload(p)["rows"] if r.get("toy")}):
        add(s, t, "SCOPE", "macro scope compared", p)
    for b in "ABC":
        p = EC / "a3prime/rerun/differential/out" / f"{b}.jsonl"
        for line in p.read_text().splitlines():
            r = json.loads(line)
            add(f"r2{b}", r["id"], "DIFF", r["class"], p)
    return lab


# ------------------------------------------------------------------------------------------------ YES verdicts


def yes_rows():
    """Every (set, id, stack) with a YES verdict in a record the papers rest on, with the verdict per record."""
    man, dirs = manifests()
    rows = {}

    def put(s, i, stack, col, verdict, rec, source):
        k = (s, i, stack)
        r = rows.setdefault(k, {"set": s, "id": i, "stack": stack, "entry": man.get(s, {}).get(i),
                                "source": source, "verdicts": {}, "records": set()})
        r["verdicts"][col] = verdict
        r["records"].add(rel(rec))

    def toy_src(s, i):
        d = dirs.get(s)
        if d is None:
            return "?", False
        return rel(d / i), (d / i / "src" / "ToyPkg.jl").exists()

    # A7 STEP 2: toys, C3, frozen toy files; main before A7 and main now
    p = OUT / "a7/step2_toys.json"
    for key, d in jload(p).items():
        stack, s = key.split("/")
        for col, rr in (("main before A7", d["rows_main"]), ("main now (A7)", d["rows_new"])):
            for r in rr:
                v = r["counted"] if r["counted"] in YES else (r["reader"] if r["reader"] in YES else None)
                if v:
                    src, pkg = toy_src(s, r["id"])
                    put(s, r["id"], stack, col, v + ("" if r["counted"] in YES else " (reader alone)"), p,
                        (src, pkg))
    p = OUT / "a7/step2_c3.json"
    cases = {c["id"]: c for c in jload(EC / "a3prime/mutation_a3/CASES.json")["cases"]}
    for stack, d in jload(p).items():
        for col, rr in (("main before A7", d["rows_main"]), ("main now (A7)", d["rows_new"])):
            for r in rr:
                if r["counted"] in YES or r["reader"] in YES:
                    v = r["counted"] if r["counted"] in YES else r["reader"] + " (reader alone)"
                    assert r["id"] in cases
                    put("c3", r["id"], stack, col, v, p,
                        (f"benchmark/ec_s4/a3prime/mutation_a3/CASES.json#{r['id']} (files inline)", False))
    p = OUT / "a7/step2_frozen_toys.json"
    d = jload(p)
    for col, rr in (("main before A7", d["rows_main"]), ("main now (A7)", d["rows_new"])):
        for r in rr:
            if r["verdict"] in YES:
                f = r["id"].split(":")[0]
                put("frozen-toys", r["id"], "a6", col, r["verdict"], p,
                    (f"benchmark/ec_s4/reader/toys/{f} + math_helpers.jl (single file)", False))
    p = OUT / "a4/sv/frozen_toys.json"
    for r in jload(p)["rows"]:
        if r["v4a4"]["verdict"] in YES:
            i = f"{r['file']}:{r['key']}:{r['reading']}"
            put("frozen-toys", i, "a4", "a4 record out/a4/sv (not rerun in A7's STEP 2)", r["v4a4"]["verdict"], p,
                (f"benchmark/ec_s4/reader/toys/{r['file']} + math_helpers.jl (single file)", False))
    # round 2: the frozen rerun rows (main's record for the a6 stack), a4 by the latest a4 change list
    a6r2 = jload(OUT / "a7/step2_r2.json")
    a4r2 = jload(OUT / "a4/sv/r2.json")
    for b in "ABC":
        assert a6r2[b]["changed_vs_main"] == [], b
        p = EC / "a3prime/rerun/mutation" / f"cases_{b}.jsonl"
        base = {r["id"]: r for r in map(json.loads, p.read_text().splitlines())}
        ch = {c["id"]: c for c in a4r2[b]["changed_vs_previous_v4"]}
        src = (f"generated in memory by benchmark/ec_s4/review_r2/r2_run.py, batch {b}, case id (not on disk)", False)
        for i, r in base.items():
            if r["verdict"] in YES:
                put(f"r2{b}", i, "a6", "main (A7 STEP 2: unchanged vs the frozen rerun)", r["verdict"], p, src)
            v4 = ch[i]["v4a4"][0] if i in ch else r["verdict"]
            if i in ch:
                assert ch[i]["previous_v4"][0] == r["verdict"], (b, i)
            if v4 in YES:
                put(f"r2{b}", i, "a4", "a4 record out/a4/sv (later STEP 2s: round 2 unchanged)", v4,
                    OUT / "a4/sv/r2.json", src)
        n6 = sum(1 for r in base.values() if r["verdict"] in YES)
        tv = a4r2[b]["truth_x_verdict"]
        n4 = sum(v for k, v in tv.items() if k.split(" / ")[1] in YES)
        assert n4 == sum(1 for k in rows if k[0] == f"r2{b}" and k[2] == "a4"), (b, n4)
        assert n6 == sum(1 for k in rows if k[0] == f"r2{b}" and k[2] == "a6"), (b, n6)
    # the frozen reader's verdicts behind ecdispatch (which.json)
    p = OUT / "a6/which.json"
    for r in jload(p)["cases"]:
        if r["frozen"][0] in YES:
            s = "c3" if r["set"] == "c3" else f"r2{r['set']}"
            src = ((f"benchmark/ec_s4/a3prime/mutation_a3/CASES.json#{r['id']} (files inline)", False) if s == "c3"
                   else (f"generated in memory by benchmark/ec_s4/review_r2/r2_run.py, batch {r['set']}, case id "
                         "(not on disk)", False))
            put(s, r["id"], "frozen", "frozen reader (which.json)", r["frozen"][0], p, src)
    # toys cited as false yeses
    cited = {}
    for g, (s, recp, stack_key, entries) in CITED_FALSE.items():
        p = OUT / recp
        d = jload(p)
        if stack_key and stack_key.startswith("step2:"):
            rr = d[stack_key.split(":", 1)[1]]["rows_main"]
        else:
            rr = d["rows"] if isinstance(d, dict) and "rows" in d else (d if isinstance(d, list) else d[s])
        if isinstance(rr, dict):
            rr = rr[s]
        by_entry = {man[s].get(r["id"]): r for r in rr}
        for e in entries:
            r = by_entry[e]
            if stack_key == "frozen":
                v = r["expected"].get("frozen")
                stack = "frozen"
            elif stack_key and stack_key.startswith("step2:"):
                v = r["counted"]
                stack = "a4 (main before A7)"
            elif stack_key in ("s6", "s4"):
                v = r[stack_key]["counted"]
                stack = {"s6": "a6 (main before A7)", "s4": "a4 (main before A7)"}[stack_key]
            elif stack_key:
                v = r[stack_key]["counted"]
                stack = {"a2": "v4 (a2 and a6 stacks)", "v4a6": "a6"}[stack_key]
            else:
                v = r["counted"]
                stack = "a4 (as merged)"
            src, pkg = toy_src(s, r["id"])
            cited.setdefault(g, []).append({"set": s, "entry": e, "id": r["id"], "stack": stack, "verdict": v,
                                            "record": rel(p), "record_sha256": sha(p), "source": src,
                                            "package": pkg})
    return rows, cited


# ------------------------------------------------------------------------------------------------------- report


def is_now(r) -> bool:
    """Still yes on the latest record of its stack: A7's 'main now' column, or the only record there is."""
    return any(col == "main now (A7)" or not col.startswith("main before") for col in r["verdicts"])


def is_bad(ls) -> bool:
    """A live end-to-end Julia label and none of them says the flux is EC / equals the reference."""
    e2e = [x for x in ls if x[0] == "E2E"]
    return bool(e2e) and not any(x[1] == "EC" or x[1] == "reference" or x[1] == "SVector: reference; vector: reference"
                                 for x in e2e)


def build():
    labels = julia_labels()
    rows, cited = yes_rows()
    nums = {p: numbers(p) for p in PAPERS}
    out = []
    w = out.append
    w("# J0 inventory: what in the papers and docs rests on a verdict of the Julia-source reader")
    w("")
    w("Generated by `benchmark/ec_s4/v4/j0_inventory.py` (rerun it; `--check` compares). Read-only: no paper, doc, "
      "reader, prereg entry or record was edited. Records are cited by path and sha256, and paper lines by number, as they are on the tree it was generated on (the test checks the anchors and the yes list, not these line numbers).")
    w("")
    w("VERIFIED-UNDER (every mention below; reporting rule, amendment 20261211T134848Z part 5): " + PHYSICAL + ".")
    w("")
    w("Reader verdict words: V = VERIFIED, VU = VERIFIED-UNDER, R = REFUTED, U = UNKNOWN. A 'yes' is V or VU. "
      "Stacks: frozen = the frozen reader (tree 9f067313 for round 2 / C3); a6 = v4 + tripwire + dispatch step A6 "
      "(the stack the papers' set-level claims mostly use); a4 = v4 + A4 (VERIFIED-UNDER); 'main before A7' = the "
      "a6/a4 stacks at main eddb6aa7, 'main now (A7)' = with amendment A7 (refuse by default), both from "
      "`out/a7/STEP2_A7.md`'s per-case rows.")
    w("")
    w("Kinds of dependence: **yes-true** = the text is true only if the yes verdicts it rests on are right (J0 must "
      "rerun them); **yes-false** = the text says these yes verdicts were false (Julia already showed it; under J0 "
      "they should be refused); **no-only** = rests on R / U verdicts only; **count** = a count of fault rows.")
    w("")
    w("Julia label classes: **E2E** = Julia loaded the toy package and evaluated the claimed flux (the only class "
      "that is a live end-to-end Julia label in J0's sense); **DIFF** = round-2 differential: Julia evaluated the "
      "toy's printed text at 20 points against the reader's reading (Base Julia only, `ln_mean` / `inv_ln_mean` "
      "replaced by the exact log mean, no package load); **WHICH** = Julia loaded the package and answered which() "
      "for a call, no flux value; **HELPER** = Julia evaluated the log-mean helper alone at one point; **SCOPE** = "
      "Julia's macro scope only; **NONE** = no Julia run on record.")
    w("")

    # ---- section 1 and 2
    def item_table(items, papers=True):
        n_lit = 0
        for it in items:
            line = find_line(it["file"], it["anchor"])
            assert line is not None, f"anchor not found exactly once: {it['file']}: {it['anchor']}"
            w(f"- **{it['file']}:{line}** ({it.get('section') or 'row'}; {it['kind']}). {it['text']}")
            if papers and it.get("macros"):
                vals = ", ".join(f"`{m}` = {nums[it['file']].get(m, '?')}" for m in it["macros"])
                w(f"  - macros: {vals}")
            w(f"  - rests on: {', '.join(it['rests'])}")
            for r in it.get("records", []):
                w(f"  - record: `{r}` sha256 `{sha(ROOT / r)}`")
            if it.get("note"):
                w(f"  - note: {it['note']}")
            n_lit += 1
        return n_lit

    intro_end = len(out)
    w("## 1. The two papers (and the workshop paper's supplement)")
    w("")
    w("Traced by hand (every occurrence of Julia, ec_s4, VERIFIED-UNDER, run 14 and the reader's macros in both "
      "main.tex files, their numbers.tex and every \\input table); line numbers are found by anchor at build time. "
      "No table, figure or generated \\input file of either paper rests on a reader verdict; only the macros named "
      "below do. Groups (`rests on`) are listed under section 3.")
    w("")
    for paper in PAPERS:
        w(f"### {paper}")
        w("")
        item_table([i for i in PAPER_ITEMS if i["file"] == paper])
        w("")
    w("## 2. Docs (coarser)")
    w("")
    w("README.md and every other file under docs/ have no sentence on the Julia-source reader (grep for Julia, "
      "ec_s4, VERIFIED-UNDER, source reader). `docs/TRUST.md`'s other Julia mentions (lines on `stepmap/`) are the "
      "trajectory tool's Julia probe, not this reader.")
    w("")
    item_table(DOC_ITEMS, papers=False)
    w("")

    # ---- section 3
    def jl(s, i):
        return labels.get((s, i), [])

    def best(ls):
        order = ["E2E", "DIFF", "WHICH", "HELPER", "SCOPE", "NONE"]
        return min((x[0] for x in ls), key=order.index) if ls else "NONE"

    w("## 3. YES verdicts the text rests on")
    w("")
    w("### 3a. Groups")
    w("")
    w("- `sets@...` / `r2` (yes-true): every yes verdict on every existing set at the time of that amendment's STEP 2 "
      "(toy sets, C3, the frozen reader's toy files, round 2 A/B/C). The amendments only refused (each STEP 2 reports "
      "no verdict change), so the yes verdicts of 'main before A7' below contain those of every earlier STEP 2 on "
      "the same set (the toy sets added by an amendment join its own STEP 2 and later ones). The list below is that "
      "superset, plus 'main now (A7)'.")
    w("- `which` (yes-true): the frozen reader's yes verdicts on the which.json cases (section 3c).")
    w("- `fault8` ... `fault12`, `a6-M6` (yes-false): section 3d.")
    w("- `sets@a7`: A7's STEP 2; its 'main now (A7)' column below is the latest record of the a6 and a4 stacks.")
    w("- `a4v-V1`: V1 (`thr_lit_bigfloat_sliver`), VU at merge, now U under A7; its sliver number is a Julia helper "
      "evaluation, not a reader yes.")
    w("- `r2-loss` (no-only): section 4.")
    w("")

    # dedupe
    keys = sorted(rows, key=lambda k: (k[0], k[2], k[1]))
    by_set = collections.defaultdict(list)
    for k in keys:
        by_set[k[0]].append(rows[k])
    tot = collections.Counter()
    w("### 3b. Distinct (key, stack) yes verdicts, per set")
    w("")
    w("| set | stack | distinct yes (key, stack) | yes in 'main now' | source on disk as a package | E2E | DIFF | "
      "WHICH | HELPER | SCOPE | NONE | E2E label not EC |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|")
    summ = collections.defaultdict(collections.Counter)
    bad_now = []
    for k in keys:
        r = rows[k]
        c = summ[(r["set"], r["stack"])]
        c["n"] += 1
        now = is_now(r)
        c["now"] += now
        c["pkg"] += bool(r["source"][1])
        b = best(jl(r["set"], r["id"]))
        c[b] += 1
        if is_bad(jl(r["set"], r["id"])):
            c["bad"] += 1
            if now:
                bad_now.append(k)
    for (s, st), c in sorted(summ.items()):
        w(f"| {s} | {st} | {c['n']} | {c['now']} | {c['pkg']} | {c['E2E']} | {c['DIFF']} | {c['WHICH']} | "
          f"{c['HELPER']} | {c['SCOPE']} | {c['NONE']} | {c['bad']} |")
        for x in ("n", "E2E", "DIFF", "WHICH", "HELPER", "SCOPE", "NONE", "bad", "pkg"):
            tot[x] += c[x]
    w(f"| **all** | | **{tot['n']}** | | {tot['pkg']} | {tot['E2E']} | {tot['DIFF']} | {tot['WHICH']} | "
      f"{tot['HELPER']} | {tot['SCOPE']} | {tot['NONE']} | {tot['bad']} |")
    w("")
    w("'yes in main now' counts keys still yes on the latest record of their stack (for round 2, frozen-toys a4 and "
      "which.json the only record there is). The column 'E2E label not EC' counts yeses whose live Julia label says "
      f"not EC / error (listed in 3e); of these, {len(bad_now)} are still yes in 'main now'"
      + (": " + ", ".join(f"{k[0]}/{k[1]} ({k[2]})" for k in bad_now) if bad_now else
         " (A7 refused every one, as `out/a7/STEP2_A7.md` says)") + ".")
    w("")
    distinct_keys = {(k[0], k[1]) for k in keys}
    never = {(s, i) for (s, i) in distinct_keys if best(jl(s, i)) != "E2E"}
    w(f"Distinct keys (set, id) over all stacks: {len(distinct_keys)}; with a live end-to-end Julia label (E2E): "
      f"{len(distinct_keys) - len(never)}; never: {len(never)} (of which {sum(1 for x in never if best(jl(*x)) == 'DIFF')} "
      "have only the round-2 text differential).")
    w("")
    w("The full per-key list is `out/j0/yes_verdicts.json` (one row per (set, id, stack): entry, verdict per record, "
      "records, source path, package or not, Julia labels).")
    w("")

    # 3c which
    w("### 3c. Record files behind the yes verdicts")
    w("")
    recs = sorted({x for r in rows.values() for x in r["records"]})
    for x in recs:
        w(f"- `{x}` sha256 `{sha(ROOT / x)}`")
    w("")

    # 3d cited-false
    w("### 3d. Yes verdicts the papers cite as false (yes-false)")
    w("")
    w("| group | set | entry | id | stack | verdict on record | best Julia label | source package |")
    w("|---|---|---|---|---|---|---|---|")
    nfalse = 0
    for g, lst in cited.items():
        for c in lst:
            ls = jl(c["set"], c["id"])
            lab = "; ".join(f"{x[0]}: {x[1]}" for x in ls) or "NONE"
            w(f"| {g} | {c['set']} | {c['entry']} | {c['id']} | {c['stack']} | {c['verdict']} | {lab} | "
              f"`{c['source']}`{'' if c['package'] else ' (no src/ToyPkg.jl)'} |")
            nfalse += c["verdict"] in YES
    w("")
    w("Records: " + "; ".join(sorted({f"`{c['record']}` sha256 `{c['record_sha256']}`" for lst in cited.values()
                                     for c in lst})))
    w("")
    notyes = [f"{c['entry']} ({c['verdict']})" for lst in cited.values() for c in lst if c["verdict"] not in YES]
    w(f"Yes verdicts among them: {nfalse} of {sum(len(x) for x in cited.values())}. Not yes on record: "
      f"{', '.join(notyes)}. Of Z1-Z12 the paper calls only Z2, Z4-Z7 false; the other VU (Z1, Z3, Z8, Z9, Z11, Z12) "
      "were yes-true at the time, none with a live Julia label, and are refused since 0c1a5a29 except where 3b lists "
      "them. D17 (a7 toys, both stacks) is fault 12's false REFUTED among A7's own toys. For K1 and M6 the yes is the frozen reader's "
      "(`expected.frozen` in out/a6/toys_a6.json, as the paper's 'frozen reader says V' / A6's disclosed gap); K1's "
      "false V on the v4 a6 stack before 3cf14112 is in `out/a6/s/main/` only as S1/S2 (fault 11 names K1 as the "
      "same case).")
    w("")

    # 3e: yes with E2E label not EC
    w("### 3e. Yes verdicts (any record above) whose live Julia label is not EC")
    w("")
    for k in keys:
        r = rows[k]
        e2e = [x for x in jl(r["set"], r["id"]) if x[0] == "E2E"]
        if is_bad(jl(r["set"], r["id"])):
            w(f"- {r['set']} {r['entry'] or ''} `{r['id']}` ({r['stack']}): "
              f"{'; '.join(f'{c}: {v}' for c, v in sorted(r['verdicts'].items()))}; Julia: "
              f"{'; '.join(x[1] for x in e2e)}")
    w("")

    # ---- section 4
    w("## 4. Numbers that rest on REFUTED or UNKNOWN verdicts only")
    w("")
    for it in PAPER_ITEMS:
        if it["kind"] == "no-only":
            line = find_line(it["file"], it["anchor"])
            vals = ", ".join(f"`{m}` = {nums[it['file']].get(m, '?')}" for m in it["macros"])
            w(f"- {it['file']}:{line}: {vals or '(literals)'}. {it['text']}")
    w("- Literal 'R16' / 'a false R on one' (scheme-claims fault 10): the frozen-and-v4 false REFUTED on ix toy R16 "
      "(`out/ix/toys_ix_main.json`).")
    w("- Literals 'all 27 toys are U', 'all four ... fixed by refusing', 'Four of the new toys ... are refused too': "
      "UNKNOWN verdicts after the fixes (`out/ix/STEP2_IX.md`, `out/a6/s/STEP2_A6S.md`).")
    w("- `ecdispatch.k` = 0 and `ecdispatch.nc` = 0 rest on the frozen reader's REFUTED verdicts as well as its yes "
      "verdicts on the 99 which.json cases (both kinds count as 'decided').")
    w("")
    a4 = (ROOT / A4REC).read_text(encoding="utf-8")
    m = re.findall(r"^- round 2 batch ([ABC]): 0 changed; REFUTED -> UNKNOWN 'series branch' \(a loss\): (\d+) in the "
                   r"record, (\d+) now$", a4.split("## Amendment 20261211T165642Z: every change against the record",
                                                     1)[1], re.M)
    w("`eca4.loss` per batch, re-read from the record: " + ", ".join(f"{b}: {n}" for b, _, n in m) + ".")
    w("")

    # ---- section 5
    w("## 5. Not traced, or traced with a caveat")
    w("")
    for s in NOT_TRACED:
        w(f"- {s}")
    w("")
    # ---- counts, put first
    c = []
    kinds = collections.Counter((i["file"], i["kind"]) for i in PAPER_ITEMS)
    c.append("## Counts")
    c.append("")
    for paper in PAPERS:
        its = [i for i in PAPER_ITEMS if i["file"] == paper]
        ms = sorted({m for i in its for m in i.get("macros", [])})
        c.append(f"- `{paper}`: {len(its)} locations (sentence groups) ("
                 + ", ".join(f"{k} {kinds[(paper, k)]}" for k in ("yes-true", "yes-false", "no-only", "count")
                             if kinds[(paper, k)]) + f"); {len(ms)} macros: "
                 + ", ".join(f"`{m}` = {nums[paper].get(m, '?')}" for m in ms) + ". No table, figure or "
                 "generated \\input rests on a reader verdict.")
    c.append(f"- Docs: {len(DOC_ITEMS)} locations (5 rows of docs/FAULTS.md, 1 section of 5 bullets in "
             "docs/TRUST.md); README.md and other docs/: none.")
    now_keys = {(k[0], k[1]) for k in keys if is_now(rows[k])}
    now_never = {x for x in now_keys if best(jl(*x)) != "E2E"}
    c.append(f"- Distinct (key, stack) yes verdicts the set-level claims rest on: {len(keys)}, over {len(distinct_keys)} "
             f"distinct keys; {len(distinct_keys) - len(never)} keys have a live end-to-end Julia label, {len(never)} "
             f"never had one ({sum(1 for x in never if best(jl(*x)) == 'DIFF')} round-2 keys have only the text "
             "differential, which is not a package load).")
    c.append(f"- Still yes on the latest record ('main now'): {len(now_keys)} distinct keys, {len(now_keys) - len(now_never)} "
             f"with a live E2E label (all EC / reference), {len(now_never)} without. Yes with a non-EC E2E label still "
             f"yes now: {len(bad_now)}.")
    c.append(f"- Yes verdicts the papers cite as false: {nfalse} (section 3d); they are what faults 8-12 and M6 "
             "describe, and Julia (E2E or which()/helper) already shows them false where a label exists.")
    c.append("")
    c.append("Top level, by paper section (details in section 1):")
    c.append("")
    seen = []
    for i in PAPER_ITEMS:
        key = (i["file"], i["section"])
        if key not in seen:
            seen.append(key)
    for f, s in seen:
        its = [i for i in PAPER_ITEMS if (i["file"], i["section"]) == (f, s)]
        lines = ", ".join(str(find_line(f, i["anchor"])) for i in its)
        c.append(f"- {f.split('/')[1]}, {s} (lines {lines}): "
                 + "; ".join(sorted({i['kind'] for i in its})) + "; rests on "
                 + ", ".join(dict.fromkeys(g for i in its for g in i["rests"])))
    c.append("")
    out[intro_end:intro_end] = c
    rep = "\n".join(out) + "\n"
    js = []
    for k in keys:
        r = rows[k]
        js.append({"set": r["set"], "id": r["id"], "entry": r["entry"], "stack": r["stack"],
                   "verdicts": dict(sorted(r["verdicts"].items())), "records": sorted(r["records"]),
                   "source": r["source"][0], "package": r["source"][1],
                   "julia": [list(x) for x in jl(r["set"], r["id"])], "julia_best": best(jl(r["set"], r["id"]))})
    return rep, json.dumps({"yes": js, "cited_false": cited}, indent=1, ensure_ascii=False) + "\n"


NOT_TRACED = [
    "The a4 stack on the frozen reader's toy files and on round 2 was not rerun by A7's STEP 2; their a4 yes verdicts "
    "come from the latest a4 record (`out/a4/sv/`, 1ca037d9), whose later STEP 2s (ix, a6s, a7) report round 2 "
    "unchanged. If an a4-stack rerun after A7 exists elsewhere, it was not found.",
    "Round 2 per-case verdicts for v4 are not stored; the a6 stack's yes set is the frozen rerun's "
    "(`a3prime/rerun/mutation/cases_<B>.jsonl`) because A7's STEP 2 lists no change against it; the a4 stack's is "
    "that set with `out/a4/sv/r2.json`'s change list applied (counts asserted against its truth x verdict table).",
    "Round 2 and C3 have no source package on disk: round 2 is regenerated from seeds by `review_r2/r2_run.py`, C3's "
    "files are inline in `a3prime/mutation_a3/CASES.json`. J0 needs a writer that materialises them as packages.",
    "The round-2 Julia differential (DIFF) predates v4 (frozen tree, rerun on the A3' tree); every round-2 yes "
    "'agree's there, but with the helpers replaced by the exact log mean and the text evaluated in Base Julia, so it "
    "is not J0's load-and-run check.",
    "`benchmark/ec_s4/v4/julia_point_a4.py` (the A4 named-point check) keeps no JSON of its result; its result is "
    "only in A4's commit message (bb8f364b) and TOYS_A4.md. `JULIA_PROMOTION_A4V.txt` was not parsed.",
    "Toys without a `src/ToyPkg.jl` (a3prime, a5, and one each in a2, a3, a6) are fragments Julia cannot load as "
    "written (julia_existing.py says so for a3prime); J0 cannot rerun them without a wrapper.",
    "The frozen reader's verdicts on real packages (run 13 / run 14 keys in `benchmark/ec_s4/run/`, the held-out "
    "keys, batch D) are cited in neither paper nor docs (grep for run 14, run14, out14, heldout); not inventoried.",
    "The abstract's 'two false VERIFIED-UNDER verdicts and two false V verdicts' counts fault rows, not toys, and "
    "leaves out fault 10's false REFUTED (R16); noted, not judged.",
    "VERIFIED-UNDER on C3 cases whose truth is not 'correct' (13 on the a4 stack, `out/a7/step2_c3.json` "
    "'VERIFIED_UNDER_on_not_correct_truth') are counted as yes here; the record does not call them false.",
    "The artifact-harvest paper mentions Julia but not this reader (out of scope).",
    "The blind sweep RECORD named in the task (20261212T062203Z) is not on this tree; nothing here rests on it.",
]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    rep, js = build()
    targets = {J0 / "INVENTORY.md": rep, J0 / "yes_verdicts.json": js}
    if a.check:
        bad = [rel(p) for p, t in targets.items() if not p.exists() or p.read_text(encoding="utf-8") != t]
        print("differs: " + ", ".join(bad) if bad else "up to date")
        return 1 if bad else 0
    J0.mkdir(parents=True, exist_ok=True)
    for p, t in targets.items():
        p.write_text(t, encoding="utf-8")
    print(rep.split("## 3b.", 1)[1].split("### 3c.", 1)[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
