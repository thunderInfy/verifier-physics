"""P2 baseline: a rule-based translator from scientific sentences to layer-A readings (no model, no network).

Usage:  python3 translator.py <sentences.json> <out_readings.json> <out_refusals.json>

Standard library only. It imports `reading_schema` (found next to this file, in ./benchmark, or in the current
directory) to validate each claim and the whole file; if no copy is found, it still runs, without validating.
The output is deterministic: it uses no randomness, and sets are always sorted before they are written. Two runs on
dev gave byte-identical files.

What it does
------------
The rules table at the top is plain data: attributions, context markers, whole-sentence refusal patterns,
instance-name lexicon, family marks, problem and dimension words, property cues, order phrases, stability senses,
hypothesis tags, and a property -> claim-kind map. The engine below the table works like this:
  1. Strip bibliographic brackets and attributions ("It was shown by X that", "We prove that").
  2. Try the whole-sentence rules in order: hedge, numerical experiments, prose/history, evaluative words,
     construction descriptions -> out-of-scope; construction verbs (T5) and "any/all/every ... scheme",
     "a/an ... scheme", "these/such schemes", or a plural or bare subject -> class-of-schemes; unresolved
     references ("the result", "the same limiter"), "respectively", "a sufficient condition is", "e.g." members,
     negation -> unparsed.
  3. Split off a leading condition ("If/Assume/Suppose/Let ... then", "Under ..., we have", "For the scheme (x), if
     ... then"), the subject and the predicate. Split the predicate into conjoined chunks ("(i) ... (ii)",
     ", and is"). Elaborations after an em dash, "i.e." or "in the sense that" are not read for properties.
  4. Resolve the subject from the sentence and the `scheme` field. The field is anchored at the subject's equation
     number where it prints one, else its first clause is used; then come the instance lexicon, the family marks in
     the order of policy 4.1, and time/problem/dimension by rules 2.10/2.11. Scope (rule 2.7): a name -> instance;
     a free element (free letter, "a ... flux", generic H(...), a family that leaves a function free) -> class;
     a printed update -> instance `unnamed`; otherwise class with T3.
  5. Find property cues (policy 4.3 wording; an earlier row wins on overlap) and order phrases (rule 5). Read the
     conditions after the first cue. Every conjunct of a condition must get a hypothesis tag of 4.4, or the
     sentence is refused (unparsed). A predicate that is only a displayed formula becomes `stated_formula`.
  6. Fill the quantifier, flags, direction, data and ties mechanically (rules 1, 3.3, 4, 6). Rule 4.3 ("if, and for
     three-point schemes only if") gives two claims.
  7. Map each property to candidate claim kinds of physverify/claimkinds.py (PROPERTY_TO_KINDS; written into the
     claim's `note`). A property with no kind (entropy_conservation, e_scheme, monotonicity_preserving,
     inequality-type stated formulas, invariant_domain, representable_as, ...) is not emitted. It is refused as
     `no-kind`: as a part when the sentence keeps another claim, else whole.
Every claim is checked with reading_schema.validate_claim. A claim that fails would be refused as
unparsed/schema-invalid; on dev, none failed. An item refused whole gets `{"reason": "not-checkable"}` and a note
naming the real reason.

Interpretation choices made for this task (the task text overrides the policy here):
  * The policy reads class sentences as classes. This task lists `class-of-schemes` as a refusal reason, so a
    sentence whose WORDING quantifies over schemes (any/all/every, a/an X scheme, plural or bare generic subjects,
    "these/such schemes", construction sentences) is refused whole. A singular subject ("the scheme (4.14)",
    "Then U ...") whose free elements come only from the `scheme` field is still read; following rule 2.7, it is
    read as scope `class`.
  * `no-kind` means that no claim kind of the registry corresponds to the layer-A property. The layer-A reading
    itself was written without looking at kinds; the kind lookup only decides whether the claim is kept.

Final counts on dev (138 sentences, measured with this file)
------------------------------------------------------------
  items with claims: 56; items refused whole: 82; claims made: 65 (13 instance, 52 class).
  refusals: 86 = 82 whole + 4 part.
    whole: class-of-schemes 27, out-of-scope 27, unparsed 17, no-kind 11
    part:  no-kind 4 (all `entropy_conservation` pairs next to a kept claim)
  claims by property: entropy_stability 17, maximum_principle 13, order_of_accuracy 13, tvd 5, stability 5,
    stated_formula 2, convergence 2, sign_property 2, conservation 1, monotone 1, limit_weak_solution 1,
    limit_entropy_solution 1, ssp 1, consistency 1.
  The readings file passes reading_schema.validate_file with the dev ids in order (0 errors).
  ACCURACY IS UNKNOWN: there is no answer key. Only the format was checked. The content was compared by eye with
  the policy's own worked examples that happen to be dev items. These come out as the policy prints them:
  henrick_aslam_powers_2005_mapped:03, mfa_oslo_notes:02, :04, :16 and :19; tadmor_2003_acta:05/07 follow rule 4.3.
  The policy's examples that are class sentences (mfa_oslo_notes:14, tadmor_1987_viscosity:02,
  jiang_shu_1995_weno:01, zhang_shu_2010_maxprinciple:01) are refused as class-of-schemes on purpose (see above).

Five example translations (dev)
-------------------------------
  mfa_oslo_notes:02 "Consequently, the energy grows at every time step for any choice of ∆x, ∆t."
    -> instance linear_scheme/central_difference, explicit, linear_advection, dim 1; stability{sense: energy};
       cfl unconditional; polarity negative; direction sufficient; hypotheses [context_hypotheses].
  mfa_oslo_notes:04 "The upwind scheme is thus conditionally stable."
    -> instance linear_scheme/upwind; stability{unspecified}; cfl existential_bound; [cfl_some]; tie T2.
  henrick_aslam_powers_2005_mapped:03 "... the version of this scheme implemented by Jiang and Shu ... is, in
    general, only third-order accurate at critical points."
    -> instance weno/weno_js, semi_discrete; order_of_accuracy{3, at_most, region critical_points};
       [unstated:smoothness]; tie T1b; direction none.
  tadmor_2003_acta:05 "The conservative scheme (4.7) and (4.3) is entropy-stable, if - and for three-point schemes
    (p = 1) only if - it contains more viscosity than the entropy-conservative one (4.6) ..."
    -> two class viscosity_form_scheme claims, entropy_stability [coefficient_condition]: one `sufficient`,
       one with points 3 and `equivalent`.
  zhang_shu_2010_maxprinciple:07 "If (2.1) is (k + 1)-th order accurate for smooth solutions and ū^n_j ∈ [m, M],
    then the revised scheme ... is also (k + 1)-th order accurate and satisfies the maximum principle ...,
    under the CFL condition (2.6)."
    -> two class claims (k free, params universal): order_of_accuracy{k+1, at_least, T1} and
       maximum_principle{global}; both [cfl_bound, data_condition, premise:order_of_accuracy, smooth_solution].

Five example refusals (dev)
---------------------------
  mfa_oslo_notes:14 "Any consistent and conservative monotone three-point ..." -> whole, class-of-schemes,
    rule class-quantifier, span "Any consistent and conservative monotone three-point finite volume scheme".
  zhang_shu_2010_maxprinciple:16 "We clearly observe ..." -> whole, out-of-scope, N2-numerical-experiments.
  zhang_shu_2010_maxprinciple:15 "The result is also valid ..." -> whole, unparsed, unresolved-reference.
  osher_tadmor_1985_convergence:09 "Then the numerical flux, h, is an E-flux ..." -> whole, no-kind,
    property-without-kind:e_scheme.
  fjordholm_mishra_tadmor_2012_tecno:02 "... is second-order accurate and entropy conservative ..." -> the order
    claim is kept; part, no-kind, property-without-kind:entropy_conservation, span "entropy conservative".

Known limitations
-----------------
  * Accuracy unmeasured (no answer key). The rules were written and tuned on the 138 dev sentences only and are
    surely overfitted to their wording: lexicon entries, the N1/N4 word lists and the IGNORABLE_CONDITION phrases.
  * The whole-sentence patterns are blunt. One evaluative word ("efficient", "better", "advantages") refuses the
    whole sentence even when it also states a checkable claim (policy N1 drops only that pair). Any negation word
    in the predicate refuses the sentence (only "energy grows" is read as a negative claim).
  * The class-of-schemes refusal drops all generic and existential sentences. The policy would read these.
  * Family, scope and time come from regexes over the `scheme` field. Known weak spots: viscosity_form vs
    conservative_scheme when the field prints a concrete Q; limiter_modified_scheme (`base` guessed from words);
    T3 vs class vs instance `unnamed`; the instance name read from the field (e.g. mfa_oslo_notes:20 -> ssprk22).
    Rule 2.9 (several subjects or problems) is not implemented: such sentences are refused or get one claim.
  * Hypothesis tags come from keyword patterns. Numbered conditions (rule 3.6) are tagged only when the words
    around them say what they are ("CFL condition (4.45)", "Q(x) satisfies (3.2)"); otherwise the sentence is
    refused as unparsed. Conditions inside elaborations (after "—", "i.e.") are ignored, except smoothness.
  * `quantifier.data` is never `specific`. `sub_checks` are always empty: "e.g." sentences are refused. ssp_coefficient
    sentences are refused. The property_params `norm` is always `unspecified`.
  * The property -> claim-kind map is coarse, and it decides only keep vs no-kind. It does not check that a spec
    for that kind could be written.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# =====================================================================================================
# RULES TABLE (plain data)
# =====================================================================================================

READER = "p2-baseline-rules-v1"
# sha256 of benchmark/READING_POLICY.md as given to the author (the policy this translator follows).
POLICY_SHA256 = "6af94bdf36be403655a7595e5666270320714cd9b3ad1ed238311dd5b0b7a2c0"

# ---- attributions stripped (policy step 3)
ATTRIBUTIONS = [
    r"^it was shown by [^,]*? that\s+",
    r"^it has been shown that\s+(?=the scheme|the method)",
    r"^it is well known that\s+",
    r"^we (?:also )?(?:prove|show) that\s+",
    r"^we then show that\s+",
    r"^a detailed analysis reveals that\s+",
]

# ---- sentence openers that import conditions from outside (hypothesis tag context_hypotheses)
CONTEXT_MARKERS = r"^(?:then|consequently|hence|in particular|moreover|furthermore)\b,?\s*"

# ---- whole-sentence refusals, tried in order: (rule, reason, regex on the sentence)
WHOLE_RULES = [
    ("N3-hedge", "out-of-scope", r"\b(?:may|might|seems?|appears? to|in practice)\b"),
    ("N2-numerical-experiments", "out-of-scope",
     r"\b(?:we (?:clearly )?observe|observed|numerical (?:examples|tests|experiments|results)|in all these tests"
     r"|have been found|has been found|is found to)\b"),
    ("prose-history", "out-of-scope",
     r"\b(?:it has been shown that the previously|previously published|former algorithms|is discussed"
     r"|the main (?:advantages?|difference)|advantages?|it is clear that)\b"),
    ("N1-evaluative", "out-of-scope",
     r"\b(?:less dissipat\w*|better|improve\w*|enhancements?|easiness|desirable|robust|efficient"
     r"|in a non-trivial way|highly nonlinear|sharp resolution|deficiency)\b"),
    ("N4-construction-description", "out-of-scope",
     r"\b(?:is derived from|are derived|is based on|is balanced by|a correction is given|uses an?|do not involve)\b"),
    ("construction-T5", "class-of-schemes",
     r"\b(?:we (?:construct|design|present|propose|develop)|this paper presents|(?:is|are|was|were) "
     r"(?:developed|proposed|constructed|designed|presented)|framework to construct|can be used to construct)\b"),
    ("property-as-subject", "out-of-scope", r"^(?:entropy stability|stability|convergence) (?:implies|follows)\b"),
    ("unresolved-reference", "unparsed",
     r"^(?:the|this) (?:result|same idea)\b|\bthe same (?:result|limiter|idea)\b|\bthis (?:property|result)\b"
     r"|\bsimilarly afflicted\b|\bin both cases\b|\bthe converse\b"),
    ("no-subject", "unparsed", r"^we (?:prove|show) (?!that)"),
    ("class-quantifier", "class-of-schemes",
     r"\b(?:any|all|every|general)\s+(?:[\w\-]+\s+){0,9}?(?:schemes?|methods?|discretizations?)\b"),
    ("class-indefinite-subject", "class-of-schemes",
     r"^(?:\((?:i|ii|iii|iv)\)\s*)?(?:for )?an? (?:[\w\-]+ ){0,4}(?:scheme|method|discretization)\b"),
    ("class-demonstrative", "class-of-schemes", r"\b(?:these|such) (?:[\w\-]+ ){0,3}(?:schemes|methods)\b"),
    ("respectively", "unparsed", r"\brespectively\b"),
    ("sufficient-condition-form", "unparsed", r"\ba sufficient condition is\b"),
    ("subsequence", "unparsed", r"\bup to a subsequence\b"),
    ("named-member", "unparsed", r"\(e\.g\.|\bfor example\b|\bsuch as\b"),
    ("several-subjects-or", "unparsed", r"\bthe (?:dg|finite volume) scheme or the\b"),
]

# plural or bare scheme nouns in the subject make it a generic class (policy rule 1.1)
PLURAL_SCHEME_NOUN = r"\b(?:schemes|methods|discretizations|integrators|limiters)\b"
SCHEME_NOUN = r"\b(?:scheme|method|discretization|integrator|limiter|flux|reconstruction)\b"

# ---- instance names (policy 4.2): (name, regex, family-or-None meaning "by problem")
INSTANCE_LEXICON = [
    ("weno_m", r"WENO5M|WENO-M\b|mapped WENO"),
    ("weno_z", r"WENO-Z\b|WENO Z\b"),
    ("weno_js", r"WENO-JS\b|WENO5 of Jiang and Shu|implemented by Jiang and Shu"),
    ("tecno", r"\bTeCNO scheme\b(?!s)"),
    ("modified_lax_friedrichs", r"modified Lax[-–]Friedrichs scheme"),
    ("lax_friedrichs", r"(?<!modified )Lax[-–]Friedrichs'? (?:scheme|method)"),
    ("lax_wendroff", r"Lax[-–]Wendroff (?:scheme|method)"),
    ("beam_warming", r"Beam[-–]Warming (?:scheme|method)"),
    ("nessyahu_tadmor", r"Nessyahu[-–]Tadmor (?:scheme|method)"),
    ("kurganov_tadmor", r"Kurganov[-–]Tadmor (?:scheme|method)"),
    ("godunov", r"Godunov'?s? (?:scheme|method)"),
    ("roe", r"\bRoe (?:scheme|method|solver)\b"),
    ("hll", r"\bHLL (?:scheme|solver|flux)\b"),
    ("crank_nicolson", r"Crank[-–]Nicolson"),
    ("backward_euler", r"backward Euler (?:method|scheme)"),
    ("ssprk22", r"second[- ]order SSP Runge[-–]Kutta|SSPRK\(?2,\s*2"),
    ("ssprk33", r"third[- ]order (?:SSP|TVD) Runge[-–]Kutta|SSPRK\(?3,\s*3"),
    ("rk4", r"classical RK-?4|classical fourth[- ]order Runge"),
    ("upwind", r"\bupwind (?:scheme|method)|upstream differencing scheme"),
    ("central_difference", r"\bcentral (?:difference )?scheme\b"),  # only with linear advection, see engine
]
INSTANCE_FAMILY = {
    "weno_m": "weno", "weno_z": "weno", "weno_js": "weno", "tecno": "eno",
    "lax_friedrichs": "central_scheme", "modified_lax_friedrichs": "central_scheme",
    "nessyahu_tadmor": "central_scheme", "kurganov_tadmor": "central_scheme",
    "godunov": "conservative_scheme", "roe": "conservative_scheme", "hll": "conservative_scheme",
    "crank_nicolson": "time_integrator", "backward_euler": "time_integrator",
    "ssprk22": "runge_kutta", "ssprk33": "runge_kutta", "rk4": "runge_kutta",
    "upwind": "BY_PROBLEM", "central_difference": "linear_scheme",
    "lax_wendroff": "BY_PROBLEM", "beam_warming": "BY_PROBLEM",
}
EXPLICIT_NAMES = ("upwind", "central_difference", "lax_friedrichs", "modified_lax_friedrichs", "lax_wendroff",
                  "beam_warming", "godunov", "nessyahu_tadmor")
IMPLICIT_NAMES = ("crank_nicolson", "backward_euler")

# ---- family marks (policy 4.1 / 2.8), first match wins; searched in the subject text, then the
#      local description of the scheme in the `scheme` field
FAMILY_MARKS = [
    ("relaxation_runge_kutta", r"relaxation Runge[-–]Kutta"),
    ("runge_kutta", r"Runge[-–]Kutta"),
    ("linear_multistep", r"multi-?step"),
    ("time_integrator", r"time discreti[sz]ation|time integrator"),
    ("polynomial_limiter", r"^\s*limiter\b|\blimiter$"),
    ("numerical_flux", r"^\s*(?:the )?numerical flux\b"),
    ("eno", r"TeCNO|(?<!W)ENO\b"),
    ("weno", r"\bWENO"),
    ("limiter_modified_scheme", r"with (?:the )?limiter|from the limiter|limiter at (?:every|each)"),
    ("cell_average_scheme", r"finite volume or DG|DG or finite volume|cell[- ]average scheme|cell averages of a DG"),
    ("dg", r"\bDG\b|discontinuous Galerkin"),
    ("central_scheme", r"\bcentral scheme\b"),
    ("incremental_form_scheme", r"incremental form|C_\{[+\-],|C\^n_\{j\+1/2\}\s*\("),
    ("viscosity_form_scheme", r"viscosity|viscous form|\bQ_\{ν|\bP_\{ν|\bQ\(x\)|coefficient of n"),
    ("conservative_scheme",
     r"conservative|conservation form|finite[- ]volume|numerical flux|\bflux\b|\(F\^n_\{j\+1/2\}|g\*?_\{ν\+1/2\} − g"
     r"|λ\s*\[\s*(?:h|f̂)\("),
]
# families whose definition leaves a function or coefficients free: always scope class (rule 2.1)
FREE_BY_FAMILY = ("viscosity_form_scheme", "incremental_form_scheme", "limited_scheme", "cell_average_scheme",
                  "polynomial_limiter")

# ---- free elements in the `scheme` field (rule 2.7 a-d)
FREE_ELEMENT_FIELD = [
    r"^\s*(?:class of|family of)",
    r"^[^:;(]{0,40}\b(?:schemes|methods)\b",
    r"\b(?:a|an|any|an arbitrary)\s+(?:[\w\-()]+\s+){0,4}?(?:numerical\s+)?(?:flux|limiter|slope|viscosity|matrix|reconstruction|set)\b",
    r"\b(?:monotone|Lipschitz|consistent|two-point|positivity preserving)\s+(?:numerical\s+)?flux\b",
    r"=\s*H\(|\bC_[+\-]\(",
    r"\bdegree[- ]k\b|\bk-th order\b|\bk ≥ 1\b|\br ≥ 2\b|\(2k\+1\)-point|\(2p\+1\)-point",
]
# free elements printed in the sentence (rule 2.7 b, c)
FREE_ELEMENT_SENTENCE = [
    r"\bQ\^?k?\(x\)|\b(?:the coefficients|g_j|numerical flux F|slopes?|its viscosity (?:function|coefficient)"
    r"|the eigenvalues of (?:\(the symmetric part of\) )?its viscosity)\b",
]

# ---- update / time indicators (rule 2.10)
TIME_SEMI = r"semi-?discrete|method of lines|d/dt|\bd\w+/dt\b|\bdf/dx\|"
TIME_IMPLICIT = r"\bimplicit\b|Crank[-–]Nicolson|backward Euler"
TIME_EXPLICIT = r"\bexplicit\b|\^\{?n\+1\}?\S{0,12}\s*=(?!\s*\[)|forward Euler|\(U\^\{n\+1\}_j − U\^n_j\)/∆t"

# ---- problem words (rule 2.11), first match wins
PROBLEM_RULES = [
    ("linear_advection", r"linear (?:advection|transport)|\bU_t \+ aU_x|u_t \+ a ?u_x|∂_t q \+ c∂_x q"),
    ("euler", r"\bEuler equations\b"),
    ("shallow_water", r"shallow water"),
    ("linear_system", r"\blinear (?:symmetrizable )?systems?\b"),
    ("convection_diffusion", r"convection[- ]diffusion"),
    ("scalar_conservation_law", r"\bscalar\b"),
    ("hyperbolic_system", r"\bsystems?\b"),
    ("BARE_CONS_LAW", r"conservation laws?|u_t \+ f\(u\)_x = 0|U_t \+ f\(U\)_x = 0"),
]
DIMENSION_RULES = [
    (1, r"one[- ]dimensional|\b1D\b|one dimensional|U_t \+ a ?U_x|u_t \+ f\(u\)_x"),
    (2, r"two[- ]dimensional|\b2D\b|two dimensional|two space dimensions|\(vω\)_y"),
    (3, r"three[- ]dimensional|\b3D\b"),
    ("any", r"multi-?dimensional|any space dimension|R\^d\b"),
]

# ---- property cues (policy 4.3), searched in the predicate; earlier rows win on overlapping spans
PROPERTY_CUES = [
    ("other:SOR-TVD", r"SOR[- ]TVD|TVD[- ]SOR"),
    ("ssp", r"strong(?:ly)? stab\w*|\bSSP\b|strong stability preserving|preserves? the stability of forward Euler"),
    ("ssp_coefficient", r"CFL coefficient|SSP coefficient"),
    ("entropy_conservation", r"entropy[- ]conservative|entropy (?:equality|identity)"),
    ("entropy_stability", r"entropy[- ]stab(?:le|ility)|(?:cell |discrete )?entropy inequality|entropy dissipation estimate"),
    ("e_scheme", r"\bE[- ](?:scheme|flux|method)\b"),
    ("limit_weak_solution", r"\bis a weak solution\b"),
    ("limit_entropy_solution", r"lim_\{[^}]*\}[^,]*? is the entropy solution"),
    ("ORDER", None),  # order / rate phrases, handled by ORDER_RE
    ("convergence", r"\bconverge(?:s|nt)?\b|\bis convergent\b|→ U in"),
    ("consistency", r"\bconsistent with\b"),
    ("conservation", r"\bis conservative\b|\bconserves\b|without changing the (?:cell )?average"),
    ("tvb", r"\bTVB\b|total variation bounded"),
    ("tvd", r"\bTVD\b|\bTVNI\b|\bTVDM\b|total variation (?:diminishing|non-?increasing)"),
    ("monotonicity_preserving", r"monotonicity[- ]preserving|monotonicity property|no new extrema"),
    ("monotone", r"\bmonotone\b"),
    ("maximum_principle",
     r"maximum principle|∈\s*\[m,\s*M\]|\bmin\S*\s*\(.*?\)\s*[⩽≤].*?[⩽≤]\s*max|\bmin_\w+\s*\S+\s*[⩽≤]\s*\S+\s*[⩽≤]\s*max"
     r"|L∞ estimate|\b[a-z] < u\S* < [a-z]\b|‖U\^\{n\+1\}‖_\{L∞\}\s*[⩽≤]\s*‖U\^n‖_\{L∞\}"),
    ("positivity", r"\bpositiv\w*|\bnon-?negative\b"),
    ("invariant_domain", r"invariant (?:domain|set)|∈ G\b"),
    ("stability", r"\bstab(?:le|ility)\b|energy estimate|energy grows"),
    ("shock_speed", r"shock speed"),
    ("sign_property", r"sign property"),
    ("representable_as", r"can be written in|admits the form"),
    ("coefficient_condition", r"contains? more (?:numerical )?viscosity"),
]
NEGATIVE_PREDICATES = [("stability", r"energy grows")]  # property cue that is itself a denial

ORDER_WORDS = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7,
               "eighth": 8, "ninth": 9, "tenth": 10}
ORDER_RE = re.compile(
    r"(?P<lead>\(?\bat least\)?\s*|\bat most\s*|\bno more than\s*|\bonly\s*|\bjust\s*)?"
    r"(?:of\s*\(?at least\)?\s*)?"
    r"(?P<o>\(\s*[a-z0-9][a-z0-9 +\-−]*\)\s*-?\s*th|\d+\s*(?:st|nd|rd|th)|first|second|third|fourth|fifth|sixth|seventh"
    r"|eighth|ninth|tenth|\d?[a-z]\s*-?th|arbitrarily high|high)"
    r"\s*[- ]?\s*order\s*(?P<what>accura\w*|scheme|discreti\w*|convergence|rate)?",
    re.I)
OPTIMAL_ORDER = r"\b(?:optimal|formal|design|full|expected) order\b"

# ---- stability senses (4.3)
STABILITY_SENSES = [("energy", r"energy"), ("l2", r"von Neumann|\bl2\b|\bL2\b"), ("l1", r"L1|\bl1\b"),
                    ("linf", r"L∞|\blinf\b|L-infinity"), ("any_norm", r"in any norm")]

# ---- hypothesis tags (4.4) found in condition text: (tag, regex)
HYPOTHESIS_RULES = [
    ("cfl_bound", r"(?:CFL|CFL-like|CFL-type)\s+(?:condition|restriction)s?\b(?![^,]*suitable)"
                  r"|under the restriction \(\d|(?:Δt|∆t|dt)\s*[≤⩽]|λ\s*a\s*≤|aλ ≤"),
    ("cfl_some", r"suitable CFL|appropriately chosen CFL|sufficiently small (?:time|Δt|∆t)|\bconditionally\b"),
    ("smooth_solution", r"smooth (?:solutions?|regions?|data|flux)|sufficiently smooth"),
    ("boundary_condition", r"boundary conditions?"),
    ("mesh_condition", r"\bon (?:a |the )?(?:rectangles?|triangles?|uniform (?:mesh|grid)|rectangular meshes)"),
    ("flux_condition", r"\bconvex\b|\bconcave\b|Lipschitz continuous flux|A\(u\)\s*=\s*A|constant coefficient case"),
    ("convergence_assumed", r"if it converges|converges? boundedly"),
    ("coefficient_condition",
     r"coefficients?\b[^;]{0,30}satisf|\bQ\^?k?\(x\)[^;]{0,30}satisf|\bQ\(x\) is Lipschitz|viscosity (?:function|coefficient)"
     r"|eigenvalues of|contains? more (?:numerical )?viscosity|\bF\(a,\s*b\)|non-?decreasing for fixed|\bQ\*\*\(v"),
    ("data_condition", r"∈\s*\[m,\s*M\]|in the range \[m|initial data of bounded|bounded total variation|U0 ∈"
                       r"|monotone data|∈ \[m, M\] \(for any"),
    ("unconditional", r"for any choice of\s*∆x,\s*∆t|\bunconditionally\b|for any (?:Δt|∆t|dt)\b"),
]
# premises: a property predicated of the subject or of a component inside a condition (rule 3.1, 3.4)
PREMISE_RULES = [
    ("premise:ssp", r"forward Euler[^,]*?\bis (?:TVD|strongly stable|stable|contractive)"),
    ("premise:order_of_accuracy", r"\bis \(?[a-z0-9 +]+\)?-?\s*th order accurate|\bis \w+[- ]order accurate"),
    ("premise:representable_as", r"can be written in"),
]
SUBJECT_PREMISES = [  # behavioural attributes printed before the subject noun
    ("premise:consistency", r"\bconsistent\b"),
    ("premise:monotone", r"\bmonotone\b"),
    ("premise:entropy_stability", r"\bentropy[- ]stable\b"),
    ("premise:tvd", r"\bTVD\b|\bTVNI\b"),
    ("premise:conservation", r"\bconservative\b"),  # not recorded when the family already says it
]
# condition phrases that are not conditions (index ranges, domains of a displayed formula)
IGNORABLE_CONDITION = r"for all n\s*,?\s*j|∀\s*n\b[^,;.]*|∀\s*j\b|for all n\b|for any T > 0|for all i, j and|for all j and α" \
                      r"|for a constant C_k[^.]*|with initial data U0|as ∆x, ∆t → 0|∀ i ∈ Z, T ≥ 0|for arbitrary ε_k > 0"

# ---- claim kinds of physverify/claimkinds.py that a layer-A property can map to. A property with no
#      kind here is refused with reason `no-kind` (the task's closed list).
PROPERTY_TO_KINDS = {
    "order_of_accuracy": ["consistent_order_p", "truncation_order_smooth_data", "reconstruction_order_p"],
    "convergence_rate": ["converges_order_p", "converges_order_p_l1", "converges_order_p_linf"],
    "convergence": ["converges_to_riemann_solution"],
    "limit_weak_solution": ["limit_is_weak_solution"],
    "limit_entropy_solution": ["selects_entropy_solution", "selects_entropy_solution_semidiscrete"],
    "tvd": ["tvd_under_cfl", "tvd_monotone_class", "tvd_limiter_class", "tvd_incremental_form",
            "tvd_under_cfl_all_n"],
    "ssp": ["ssp_preserves", "ssp_class_preserves"],
    "ssp_coefficient": ["ssp_coefficient"],
    "maximum_principle": ["local_max_principle_under_cfl", "local_max_principle_monotone_class",
                          "max_principle_incremental_form", "cell_average_max_principle",
                          "local_max_principle_under_cfl_all_n"],
    "positivity": ["positive_under_cfl", "positive_depth_under_cfl"],
    "stability": ["von_neumann_stable_under_cfl", "stable_for_small_cfl"],
    "monotone": ["monotone_under_cfl"],
    "conservation": ["conservative", "conservation_class"],
    "consistency": ["consistent"],
    "entropy_stability": ["entropy_stable_tadmor"],
    "shock_speed": ["correct_shock_speed"],
    "sign_property": ["eno_sign_property"],
    "stated_formula/equality": ["stated_identity"],
}

# Mechanical sets of the policy (mirrors reading_schema.py)
NO_CFL_PROPERTIES = ("order_of_accuracy", "convergence_rate", "consistency", "conservation",
                     "conserves_functional", "representable_as", "coefficient_condition", "ssp_coefficient",
                     "sign_property", "stated_formula", "entropy_conservation")
NO_CFL_FAMILIES = ("polynomial_limiter", "numerical_flux")
NO_DATA_PROPERTIES = ("coefficient_condition", "ssp_coefficient", "representable_as")
ORDER_PROPERTIES = ("order_of_accuracy", "convergence_rate")
LIMIT_PROPERTIES = ("convergence", "limit_weak_solution", "limit_entropy_solution")
FLUX_FORM_FAMILIES = ("conservative_scheme", "viscosity_form_scheme", "numerical_flux")
TIME_INTEGRATOR_FAMILIES = ("relaxation_runge_kutta", "runge_kutta", "linear_multistep", "time_integrator")
BARE_CONS_LAW_TIE = {"tie": "unlisted", "changes": {"class_params.problem": "hyperbolic_system"}}

# =====================================================================================================
# ENGINE
# =====================================================================================================

I = re.I


class Refuse(Exception):
    def __init__(self, reason, rule, span):
        super().__init__(rule)
        self.reason, self.rule, self.span = reason, rule, span


def _search(pattern, text, flags=I):
    return re.search(pattern, text, flags) if text else None


def _span(sentence, m_text):
    """A substring of the sentence (the matched text if it is one, else the sentence)."""
    if m_text and m_text in sentence:
        return m_text
    return sentence


def scheme_text(item):
    s = item.get("scheme")
    if isinstance(s, dict):
        return s.get("definition") or ""
    return s if isinstance(s, str) else ""


def strip_examples(text):
    return re.sub(r"\((?:e\.g\.|for example)[^()]*\)", " ", text)


def local_description(subject, field):
    """The part of the `scheme` field that describes the subject: anchored at an equation number of the
    subject when the field prints it, else the field's head (up to the first ';')."""
    field = strip_examples(field)
    for num in re.findall(r"\((\d+\.\d+[a-z]?)\)", subject):
        pos = field.find("(" + num + ")")
        if pos >= 0:
            start = max(field.rfind(";", 0, pos) + 1, pos - 90)
            end = field.find(";", pos)
            return field[start:end if end > 0 else len(field)]
    head = field.split(";")[0]
    return head[:400]


def find_instance(subject, local, problem):
    for src in (subject, local):
        for name, rx in INSTANCE_LEXICON:
            m = _search(rx, src)
            if not m:
                continue
            if re.search(r"-type", src[m.end():m.end() + 6]):
                continue
            if name == "central_difference" and problem != "linear_advection":
                continue
            return name
    return None


def find_family(subject, local, name, problem, field=""):
    if name:
        fam = INSTANCE_FAMILY[name]
        if fam == "BY_PROBLEM":
            fam = "linear_scheme" if problem == "linear_advection" else "conservative_scheme"
        return fam
    # rule 2.3: the first family (in the order of 4.1) whose mark is printed in the subject or the field
    subject_only = TIME_INTEGRATOR_FAMILIES + ("polynomial_limiter", "numerical_flux")
    for fam, rx in FAMILY_MARKS:
        if fam == "central_scheme" and problem == "linear_advection":
            continue
        if fam in subject_only:
            sources = (subject,)
        elif fam in ("limiter_modified_scheme", "cell_average_scheme", "dg"):
            sources = (subject, local)
        else:
            sources = (subject, local, strip_examples(field))
        for src in sources:
            if _search(rx, src):
                return fam
    return "general_scheme"


def limiter_base(local):
    if _search(r"finite volume|cell[- ]average", local):
        return "cell_average_scheme"
    if _search(r"\bDG\b|discontinuous Galerkin", local):
        return "dg"
    return "conservative_scheme"


def find_time(family, sentence, local, name, field="", subject=""):
    if family in TIME_INTEGRATOR_FAMILIES:
        for src in (sentence, local):
            if _search(r"\bimplicit\b", src):
                return "implicit"
            if _search(r"\bexplicit\b", src):
                return "explicit"
        return "unspecified"
    # sentence words first (formulas of results in the sentence are not updates)
    if _search(r"semi-?discrete|method of lines|\bd/dt\b", sentence):
        return "semi_discrete"
    if _search(r"\bimplicit\b", sentence):
        return "implicit"
    if _search(r"\bexplicit\b", sentence):
        return "explicit"
    # a reconstruction, interpolation, limiter or flux taken by itself fixes no time
    if family in ("polynomial_limiter", "numerical_flux") or _search(
            r"\b(?:reconstruction|reconstructed values|interpolation|limiter)\b", subject):
        return "unspecified"
    for src in (local, field):
        hits = []
        for t, rx in (("semi_discrete", TIME_SEMI), ("implicit", TIME_IMPLICIT), ("explicit", TIME_EXPLICIT)):
            m = _search(rx, src)
            if m:
                hits.append((m.start(), t))
        if hits:
            return sorted(hits)[0][1]
    if name in EXPLICIT_NAMES:
        return "explicit"
    if name in IMPLICIT_NAMES:
        return "implicit"
    return "unspecified"


def find_problem(sentence, field, family):
    for src in (sentence, field):
        for prob, rx in PROBLEM_RULES:
            if _search(rx, src):
                if prob == "BARE_CONS_LAW":
                    return "scalar_conservation_law", True
                return prob, False
    if family in TIME_INTEGRATOR_FAMILIES:
        return "ode", False
    return "unspecified", False


def find_dimension(sentence, field, problem):
    if problem == "ode":
        return "not_applicable"
    for src in (sentence, field):
        for dim, rx in DIMENSION_RULES:
            if _search(rx, src):
                return dim
    return "unspecified"


def parse_order(m):
    raw = m.group("o").lower()
    raw = raw.replace("−", "-")
    if raw.startswith("arbitrarily"):
        return "arbitrary"
    if raw == "high":
        return "high"
    w = re.sub(r"\s+", "", raw)
    if w in ORDER_WORDS:
        return ORDER_WORDS[w]
    w = re.sub(r"-?th$|st$|nd$|rd$", "", w)
    w = w.strip("()")
    if w.isdigit():
        return int(w)
    if re.fullmatch(r"[A-Za-z0-9_+\-*/()^.]+", w):
        return w
    return None


def order_bound(lead, chunk_before):
    lead = (lead or "").lower()
    context = (chunk_before[-25:] + " " + lead).lower()
    if "at least" in context:
        return "at_least", None
    if re.search(r"at most|no more than", context):
        return "at_most", None
    if re.search(r"\bonly\b|\bjust\b|drops|degenerates|reduces", context):
        return "at_most", "T1b"
    return "at_least", "T1"


def order_region(text):
    if _search(r"in smooth regions|away from (?:extrema|discontinuities)", text):
        return "smooth"
    if _search(r"(?:at|near) (?:critical points|extrema)", text):
        return "critical_points"
    if _search(r"(?:at|near) (?:discontinuities|shocks)", text):
        return "discontinuities"
    if _search(r"\buniformly\b|up to the shock|including extrema", text):
        return "everywhere"
    return "unspecified"


def order_in(text):
    if _search(r"in space and time", text):
        return "combined"
    if _search(r"in space\b|spatial(?:ly)?\b|in the spatial variables", text):
        return "space"
    if _search(r"in time\b|temporal(?:ly)?\b", text):
        return "time"
    return "unspecified"


def find_cues(pred, family):
    """Property cues in the predicate text: list of (start, end, property, extra)."""
    taken = []
    out = []

    def free(a, b):
        return all(b <= s or a >= e for s, e in taken)

    for prop, rx in PROPERTY_CUES:
        if prop == "ORDER":
            for m in ORDER_RE.finditer(pred):
                if not free(m.start(), m.end()):
                    continue
                what = (m.group("what") or "").lower()
                tail = pred[m.end():m.end() + 30].lower()
                if not what:
                    if re.match(r"\s*(?:of\s+)?accura", tail):
                        what = "accura"
                    elif re.match(r"\s*(?:of\s+)?convergence", tail):
                        what = "convergence"
                    else:
                        continue
                p = "convergence_rate" if what.startswith(("convergence", "rate")) else "order_of_accuracy"
                taken.append((m.start(), m.end()))
                out.append((m.start(), m.end(), p, m))
            for m in re.finditer(r"\b(?:rate of convergence|order of convergence|convergence rate)\b", pred, I):
                if free(m.start(), m.end()):
                    taken.append((m.start(), m.end()))
            continue
        for m in re.finditer(rx, pred, I):
            if not free(m.start(), m.end()):
                continue
            p = prop
            if prop == "ssp" and family not in TIME_INTEGRATOR_FAMILIES:
                continue
            if prop == "tvd" and family in TIME_INTEGRATOR_FAMILIES:
                p = "ssp"
            if prop == "maximum_principle" and "‖" in m.group(0) and _search(r"\bstabilit", pred):
                continue
            if prop == "stability" and family in TIME_INTEGRATOR_FAMILIES and _search(r"strong", m.group(0)):
                p = "ssp"
            taken.append((m.start(), m.end()))
            out.append((m.start(), m.end(), p, m))
    out.sort(key=lambda t: t[0])
    return out


def formula_relation(text):
    if _search(r"\bO\(|\bO\[", text):
        return "asymptotic"
    if re.search(r"[≤⩽≥⩾<>]", text):
        return "inequality"
    if re.search(r"∈|⊂|⊆", text):
        return "inclusion"
    if "=" in text:
        return "equality"
    return None


def tag_conditions(text):
    tags = set()
    spans = []
    for tag, rx in HYPOTHESIS_RULES:
        m = _search(rx, text)
        if m:
            tags.add(tag)
            spans.append(m.group(0))
    for tag, rx in PREMISE_RULES:
        if _search(rx, text):
            tags.add(tag)
    if "premise:ssp" in tags:
        tags.discard("cfl_bound")  # a restriction named inside the premise gets no tag (rule 3.4)
    return tags


def check_condition_segments(cond, sentence):
    """Every conjunct of a condition must carry a tag; otherwise the condition is unparsed."""
    cleaned = re.sub(IGNORABLE_CONDITION, " ", cond, flags=I)
    for seg in re.split(r",?\s+and that\s+|;\s*|,\s+and\s+(?=[A-Za-zQ]\S*\s+(?:is|satisf))", cleaned):
        seg = seg.strip(" ,.")
        if not seg or _search(r"\bis defined by\b", seg):
            continue
        if not tag_conditions(seg):
            raise Refuse("unparsed", "condition-untagged", _span(sentence, seg[:60].strip()))


COND_MARKERS = re.compile(
    r"\b(?:under|provided(?: that)?|as long as|if and only if|iff|if|when(?:ever)?|for(?! all n| any T)|assuming|on (?:a|the) "
    r"(?:rectangle|triangle))\b", I)
ELABORATION = re.compile(r"\s*(?:—|–(?!\s*and)|, i\.e\.,?|, that is,|, in the sense that|, namely|: (?=[^:]*[=≤⩽∈]))")


def split_pre_condition(main):
    pats = [
        r"^(?:\((?:i|ii|iii|iv)\)\s*)?(?:if|assume|assuming|suppose|let)\b(?P<cond>.*?)(?:,\s*then\b|\s+then\b)\s*(?P<main>.*)$",
        r"^under (?P<cond>.*?),\s*(?P<main>we have\b.*)$",
        r"^for (?P<subj>the scheme [^,]*?),\s*if\b(?P<cond>.*?),?\s*then\b\s*(?P<main>.*)$",
    ]
    for p in pats:
        m = re.match(p, main, I | re.S)
        if m:
            subj = m.groupdict().get("subj") or ""
            return m.group("cond"), (subj + " " + m.group("main")).strip()
    return "", main


VERB_RE = re.compile(r"\s(?:is|are|satisfies|satisfy|gives|has|have|holds?|enjoys?|converges?|keeps?|preserves?"
                     r"|can be|will)\b", I)


def split_subject(main):
    m0 = re.match(r"^(?:we have|the following ([\w\s∞-]*?)\s+holds\b)", main, I)
    if m0:
        return "", main
    m = VERB_RE.search(main)
    if not m:
        return "", main
    subj = main[:m.start()]
    if re.search(r"[=≤⩽∈→⇀]", subj) and not re.search(SCHEME_NOUN, subj, I):  # a formula, no subject noun
        return "", main
    return subj, main[m.start():]


def split_chunks(pred):
    parts = re.split(r"\((?:i|ii|iii|iv)\)\s*|,\s+and\s+(?:it\s+)?(?:is|are)\b\s*", pred)
    return [p for p in parts if p and p.strip(" ,.:;")]


def free_element(sentence, subject, field, family):
    if family in FREE_BY_FAMILY:
        return "family " + family
    for rx in FREE_ELEMENT_SENTENCE:
        m = _search(rx, sentence)
        if m:
            return m.group(0)
    for rx in FREE_ELEMENT_FIELD:
        m = _search(rx, field)
        if m:
            return m.group(0)
    return None


def order_symbol_free(sentence):
    """Rule 1.8: a letter printed for the order, degree, stages (as the order phrase or a parameter range)."""
    if re.search(r"\(\s*[a-z]\s*[+\-−]\s*\d\s*\)\s*-?\s*th|\b\d?[a-z]\s*-?th[- ]order|\b[a-z] th order|degree k\b", sentence):
        return "universal"
    if re.search(r"\bfor [a-z] = \d+,\s*\d+", sentence):
        return "listed"
    return "none"


def updates_printed(field):
    return bool(_search(r"\^\{?n\+1\}?\S{0,12}\s*=|d/dt|\bd\w+/dt\b", field))


def build_claims(item):
    sentence = item["sentence"].strip()
    field = scheme_text(item)

    # whole-sentence rules
    work = re.sub(r"\s*\[[A-Z][^\[\]]{15,}\]", "", sentence)  # bibliographic references are not read
    for p in ATTRIBUTIONS:
        work = re.sub(p, "", work, flags=I)
    for rule, reason, rx in WHOLE_RULES:
        m = _search(rx, work)
        if m:
            raise Refuse(reason, rule, _span(sentence, m.group(0)))

    context = bool(re.match(CONTEXT_MARKERS, work, I))
    work = re.sub(CONTEXT_MARKERS, "", work, flags=I)
    work = re.sub(r"^\((?:i|ii|iii|iv)\)\s*", "", work)

    pre_cond, main = split_pre_condition(work)
    subject, pred = split_subject(main)

    if _search(PLURAL_SCHEME_NOUN, subject):
        raise Refuse("class-of-schemes", "generic-plural-subject", _span(sentence, subject.strip()))
    if subject and _search(SCHEME_NOUN, subject) and not re.search(
            r"\b(?:the|this|its|it)\b|\(\d", subject, I) and not find_instance(subject, "", "linear_advection"):
        raise Refuse("class-of-schemes", "generic-bare-subject", _span(sentence, subject.strip()))
    if _search(r"\b(?:not|no|cannot|never|fails?|nor)\b", pred):
        m = _search(r"\b(?:not|no|cannot|never|fails?|nor)\b", pred)
        raise Refuse("unparsed", "negation", _span(sentence, m.group(0)))

    # subject resolution
    local = local_description(subject, field)
    problem, bare = find_problem(sentence, field, None)
    name = find_instance(subject, local, problem)
    family = find_family(subject, local, name, problem, field)
    # "(2.8)-(2.9) gives a ... limiter": the noun the property is predicated of
    mg = re.match(r"^\s*gives an? .*\b(limiter|scheme|flux)\b", pred, I)
    if mg:
        family = {"limiter": "polynomial_limiter", "flux": "numerical_flux"}.get(mg.group(1).lower(), family)
        name = None
    if family in TIME_INTEGRATOR_FAMILIES:
        problem, bare = find_problem(sentence, "", family)
        if problem == "unspecified":
            problem, bare = "ode", False
    dimension = find_dimension(sentence, field, problem)
    time = find_time(family, sentence, local, name, field, subject)
    params_q = order_symbol_free(sentence)

    free = free_element(sentence, subject, field, family)
    if params_q != "none" and not free:
        free = "free order letter in the sentence"
    if name and not free:
        scope, t3 = "instance", False
    elif free:
        scope, t3, name = "class", False, None
    elif updates_printed(field) or updates_printed(sentence):
        scope, t3, name = "instance", False, "unnamed"
    else:
        scope, t3, name = "class", True, None

    class_params = {"time": time, "problem": problem, "dimension": dimension}
    if family == "limiter_modified_scheme":
        class_params["base"] = limiter_base(local)
    mp = _search(r"\b(three|five|two|four|\d)[- ]point\b", subject)
    if mp:
        class_params["points"] = {"two": 2, "three": 3, "four": 4, "five": 5}.get(mp.group(1).lower(),
                                                                               mp.group(1))
        if isinstance(class_params["points"], str):
            class_params["points"] = int(class_params["points"])

    subject_premises = set()
    for tag, rx in SUBJECT_PREMISES:
        if _search(rx, subject):
            if tag == "premise:conservation" and family in FLUX_FORM_FAMILIES:
                continue
            subject_premises.add(tag)

    # pre-conditions
    pre_tags = set()
    if pre_cond:
        check_condition_segments(pre_cond, sentence)
        pre_tags = tag_conditions(pre_cond)

    # direction words
    iff = bool(_search(r"\bif and only if\b|\biff\b", pred))
    sub_iff = _search(r"if,?\s*(?:[–—-]\s*)?and\s*(?:[–—-]\s*)?for three-point schemes(?:\s*\(p\s*=\s*1\))?,?\s*"
                      r"(?:[–—-]\s*)?only if(?:\s*[–—-])?", pred)
    pred_main = pred
    if sub_iff:
        pred_main = pred[:sub_iff.start()] + " if " + pred[sub_iff.end():]

    claims, parts = [], []
    chunks = split_chunks(pred_main)
    chunk_infos = []
    for ch in chunks:
        e = ELABORATION.search(ch)
        core = ch[:e.start()] if e else ch
        elab = ch[e.start():] if e else ""
        cues = find_cues(core, family)
        cond_txt = ""
        if cues:
            # the condition starts at the first marker after the first property word; property words
            # inside the condition are premises, not predicates
            cm = COND_MARKERS.search(core, cues[0][1])
            if cm:
                cond_txt = core[cm.start():]
                cues = [c for c in cues if c[0] < cm.start()]
                core = core[:cm.start()] + " " + cond_txt
        chunk_infos.append((ch, core, elab, cues, cond_txt))

    any_cue = any(ci[3] for ci in chunk_infos)
    if not any_cue:
        # a displayed formula with no property word: stated_formula (rule 5.7)
        rel_txt = pred_main
        cm = COND_MARKERS.search(rel_txt)
        body = rel_txt[:cm.start()] if cm else rel_txt
        cond_txt = rel_txt[cm.start():] if cm else ""
        if re.search(r"satisf(?:y|ies) \(\d+\.\d+\)\s*$", body.strip()) or not re.search(r"[=≤⩽≥<∈]", body):
            raise Refuse("no-kind" if re.search(r"[=≤⩽≥<∈]", body) else "unparsed",
                         "no-property-word", _span(sentence, body.strip()[:80]))
        chunk_infos = [(rel_txt, body, "", [(0, 0, "stated_formula", None)], cond_txt)]

    # rule 1.9: a condition after the last predicate applies to all
    last_cond = chunk_infos[-1][4]
    multi = len(chunk_infos) > 1
    for idx, (ch, core, elab, cues, cond_txt) in enumerate(chunk_infos):
        conds = cond_txt
        if multi and idx < len(chunk_infos) - 1 and not cond_txt:
            conds = last_cond if not any(ci[4] for ci in chunk_infos[:-1]) else ""
        if conds:
            check_condition_segments(conds, sentence)
        tags = set(pre_tags) | tag_conditions(conds) | subject_premises
        if _search(r"sufficiently smooth solutions|for smooth solutions", elab):
            tags.add("smooth_solution")
        if _search(r"\bconditionally\b", core):
            tags.add("cfl_some")
        seen_props = set()
        for (_, _, prop, m) in cues:
            if prop in seen_props and prop not in ("order_of_accuracy", "convergence_rate"):
                continue
            seen_props.add(prop)
            pparams = {}
            ties = []
            polarity = "positive"
            quote = core.strip()
            cue_text = m.group(0) if m is not None else quote
            if prop in ORDER_PROPERTIES:
                order = parse_order(m)
                if order is None:
                    raise Refuse("unparsed", "order-unparsed", _span(sentence, m.group(0)))
                if order == "high":
                    parts.append(("out-of-scope", "N5-high-order-only", _span(sentence, m.group(0))))
                    continue
                bound, tie = order_bound(m.group("lead"), core[:m.start()])
                if order == "arbitrary":
                    bound, tie = "at_least", None
                pparams = {"order": order, "bound": bound, "in": order_in(core),
                           "norm": "unspecified", "region": order_region(core + " " + conds)}
                if tie:
                    ties.append(tie)
            elif prop == "stability":
                senses = [s for s, rx in STABILITY_SENSES if _search(rx, core)] or ["unspecified"]
                for s in senses[:-1]:
                    claims.append((cue_text, prop, {"sense": s}, tags, ties, polarity, quote))
                pparams = {"sense": senses[-1]}
                if _search(r"energy grows", core):
                    polarity = "negative"
            elif prop == "maximum_principle":
                full = core + " " + elab
                if _search(r"\bmin\S*\s*\(U\^n_\{j", full):
                    b = "stencil"
                elif _search(r"\[m,\s*M\]|min_i U\^0|‖U\^n‖|\b[a-z] < u", full):
                    b = "global"
                else:
                    b = "unspecified"
                pparams = {"bounds": b}
            elif prop == "convergence":
                if _search(r"entropy solution", core):
                    lim = "entropy_solution"
                elif _search(r"weak solution", core):
                    lim = "weak_solution"
                elif _search(r"exact solution", core):
                    lim = "exact_solution"
                else:
                    lim = "unspecified"
                pparams = {"limit": lim}
            elif prop == "stated_formula":
                rel = formula_relation(core)
                if rel is None:
                    raise Refuse("unparsed", "formula-unparsed", _span(sentence, core.strip()[:80]))
                pparams = {"relation": rel}
            elif prop == "ssp_coefficient":
                raise Refuse("unparsed", "ssp-coefficient", _span(sentence, m.group(0)))
            claims.append((cue_text, prop, pparams, tags, ties, polarity, quote))

    out = []
    for (cue_text, prop, pparams, tags, ties, polarity, quote) in claims:
        kinds_key = prop if prop != "stated_formula" else "stated_formula/" + pparams["relation"]
        kinds = PROPERTY_TO_KINDS.get(kinds_key)
        if not kinds:
            parts.append(("no-kind", "property-without-kind:" + prop, _span(sentence, cue_text.strip()[:80])))
            continue
        variants = [(dict(class_params), "sufficient-or-none", False)]
        if sub_iff:
            cp3 = dict(class_params)
            cp3["points"] = 3
            variants = [(dict(class_params), "sufficient", False), (cp3, "equivalent", True)]
        for cp, dirmode, _ in variants:
            out.append(make_claim(scope, family, name, cp, prop, pparams, set(tags), ties, polarity,
                                  dirmode if dirmode != "sufficient-or-none" else ("equivalent" if iff else None),
                                  context, params_q, t3, bare, quote, kinds))
    return out, parts


def make_claim(scope, family, name, cp, prop, pparams, tags, ties, polarity, direction, context, params_q,
               t3, bare, quote, kinds):
    tags = set(tags)
    unconditional = "unconditional" in tags
    tags.discard("unconditional")
    if context:
        tags.add("context_hypotheses")
    # CFL quantifier (rule 1.3, 1.4)
    if "cfl_bound" in tags:
        cfl = "universal_range"
        tags.discard("cfl_some")
    elif "cfl_some" in tags:
        cfl = "existential_bound"
    elif unconditional:
        cfl = "unconditional"
    else:
        no_cfl = cp["time"] == "semi_discrete" or family in NO_CFL_FAMILIES or prop in NO_CFL_PROPERTIES
        cfl = "not_applicable" if no_cfl else "unstated"
    if params_q == "listed":
        tags.add("parameter_range")
    # rule 3.3 flags
    tags = {t for t in tags if not t.startswith("unstated:")}
    if "context_hypotheses" not in tags:
        if cfl == "unstated":
            tags.add("unstated:cfl")
        if prop in ORDER_PROPERTIES and "smooth_solution" not in tags:
            tags.add("unstated:smoothness")
        if prop in LIMIT_PROPERTIES:
            if "premise:consistency" not in tags:
                tags.add("unstated:consistency")
            if "premise:conservation" not in tags and family not in FLUX_FORM_FAMILIES:
                tags.add("unstated:conservation_form")
    hyps = sorted(tags)
    stated = [t for t in hyps if not t.startswith("unstated:")]
    if direction is None:
        direction = "sufficient" if stated else "none"
    # data quantifier (rule 1.6)
    if "smooth_solution" in tags or "data_condition" in tags:
        data = "restricted"
    elif prop in NO_DATA_PROPERTIES:
        data = "not_applicable"
    else:
        data = "universal"
    alt = [{"tie": t} for t in sorted(set(ties))]
    if cfl == "existential_bound" and "T2" not in ties and _search(r"\bconditionally\b", quote):
        alt.append({"tie": "T2"})
    if t3 and scope == "class":
        alt.append({"tie": "T3"})
    if bare:
        alt.append(dict(BARE_CONS_LAW_TIE, changes=dict(BARE_CONS_LAW_TIE["changes"])))
    alt = sorted(alt, key=lambda x: x["tie"])
    claim = {
        "scope": scope, "class_family": family, "instance_name": name if scope == "instance" else None,
        "class_params": cp, "property": prop, "property_params": pparams,
        "quantifier": {"scheme": "single" if scope == "instance" else "universal", "cfl": cfl,
                       "params": params_q, "data": data},
        "polarity": polarity, "direction": direction, "hypotheses": hyps, "alternative": alt,
        "sub_checks": [], "quote": quote[:300],
        "note": "candidate claim kinds (registry): " + ", ".join(kinds),
    }
    return claim


# =====================================================================================================
# DRIVER
# =====================================================================================================

def _validator():
    here = Path(__file__).resolve().parent
    for p in (here, here / "benchmark", Path.cwd(), Path.cwd() / "benchmark"):
        if (p / "reading_schema.py").exists():
            sys.path.insert(0, str(p))
            break
    try:
        import reading_schema  # noqa: WPS433
        return reading_schema
    except Exception:  # validator unavailable: claims are still built by the same rules
        return None


def translate(items):
    schema = _validator()
    readings, refusals = [], []
    for item in items:
        iid, sentence = item["id"], item["sentence"]
        try:
            claims, parts = build_claims(item)
        except Exception as exc:  # noqa: BLE001 - any engine failure is a refusal, never a guess
            r = exc if isinstance(exc, Refuse) else Refuse("unparsed", "engine-error:" + type(exc).__name__,
                                                            sentence)
            claims, parts = [], []
            refusals.append({"id": iid, "scope": "whole", "reason": r.reason, "rule": r.rule, "span": r.span})
            readings.append({"id": iid, "reason": "not-checkable",
                             "note": f"refused whole ({r.reason}, rule {r.rule}): {r.span[:120]}"})
            continue
        kept = []
        for c in claims:
            errs = schema.validate_claim(c) if schema else []
            if errs:
                parts.append(("unparsed", "schema-invalid", _span(sentence, c.get("quote", "")[:80])))
            else:
                kept.append(c)
        if not kept:
            reason, rule, span = parts[0] if parts else ("no-kind", "no-claim", sentence)
            refusals.append({"id": iid, "scope": "whole", "reason": reason, "rule": rule, "span": span})
            readings.append({"id": iid, "reason": "not-checkable",
                             "note": f"refused whole ({reason}, rule {rule}): {span[:120]}"})
            continue
        for reason, rule, span in parts:
            refusals.append({"id": iid, "scope": "part", "reason": reason, "rule": rule, "span": span})
        note = "rule-based reading"
        if parts:
            note += "; dropped: " + "; ".join(f"{r} ({ru})" for r, ru, _ in parts)
        readings.append({"id": iid, "claims": kept, "note": note})
    out = {"policy_sha256": POLICY_SHA256, "reader": READER, "items": readings}
    if schema:
        errs = schema.validate_file(out, [it["id"] for it in items])
        if errs:
            raise SystemExit("internal error, readings invalid: " + "; ".join(errs[:5]))
    return out, refusals


def main(argv):
    if len(argv) != 3:
        print("usage: python3 translator.py <sentences.json> <out_readings.json> <out_refusals.json>")
        return 2
    items = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    readings, refusals = translate(items)
    Path(argv[1]).write_text(json.dumps(readings, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    Path(argv[2]).write_text(json.dumps(refusals, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    n_claims = sum(len(it.get("claims", [])) for it in readings["items"])
    print(f"{len(items)} items, {n_claims} claims, {len(refusals)} refusals")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
