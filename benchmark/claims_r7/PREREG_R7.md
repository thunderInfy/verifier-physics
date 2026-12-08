# Round 7: preregistration entries

## 2026-12-08 Round 7: two classifications applied before queueing (UNDER-SPECIFIED; OUT OF DOMAIN: no injectable right-hand side)

Status of this entry. Written after rounds 5 and 6 reported these claims as NOT REACHED (resolution), and after the
diagnosis in benchmark/claims_r7/DIAG_RESOLUTION_R7.md. It is a rule made after seeing outcomes, and it is labelled
as one. It changes no round 5 or round 6 report. Every report from round 7 on states both denominators: the
preregistered one (23 in-domain claims of REACH_BASELINE.json) and the one after this entry, with the moved claims
listed by key.

1. UNDER-SPECIFIED (design section 2.2(c)). A claim is UNDER-SPECIFIED when, under decisions 7(i) and 7(ii) of
   DESIGN_FAMILY_CLAIMS.md, the member it refers to is not determined: the docs give only an open range (e.g. "at least
   five stages") and no example reachable by the committed link-chain check names the data. The decision is taken
   mechanically from the link-chain record, never by a writer or by us choosing a member. UNDER-SPECIFIED claims leave
   the reach denominator and are counted on their own line.

2. OUT OF DOMAIN: no injectable right-hand side. A key is out of the probe's domain when its step cannot be called
   with an injected right-hand side without redefining package internals or writing arithmetic in the wrapper
   (contract step 2). It is recorded with the fixed reason string "no injectable right-hand side" and a call path
   (file:line of the step and of the hard-wired stage operator). Because this classification can hide a hard key, it
   needs all of:
   (a) two independent writer sessions each return the fixed reason, with call paths that name the same stage
       operator; if they disagree, or either returns anything else, the key stays in the denominator as NOT REACHED;
   (b) the count is reported on its own line with the keys and the call paths;
   (c) if any later round reaches a key so classified (by any probe kind), the classification is a FAULTS entry.
   For the 7 XCALibre.jl keys, the 4 committed round 5 resolutions plus DIAG_RESOLUTION_R7 section G3 stand as the
   evidence only if a fresh round 7 writer pair confirms them under (a); otherwise they stay NOT REACHED.

3. Expected effect, stated before applying the rules: Trixi.jl #2 -> UNDER-SPECIFIED; XCALibre.jl #3-#9 -> OUT OF
   DOMAIN (no injectable RHS). The denominator moves from 23 to 15. If the rules give any other set, the result is
   reported as it falls, with the difference in the report's first paragraph, and no claim is moved by hand.

4. Not decided here: the duplicate rows (the 7 XCALibre claims are 4 methods, writer A/B scheme names unmatched) and
   any coefficient-level adapter (G3b). Both stay open; if G3b is ever built it gets its own evidence grade and entry.
