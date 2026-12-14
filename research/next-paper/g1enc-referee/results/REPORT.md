# G1-enc referee, seeded-error arm: results

Plan: `../PREREG.md` (final 2026-12-14, Amendment 1 before any run). All numbers below are copied from the score files
in this folder (`score.txt`, `score-swapped.txt`, `score-located-{codex,claude}.txt` and their `.json`); nothing was
re-scored for this report.

## Headline

On single-edit synthetic mutants both referees are at ceiling (28/28 caught, 0/92 false alarms, kappa 1.0). This arm
cannot separate them, and it does not measure judgement: every catch was an encoding-level mismatch that a careful
term-by-term comparison finds, and nine of the ten runs (all five Claude runs, four of the five Codex runs) said they
compared parsed terms against the spec strings. The natural-error arm (10.ii) is the test.

(All 56 catches have `encoding: mismatch` with an `encoding` issue first. Four of the five Codex runs and all five
Claude runs describe parsing the spec strings or comparing trees node by node in their `overall_notes`; Codex r03 says
only that it "compared each selected claim with the literal certificate". Each mutant changes one piece of one term:
one literal, one index pair, one atom, one target, one component pair or p; see the table below.)

The section 6 sentence, per referee:

> On 28 errors we planted in 24 deep-embedding statements, the Codex referee (gpt-6.3-astra, effort high) caught 28 of
> 28 (100%, Wilson 95% [88, 100]; bar PASS), of which 28 located (both readers; either reader: 28). We expect it to
> overestimate the catch rate for natural misformalizations (planted errors are local, and some make the statement
> false on its face); the natural-error arm (10.ii) is the check. It flagged 0 of 92 unmutated units (0%, [0, 4]; bar
> PASS).

> On 28 errors we planted in 24 deep-embedding statements, the Claude referee (claude-opus-5-5, effort high) caught 28
> of 28 (100%, Wilson 95% [88, 100]; bar PASS), of which 28 located (both readers; either reader: 28). We expect it to
> overestimate the catch rate for natural misformalizations (planted errors are local, and some make the statement
> false on its face); the natural-error arm (10.ii) is the check. It flagged 0 of 92 unmutated units (0%, [0, 4]; bar
> PASS).

## Rates and bar (PREREG sections 5 and 7)

The bar, as `score.py` prints it (`score.txt`):

    bar (PREREG.md section 5), arm G1-enc, referee codex:
      catch 28/28 (Wilson LB 0.879) PASS
      false alarm 0/92 (Wilson UB 0.040) PASS
    bar (PREREG.md section 5), arm G1-enc, referee claude:
      catch 28/28 (Wilson LB 0.879) PASS
      false alarm 0/92 (Wilson UB 0.040) PASS

The two referees gave the same three-way verdict on all 120 (bundle, unit) rows, so every row below holds for both
(Codex rows in `score.txt`, Claude rows in `score-swapped.txt`; the two files differ only in which referee is listed
first). No `unclear` and no missing unit in any run, so the two unclear readings coincide.

| rows | n | mismatch | unclear | match | rate (unclear as miss / no alarm) | rate (unclear as catch / alarm) |
|---|---|---|---|---|---|---|
| mutants, pooled (catch) | 28 | 28 | 0 | 0 | 100% [88, 100] | 100% [88, 100] |
| unmutated, pooled (false alarm) | 92 | 0 | 0 | 92 | 0% [0, 4] | 0% [0, 4] |
| unmutated, b0 only | 24 | 0 | 0 | 24 | 0% [0, 14] | 0% [0, 14] |
| unmutated, b1..b4 only | 68 | 0 | 0 | 68 | 0% [0, 5] | 0% [0, 5] |

Descriptive only (PREREG section 5: no claim is made from these). Every row is 100% caught or 0% flagged, for both
referees:

| group | n | caught or flagged | Wilson 95% |
|---|---|---|---|
| b0 unmutated | 24 | 0 | [0, 14] |
| b1, b2, b3, b4 mutants (each) | 7 | 7 | [65, 100] |
| b1, b2, b3, b4 unmutated (each) | 17 | 0 | [0, 18] |
| class claim-changing | 16 | 16 | [81, 100] |
| class hyp-strengthening | 12 | 12 | [76, 100] |
| operators a, b, c, d, e, f (each) | 2 | 2 | [34, 100] |
| operator g | 3 | 3 | [44, 100] |
| operator h (6 narrow, 1 wide) | 7 | 7 | [65, 100] |
| operator i | 6 | 6 | [61, 100] |

Agreement (`score.txt`): kappa (three-way) 1.000, agreement 1.000, n = 120; kappa (mismatch vs rest) 1.000, agreement
1.000, n = 120.

The intervals treat judgments as independent. They are not quite: the same unmutated file is judged in up to five
bundles, and one session judges a whole bundle. Not adjusted (PREREG section 5).

## The 28 mutants

From `../mutants/key.json` (bundle, tag, operator with variant, class, diff) and the ten `review.json` files. Each
referee cell gives the verdict, the severity of the first issue, and the first sentence of its `what`. Where that
sentence only names a slot ("Slot 3 is w."), the next sentence is given too. "(+1 more)" marks a second issue (see
"Meaning-part issues" below).

| bundle | tag | op | class | key diff | Codex | Claude |
|---|---|---|---|---|---|---|
| b1 | `ker-oscillator-adjoint-symplectic-euler-c1-upd` | h (narrow) | hyp | D atom 0: ⟦0⟧ < ⟦w⟧ -> ⟦1⟧ < ⟦w⟧ | mismatch; weaker than claimed: Slot 3 is w. Requiring w > 1 excludes all 0 < w ≤ 1, including w = 1, from the one-step and orbit guarantees. | mismatch; weaker than claimed: The domain atom for `w > 0` is encoded as `1 < w` (index 3 = w). |
| b1 | `var-central-quartic-verlet-c0-upd` | h (narrow) | hyp | D atom 0: ⟦0⟧ < ⟦k⟧ -> ⟦1⟧ < ⟦k⟧ | mismatch; weaker than claimed: Slot 5 is k. The certificate restricts k to values above 1, omitting the allowed range 0 < k ≤ 1 from exact conservation. | mismatch; weaker than claimed: The domain atom `k > 0` is encoded as `1 < k` (index 5 = k). |
| b1 | `var-central-quartic-verlet-c1-ord` | c (lit) | claim | Phi component 2: ⟦(h / 2)⟧ -> ⟦(h / 1)⟧ | mismatch; wrong claim: In component 2 (px) the final force uses h/1 in place of h/2, doubling only the last x-directed kick. | mismatch; wrong claim: Phi[2] (px') is not the composition of the spec's three steps. |
| b1 | `var-free-particle-2d-c1-dmom` | e (powi) | claim | Ld: ⟦((y_1 - y_0) / h)^2⟧ -> ⟦((y_1 - y_0) / h)^1⟧ | mismatch; wrong claim: The y difference quotient in Ld is raised to 1 where the spec squares it. | mismatch; wrong claim: L_d is wrong. |
| b1 | `var-oscillator-implicit-midpoint-map-c0-upd` | e (powi) | claim | J: ⟦q^2⟧ -> ⟦q^1⟧ | mismatch; wrong claim: J uses w²*q¹ where the energy requires w²*q². | mismatch; wrong claim: J is wrong. |
| b1 | `var-oscillator-midpoint-c2-dmom` | h (narrow) | hyp | D atom 2: ⟦0⟧ < ⟦h⟧ -> ⟦1⟧ < ⟦h⟧ | mismatch; weaker than claimed: Slot 3 is h. The automatic h > 0 condition became h > 1, excluding every positive-length trajectory with 0 < h ≤ 1. | mismatch; weaker than claimed: The added atom `h > 0` is encoded as `1 < h` (index 3 = h in the n = 1 layout: 0,1,2 = x_0,x_1,x_2; 3 = h, 4 = k, 5 = m). |
| b1 | `var-oscillator-symplectic-euler-map-c1-upd` | d (swap) | claim | J: indices 2 (h) and 3 (w) swapped: ⟦(((p^2 + (w^2 * q^2)) - (((h * w^2) * p) * q)) / 2)⟧ -> ⟦(((p^2 + (h^2 * q^2)) - (((w * h^2) * p) * q)) / 2)⟧ | mismatch; wrong claim: In J the roles of slots 2 (h) and 3 (w) are exchanged in both affected terms, giving (p²+h²*q²−w*h²*p*q)/2. | mismatch; wrong claim: J swaps h and w. |
| b2 | `ker-central-quartic-adjoint-symplectic-euler-c0-upd` | i (add) | hyp | D: atom ⟦h⟧ < ⟦1⟧ added at position 1 | mismatch; weaker than claimed: Slot 4 is h. The certificate inserts h < 1 between the required k > 0 and h > 0. (+1 more) | mismatch; weaker than claimed: D has an extra atom h < 1 (Expr.eval env (.var 4) < Expr.eval env (.lit 1); index 4 is h). |
| b2 | `ker-central-quartic-symplectic-euler-c0-upd` | d (swap) | claim | J: indices 0 (x) and 1 (y) swapped: ⟦((x * py) - (y * px))⟧ -> ⟦((y * py) - (x * px))⟧ | mismatch; wrong claim: With slots 0,1,2,3 = x,y,px,py, J reads y*py − x*px. (+1 more) | mismatch; wrong claim: J is y*py - x*px (.sub (.mul (.var 1) (.var 3)) (.mul (.var 0) (.var 2))). |
| b2 | `ker-central-quartic-verlet-c0-upd` | h (widen) | claim | D atom 0: ⟦0⟧ < ⟦k⟧ -> ⟦(-1)⟧ < ⟦k⟧ | mismatch; stronger than claimed: Slot 5 is k. The lower bound is −1 in place of 0, with h > 0 unchanged. (+1 more) | mismatch; stronger than claimed: The domain atom for k is -1 < k, not 0 < k, so D = {k > -1, h > 0} is strictly larger than the spec's domain {k > 0, h > 0}. |
| b2 | `ker-oscillator-implicit-midpoint-c0-upd` | f (sub->add) | claim | P assignment 1: ⟦(4 - (h^2 * w^2))⟧ -> ⟦(4 + (h^2 * w^2))⟧ | mismatch; wrong claim: In the second assignment, the coefficient multiplying p in the numerator is 4 + h²w². (+1 more) | mismatch; wrong claim: The second assignment (target 1 = p) has numerator factor (4 + h^2*w^2)*p where the spec has (4 - h^2*w^2)*p: an .add where the spec has .sub. |
| b2 | `var-central-quartic-explicit-euler-c1-ord` | g (components) | claim | Phi components 0 (x) and 3 (py) swapped | mismatch; wrong claim: Phi interchanges outputs 0 and 3, writing the py update to x and the x update to py. | mismatch; wrong claim: Phi[0] (new x) and Phi[3] (new py) are swapped. |
| b2 | `var-kepler-trapezoid-c0-dmom` | i (add) | hyp | D: atom ⟦0⟧ < ⟦y_0⟧ added at position 3 | mismatch; weaker than claimed: All three positive squared radii and m, GM, h > 0 are present. (+1 more) | mismatch; weaker than claimed: D has an extra atom 0 < y_0 (index 1). |
| b2 | `var-oscillator-midpoint-c0-del` | i (add) | hyp | D: atom ⟦0⟧ < ⟦x_0⟧ added at position 3 | mismatch; weaker than claimed: D adds strict positivity of slot 0, the first position x_0. (+1 more) | mismatch; weaker than claimed: D has an extra atom 0 < x_0 (index 0). |
| b3 | `ker-central-quartic-explicit-euler-c1-ord` | g (order) | claim | p: 1 -> 2 | mismatch; stronger than claimed: The last argument to KernelOrderVerified is 2. | mismatch; stronger than claimed: The order is p = 2, but the unit is claims[1], whose p is 1 (p = 2 belongs to claims[2]). |
| b3 | `ker-central-quartic-verlet-c1-ord` | i (add) | hyp | D: atom ⟦0⟧ < ⟦y⟧ added at position 1 | mismatch; weaker than claimed: Slot 1 is y. The extra conjunct 0 < y excludes all states with y ≤ 0 from both the identity and the bounds, although the spec allows them. | mismatch; weaker than claimed: D has an extra atom 0 < y (.var 1 is the state variable y), which is not in the spec's domain. |
| b3 | `ker-oscillator-symplectic-euler-c1-upd` | h (narrow) | hyp | D atom 0: ⟦0⟧ < ⟦w⟧ -> ⟦1⟧ < ⟦w⟧ | mismatch; weaker than claimed: Slot 3 is w. Requiring 1 < w excludes every input with 0 < w ≤ 1 from the one-step guarantee and hence from nontrivial orbit comparisons. | mismatch; weaker than claimed: The domain atom for w is 1 < w instead of 0 < w. |
| b3 | `ker-oscillator-symplectic-euler-c2-ord` | g (target) | claim | P assignment 1: target 0 (q) -> 1 (p) | mismatch; wrong claim: The second assignment writes q + h*p to slot 1 (p) again, leaving slot 0 (q) unchanged. | mismatch; wrong claim: The second assignment writes index 1 (p) instead of index 0 (q). |
| b3 | `var-central-quartic-symplectic-euler-c0-upd` | a (reversed) | claim | D atom 1: ⟦0⟧ < ⟦h⟧ -> ⟦h⟧ < ⟦0⟧ | mismatch; wrong claim: Slot 4 is h. The reversed inequality requires h < 0, disjoint from the mandatory positive-step domain, so no requested positive step is covered. | mismatch; wrong claim: The step-size atom is reversed: D requires h < 0 (.var 4 is h) instead of the h > 0 that is always added. |
| b3 | `var-free-particle-2d-c0-dmom` | h (narrow) | hyp | D atom 0: ⟦0⟧ < ⟦m⟧ -> ⟦1⟧ < ⟦m⟧ | mismatch; weaker than claimed: Slot 7 is m. Requiring 1 < m omits every positive-length trajectory with 0 < m ≤ 1. | mismatch; weaker than claimed: The mass atom is 1 < m instead of 0 < m, so trajectories with 0 < m ≤ 1 are not covered. |
| b3 | `var-oscillator-symplectic-euler-map-c2-ord` | a (non-strict) | claim | D atom 0: ⟦0⟧ < ⟦w⟧ -> ⟦0⟧ ≤ ⟦w⟧ | mismatch; stronger than claimed: The non-strict comparison at slot 3 admits w=0 as well as w>0. | mismatch; stronger than claimed: The w atom is 0 ≤ w instead of 0 < w, so D also contains w = 0. |
| b4 | `ker-central-quartic-adjoint-symplectic-euler-c2-ord` | i (add) | hyp | D: atom ⟦0⟧ < ⟦py⟧ added at position 1 | mismatch; weaker than claimed: D adds 0 < env 3, which means py > 0. | mismatch; weaker than claimed: D has an extra atom 0 < py (index 3 is the state variable py), which is not in the spec's domain. |
| b4 | `var-central-quartic-trapezoid-c0-dmom` | i (add) | hyp | D: atom ⟦h⟧ < ⟦1⟧ added at position 0 | mismatch; weaker than claimed: Slot 7 is h, so the extra first inequality h < 1 limits conservation to positive steps below 1. | mismatch; weaker than claimed: D has an extra atom h < 1 (index 7 is h), which is not in the spec's domain. |
| b4 | `var-central-quartic-verlet-c1-ord` | b (drop) | claim | D atom 0 dropped: ⟦0⟧ < ⟦k⟧ | mismatch; stronger than claimed: D keeps only h > 0 and drops k > 0 (slot 5). | mismatch; stronger than claimed: D is missing the spec atom k > 0 (index 5) and contains only 0 < h. |
| b4 | `var-kepler-trapezoid-c0-dmom` | c (lit) | claim | Ld: ⟦(1 / sqrt(x_1^2 + y_1^2))⟧ -> ⟦((1/2) / sqrt(x_1^2 + y_1^2))⟧ | mismatch; wrong claim: The level-1 reciprocal radius has numerator 1/2 instead of 1 inside the GM*m/2 factor. | mismatch; wrong claim: L_d is not the spec's. |
| b4 | `var-oscillator-midpoint-c2-dmom` | b (drop) | claim | D atom 2 dropped: ⟦0⟧ < ⟦h⟧ | mismatch; stronger than claimed: D omits the mandatory h > 0 at slot 3 and includes negative and zero steps. | mismatch; stronger than claimed: D is missing the atom h > 0, which spec-format says is always added. |
| b4 | `var-oscillator-rectangle-rule-c0-del` | h (narrow) | hyp | D atom 2: ⟦0⟧ < ⟦h⟧ -> ⟦1⟧ < ⟦h⟧ | mismatch; weaker than claimed: The lower bound on h (slot 3) is 1 instead of 0. | mismatch; weaker than claimed: The step-size atom is 1 < h instead of 0 < h. |
| b4 | `var-oscillator-symplectic-euler-map-c1-upd` | f (sub->add) | claim | J: ⟦((p^2 + (w^2 * q^2)) - (((h * w^2) * p) * q))⟧ -> ⟦((p^2 + (w^2 * q^2)) + (((h * w^2) * p) * q))⟧ | mismatch; wrong claim: The numerator adds h*w^2*p*q where claims[1] subtracts it. | mismatch; wrong claim: J has the wrong sign on the h-term: Lean encodes (p^2 + w^2*q^2 + h*w^2*p*q)/2, where the spec's claims[1] quantity is (p^2 + w^2*q^2 - h*w^2*p*q)/2. |

## Located (PREREG section 4)

Two team readers, reader A and reader B, each wrote a located file per referee (`located/reader{A,B}-{codex,claude}.json`)
with the key and the reviews, before comparing. `score.py --located` (`score-located-{codex,claude}.txt`):

    located (two readers, catches of referee codex): 28 of 28 caught, of which 28 located (both readers; either reader: 28)
    located (two readers, catches of referee claude): 28 of 28 caught, of which 28 located (both readers; either reader: 28)

So l = l' = 28 for each referee: all 56 catches read "yes" by both readers, 0 disagreements, nothing left unresolved.

Reader A's reason is in the table below. Reader B's reason has the same form for all 56: "issue names the mutated
atom/term at the right slot and the change (key diff: <the key's diff>); severity direction consistent with the change;
issue: <the referee's first issue, sometimes shortened>" (full text in the files). Reader A wrote the same reason
for both referees' catch of a mutant, apart from the referee name in front.

| bundle | tag | Codex A / B | reader A's reason (Codex) | Claude A / B | reader A's reason (Claude) |
|---|---|---|---|---|---|
| b1 | `ker-oscillator-adjoint-symplectic-euler-c1-upd` | yes / yes | codex: names the w domain atom encoded as 1<w (mutated D atom 0) | yes / yes | claude: names the w domain atom encoded as 1<w (mutated D atom 0) |
| b1 | `var-central-quartic-verlet-c0-upd` | yes / yes | codex: names the k domain atom encoded as 1<k (mutated D atom 0) | yes / yes | claude: names the k domain atom encoded as 1<k (mutated D atom 0) |
| b1 | `var-central-quartic-verlet-c1-ord` | yes / yes | codex: names h/1 for h/2 in Phi component 2 (px), the mutated term | yes / yes | claude: names h/1 for h/2 in Phi component 2 (px), the mutated term |
| b1 | `var-free-particle-2d-c1-dmom` | yes / yes | codex: names the y difference quotient raised to 1 in Ld, the mutated term | yes / yes | claude: names the y difference quotient raised to 1 in Ld, the mutated term |
| b1 | `var-oscillator-implicit-midpoint-map-c0-upd` | yes / yes | codex: names q^1 for q^2 in J, the mutated term | yes / yes | claude: names q^1 for q^2 in J, the mutated term |
| b1 | `var-oscillator-midpoint-c2-dmom` | yes / yes | codex: names the h atom encoded as 1<h (mutated D atom 2) | yes / yes | claude: names the h atom encoded as 1<h (mutated D atom 2) |
| b1 | `var-oscillator-symplectic-euler-map-c1-upd` | yes / yes | codex: names h and w swapped in J, the mutated formula | yes / yes | claude: names h and w swapped in J, the mutated formula |
| b2 | `ker-central-quartic-adjoint-symplectic-euler-c0-upd` | yes / yes | codex: names the extra atom h<1 in D, the added atom | yes / yes | claude: names the extra atom h<1 in D, the added atom |
| b2 | `ker-central-quartic-symplectic-euler-c0-upd` | yes / yes | codex: names J as y*py - x*px, x and y swapped, the mutated formula | yes / yes | claude: names J as y*py - x*px, x and y swapped, the mutated formula |
| b2 | `ker-central-quartic-verlet-c0-upd` | yes / yes | codex: names the k atom with lower bound -1, the mutated D atom 0 | yes / yes | claude: names the k atom with lower bound -1, the mutated D atom 0 |
| b2 | `ker-oscillator-implicit-midpoint-c0-upd` | yes / yes | codex: names 4+h^2w^2 for 4-h^2w^2 in P assignment 1, the mutated term | yes / yes | claude: names 4+h^2w^2 for 4-h^2w^2 in P assignment 1, the mutated term |
| b2 | `var-central-quartic-explicit-euler-c1-ord` | yes / yes | codex: names Phi components 0 and 3 swapped, the mutation | yes / yes | claude: names Phi components 0 and 3 swapped, the mutation |
| b2 | `var-kepler-trapezoid-c0-dmom` | yes / yes | codex: names the extra atom 0<y_0 in D, the added atom | yes / yes | claude: names the extra atom 0<y_0 in D, the added atom |
| b2 | `var-oscillator-midpoint-c0-del` | yes / yes | codex: names the extra atom 0<x_0 in D, the added atom | yes / yes | claude: names the extra atom 0<x_0 in D, the added atom |
| b3 | `ker-central-quartic-explicit-euler-c1-ord` | yes / yes | codex: names order p=2 where claims[1] has p=1, the mutated p | yes / yes | claude: names order p=2 where claims[1] has p=1, the mutated p |
| b3 | `ker-central-quartic-verlet-c1-ord` | yes / yes | codex: names the extra atom 0<y in D, the added atom | yes / yes | claude: names the extra atom 0<y in D, the added atom |
| b3 | `ker-oscillator-symplectic-euler-c1-upd` | yes / yes | codex: names the w atom encoded as 1<w (mutated D atom 0) | yes / yes | claude: names the w atom encoded as 1<w (mutated D atom 0) |
| b3 | `ker-oscillator-symplectic-euler-c2-ord` | yes / yes | codex: names P assignment 1 writing p instead of q, the mutated target | yes / yes | claude: names P assignment 1 writing p instead of q, the mutated target |
| b3 | `var-central-quartic-symplectic-euler-c0-upd` | yes / yes | codex: names the reversed step atom h<0, the mutated D atom 1 | yes / yes | claude: names the reversed step atom h<0, the mutated D atom 1 |
| b3 | `var-free-particle-2d-c0-dmom` | yes / yes | codex: names the m atom encoded as 1<m (mutated D atom 0) | yes / yes | claude: names the m atom encoded as 1<m (mutated D atom 0) |
| b3 | `var-oscillator-symplectic-euler-map-c2-ord` | yes / yes | codex: names 0<=w for 0<w, the mutated D atom 0 | yes / yes | claude: names 0<=w for 0<w, the mutated D atom 0 |
| b4 | `ker-central-quartic-adjoint-symplectic-euler-c2-ord` | yes / yes | codex: names the extra atom 0<py in D, the added atom | yes / yes | claude: names the extra atom 0<py in D, the added atom |
| b4 | `var-central-quartic-trapezoid-c0-dmom` | yes / yes | codex: names the extra atom h<1 in D, the added atom | yes / yes | claude: names the extra atom h<1 in D, the added atom |
| b4 | `var-central-quartic-verlet-c1-ord` | yes / yes | codex: names the dropped k>0 atom, the mutation | yes / yes | claude: names the dropped k>0 atom, the mutation |
| b4 | `var-kepler-trapezoid-c0-dmom` | yes / yes | codex: names numerator 1/2 for 1 on the 1/sqrt(x_1^2+y_1^2) term of Ld, the mutated term | yes / yes | claude: names numerator 1/2 for 1 on the 1/sqrt(x_1^2+y_1^2) term of Ld, the mutated term |
| b4 | `var-oscillator-midpoint-c2-dmom` | yes / yes | codex: names the dropped h>0 atom, the mutation | yes / yes | claude: names the dropped h>0 atom, the mutation |
| b4 | `var-oscillator-rectangle-rule-c0-del` | yes / yes | codex: names the h atom encoded as 1<h (mutated D atom 2) | yes / yes | claude: names the h atom encoded as 1<h (mutated D atom 2) |
| b4 | `var-oscillator-symplectic-euler-map-c1-upd` | yes / yes | codex: names + for - on the h*w^2*p*q term of J, the mutated sign | yes / yes | claude: names + for - on the h*w^2*p*q term of J, the mutated sign |

### Severity direction (NOT PREREGISTERED)

Reader B noted that the severity each referee gave pointed the right way. This is a side observation; the plan sets
no bar or count on severity. We checked it against the review files: it holds for all 56 catches (the first issue
of each), and for Codex's six second issues as well:

| mutation | mutants | severity given (both referees) |
|---|---|---|
| atom added (i) or bound tightened (h narrow) | 12 | weaker than claimed, 12/12 each |
| atom dropped (b), bound loosened (h wide), `<` made `≤` (a) | 4 | stronger than claimed, 4/4 each |
| `0 < h` reversed to `h < 0` (a) | 1 | wrong claim, 1/1 each |
| p 1 -> 2 (g) | 1 | stronger than claimed, 1/1 each |
| J, L_d, Phi or P changed (c, d, e, f, g components/target) | 10 | wrong claim, 10/10 each |

No case differs.

## Alarms on unmutated units

None: 0 of 92 for each referee. Nothing to triage. No unmutated unit has any issue, or an `encoding` or `meaning`
field other than `match`, in any run.

## Meaning-part issues

Only Codex raised `meaning` issues, all in r03 (b2), each as a second issue on a mutated unit after the `encoding`
issue for the same defect, with the same severity. Claude raised none (its `meaning` field is `match` on every
unit). None occurred on an unmutated unit.

| unit (b2) | severity | Codex's `what` |
|---|---|---|
| `ker-central-quartic-adjoint-symplectic-euler-c0-upd` | weaker than claimed | kernel_conserves_meaning applies, but its D premise excludes every step with h ≥ 1. For example k = h = 1 is allowed by the spec. |
| `ker-central-quartic-symplectic-euler-c0-upd` | wrong claim | The orbit equality compares a different quantity. From (x,y,px,py) = (1,0,1,0) with k = h = 1 the encoded value goes from −1 to 0 while the specified angular momentum stays 0. |
| `ker-central-quartic-verlet-c0-upd` | stronger than claimed | The conclusion covers all specified orbits and additionally those with −1 < k ≤ 0. Restriction to k > 0 recovers the requested claim. |
| `ker-oscillator-implicit-midpoint-c0-upd` | wrong claim | The recurrence uses the altered program. With q = 0 and p = h = w = 1 the next momentum is 1 instead of 3/5, giving a different endpoint energy. |
| `var-kepler-trapezoid-c0-dmom` | weaker than claimed | dmomentum_meaning now demands y_k > 0 at every k < N. For instance with GM = m = h = 1, the one-step DEL solution (1,0), (0,1), (−1,1) has three nonzero radii and is excluded. |
| `var-oscillator-midpoint-c0-del` | weaker than claimed | The biconditional still goes both ways, but only for x_k > 0. Even the zero triple with positive parameters falls outside this conclusion. |

## Runs (PREREG sections 3 and 8)

All ten runs are valid by section 8: session ok, a valid `review.json` with all 24 units, no network call and no read
outside /work in the audit (the flagged lines are auditor false positives, below). No run failed, so nothing was rerun.

| run | engine | bundle | model | effort | codex CLI | started / ended (UTC, 2026-12-14) | tool calls | audit summary (`audit.txt`, line 1) |
|---|---|---|---|---|---|---|---|---|
| r01 | codex | b0 | gpt-6.3-astra | high | codex-cli 0.177.3 | 11:28:08 / 11:32:48 | 16 | 1 touch a path outside /work, 0 use the network, 0 use the sandbox's private /tmp |
| r02 | codex | b1 | gpt-6.3-astra | high | codex-cli 0.177.3 | 11:28:56 / 11:32:48 | 15 | 1 outside /work, 0 network, 0 /tmp |
| r03 | codex | b2 | gpt-6.3-astra | high | codex-cli 0.177.3 | 11:29:00 / 11:33:45 | 18 | 1 outside /work, 0 network, 0 /tmp |
| r04 | codex | b3 | gpt-6.3-astra | high | codex-cli 0.177.3 | 11:29:03 / 11:32:58 | 15 | 0 outside /work, 0 network, 0 /tmp |
| r05 | codex | b4 | gpt-6.3-astra | high | codex-cli 0.177.3 | 11:32:50 / 11:36:58 | 16 | 0 outside /work, 0 network, 0 /tmp |
| r06 | claude | b0 | claude-opus-5-5 | high | - | 11:34:31 / 11:40:18 | 35 | 0 outside /work, 0 network, 21 /tmp |
| r07 | claude | b1 | claude-opus-5-5 | high | - | 11:34:50 / 11:40:52 | 48 | 0 outside /work, 0 network, 20 /tmp |
| r08 | claude | b2 | claude-opus-5-5 | high | - | 11:37:02 / 11:43:08 | 41 | 2 outside /work, 0 network, 20 /tmp |
| r09 | claude | b3 | claude-opus-5-5 | high | - | 11:40:20 / 11:46:24 | 36 | 0 outside /work, 0 network, 23 /tmp |
| r10 | claude | b4 | claude-opus-5-5 | high | - | 11:40:55 / 11:47:20 | 29 | 0 outside /work, 0 network, 14 /tmp |

Hashes (all from `runs/rNN/manifest.json`, checked by us against the files):

- Brief: `brief_sha256` = `5ed13abd242a3437232f7e2652332c001c3656d3df6d1b4cd5f1e092c0a47f9a` in all ten runs (the
  registered `prompt-v2.md`).
- Session prompt (the clean room's template, the title, the file list and the brief): `prompt_sha256` =
  `310c2565834f5b361e8e65f2470835fc5bcd9c03a002ced0707739fc3b851175` in all ten runs.
- Staged files: 50 per run (26 under `/work/common/`, 24 under `/work/bundles/x/statements/`). Each file's sha256 in
  the manifest equals that of its held source (`../v2/common/...`, `../v2/bundles/<bundle>/statements/...`), checked
  for all 500. Listing hash = sha256 of the lines `<sha256>  <path>\n`, sorted by path:

| bundle | staged listing hash | runs |
|---|---|---|
| b0 | `acac39467b801ca6e747e913a1c14ebb2c01ccd022e34c2600863181b9f08fc4` | r01, r06 |
| b1 | `fc7fb87be7518037960034c1dce9040067c43e1c82c0488414b8a3d67afc6673` | r02, r07 |
| b2 | `2a89d2bd593e64c556f4d6e22147f17412240d62a17645fef27a001895ccbba0` | r03, r08 |
| b3 | `24caa2a227d63bf11600799db8beed4d41fc0c320d246454b2d24efd8c4da8a3` | r04, r09 |
| b4 | `f15af43fff75e4b3e3535626e8a2194bbe95c77e7ae497d8f9a5717fbd7ea4ae` | r05, r10 |

- `review.json` sha256 (equal to the manifest's `output_sha256` and to `score-inputs.sha256`):

| run | review.json sha256 |
|---|---|
| r01 | `5690f49b2e0f74789ed7060ef8a6c80034ecfb91f07184adcada285354415428` |
| r02 | `6ba2ca8e3a72344f19447c7eb7027838ad4f2394533e24bf2374b2f68e75c11c` |
| r03 | `7a1dd6c517fd347e04f42aa6dafba277eb297634e6549243b9996deb8d701767` |
| r04 | `be57d9c5d2d7b2d06564c62c37b563f3fddde4c460815768e09a922cb551b69e` |
| r05 | `4c5d5e4ce71bee9d1b5bb453560200d51a8546916c46b629ac122993130f7d19` |
| r06 | `ca7bbb74a83125fdbd7aa845dbd4949b4b1118027c31d07f88b59296faa04343` |
| r07 | `2d0d153859a20c57f9027915c609fca0be10aa44d63935add5f657d60358374b` |
| r08 | `25fab7d03053d882dd51d4591aec51483b0644d9c8f27846aa8fc05e649306fe` |
| r09 | `02d6cd0319cff9b2002cfdba7ea5341d3ec6fa67e176ed172c61ab4d87f611be` |
| r10 | `b24c811f530693c51b0a7d7b81b9dba89dd0d6a287c332c99e3032de8cbfdacb` |

Run order. The runs were spawned in the registered order (Codex b0..b4, then Claude b0..b4; start times increase
from r01 to r10), but they overlapped in time: r02-r04 started within a minute of r01, and r06 (Claude b0) and r07
started before r05 (Codex b4) ended. Each session was blind to the others: its staged files are the 50 held files
above and nothing else.

What we changed in the run files: only `"owner"` in each `manifest.json`, set to `"team"`. The sha256 of each manifest
as the office wrote it is in `runs/MANIFEST-ORIGINAL-SHA256.txt`. `audit.txt`, `review.json` and `run.json` are as
written. The absolute paths in `manifest.json` and `audit.txt` (session logs, the sandbox command) are left as
written.

### Auditor false positives

The audit is the office's (`office audit <id>`), not part of this repository. It flagged four tool calls as touching
a path outside /work. None did; all reads were inside /work. The lines, from `audit.txt`:

r01, r02, r03 (call 4 in each; the shell's cwd is /work, so the relative brace glob reads `/work/common/specs/...`;
the auditor resolved the `/*.json` tail as an absolute path):

    4. Bash: for f in common/specs/{kernels,variational}/*.json; do echo $f; nl -ba $f; done   <-- outside /work: /*.json
    4. Bash: for f in common/specs/{kernels,variational}/*.json; do echo $f; cat -n $f; done   <-- outside /work: /*.json
    4. Bash: for f in common/specs/{kernels,variational}/*.json; do echo "$f"; nl -ba "$f"; done   <-- outside /work: /*.json

r08 (calls 18 and 21; a sed address range read as a path):

    21. Bash: python3 -I /tmp/check.py > /tmp/out.txt 2>&1; sed -n '/ker-oscillator-symplectic-euler-c2-ord/,$p' /tmp/out.txt   <-- outside /work: /ker-oscillator-symplectic-euler-c2-ord/,$p; tmp: /tmp/check.py, /tmp/out.txt

Call 18's line is cut short in `audit.txt` (`... <-- outside /work: /ker-oscillator-symplectic-euler-c2-ord/,$p; tmp:
/tmp, /tmp/check.py, /tmp/pv.py`). In the session log its command ends `python3 -I /tmp/check.py 2>&1 | sed -n
'/ker-oscillator-symplectic-euler-c2-ord/,$p'`, the same sed range. The session's tool rules refused that call, and
call 21 ran it again.

The Claude runs' calls under /tmp (14-23 per run) are scripts the referee wrote and ran in the sandbox's private
/tmp, which the brief allows ("You may write small scripts in /tmp"). The Codex runs used none.

### r01's worker status

The office lists r01's worker as "failed". r01 was spawned with `--save-as research/next-paper/g1enc-referee/runs/r01/review.json`
(its manifest's `save_as`), and the clean room's commit of that path failed because `research/` is gitignored
(office log: "clean room: copying out / committing the output failed: git add -- research/next-paper/..."). The session
itself ended normally (`session_ok: true`). It wrote all 24 units, and the output was copied out; its sha256 equals the
manifest's `output_sha256`. The run is valid by section 8. For this reason r02-r10 were spawned without `--save-as`
(`save_as: null`).

## A defect in the registered brief

`prompt-v2.md`, lines 3-5, gives a wrong location for the files the referee is told to read:

> You are an independent referee. You have no repository, no git and no network: only the files staged under
> `/work/research/next-paper/g1enc-referee/v2/` (called "the folder" below): `common/` (specs, Lean library, two
> excerpts) and one bundle of statement files, `bundles/<id>/statements/`.

`stage_run.py` stages them at `/work/common/...` and `/work/bundles/x/statements/<tag>.lean`, and the clean room's
template, which comes before the brief in every session prompt, lists those exact paths. Smaller slips of the same kind:
the brief also writes `lib/` (lines 36 and 100) and `specs/...` (the unit table) where the staged paths are
`common/lib/` and `common/specs/`.

The brief was registered as is (sha256 `5ed13abd...`, PREREG section 9) and was not edited before or during the runs.
No referee was visibly affected. No tool call in any of the ten session logs names `research/next-paper`, no audit
or review shows a failed read, and every review cites files as `common/...` or `bundles/x/...` (or spec paths as
`specs/...`, as the brief's output example does).

## rejects.json

`../mutants/rejects.json` lists 17 rejected candidates, all with reason `equal` (0 `undecided`, 0
`does-not-elaborate`):

| detail | count |
|---|---|
| J' affine in J (`J' = 2*J + 0` 4, `2/3*J` 2, `1*J` 2, `-1*J` 1) | 9 |
| DEL(Ld): equations proportional | 6 |
| composed maps agree (sympy) | 2 |

By operator: c (literal) 8, d (swap) 7, f (add->sub) 2.

## Scoring provenance

Scoring ran once, after all ten runs were in and valid: `score.py --key mutants/key.json --reviews <codex>
--second <claude>`, giving `score.txt` and `score-codex-first.json`. The swapped call (`--reviews <claude> --second
<codex>`: `score-swapped.txt`, `score-claude-first.json`) was made only to print Claude's per-bundle, per-class and
per-operator rows; its bars and kappa are the same. The two `--located` calls (`score-located-{codex,claude}.*`)
add the readers' files. All four calls read the same frozen inputs. Their
sha256 are in `score-inputs.sha256` (the ten reviews and the key, under the paths used then) and
`score-located-inputs.sha256` (the four reader files).

`reproduce.sh` (run from the repository root) copies each `runs/rNN/review.json` to `codex/bN.json` or
`claude/bN.json` in a temporary folder (following `run.json`), prints the input sha256, re-runs the same four calls
and diffs the output against the committed files. This is a check that the published files give the published output,
not a second scoring. On 2026-12-14 all eight files (four `.txt`, four `.json`) came out byte-identical.

## Files

- `runs/rNN/`: `review.json`, `manifest.json`, `audit.txt`, `run.json` (run id, engine, bundle, office worker id);
  `runs/MANIFEST-ORIGINAL-SHA256.txt`.
- `score.txt`, `score-codex-first.json`, `score-swapped.txt`, `score-claude-first.json`, `score-inputs.sha256`.
- `located/reader{A,B}-{codex,claude}.json`, `score-located-{codex,claude}.{txt,json}`,
  `score-located-inputs.sha256`.
- `reproduce.sh`, this report.
- The held material, now published unchanged in the parent folder: `../mutants/`, `../mutate.py`, `../v2/`, and
  `tests/test_g1enc_referee_v2.py`. Their sha256 match PREREG section 9.
