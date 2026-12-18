# Independent implementation prompts

Both runs were given only the projected input file and the instructions below. They did not receive historical outcomes. The authors supplied the mathematical reduction. A private naming restriction has been redacted in each prompt. Hashes refer to the original prompts before redaction.

## tvd_encoder.py

Model gpt-6.3-astra, effort medium, codex-cli 0.177.3

Original prompt SHA-256 `7b5f183fce82281e95036f85ae1406765a5851a8fd5144be72ad460ba5cf6550`

Output SHA-256 `7e4e855bd2ea2b45c68a0caa076cb43b5dea4e86febab2756ecd9a8e465a3c4d`

```text
You are working alone on one task. Everything you need is in your working folder, /work; nothing outside it is
available to you, and you don't need it. Don't go looking for other files, earlier work, or anything on the web.

Files you were given (copies, in /work):
- /work/sclit-tvd-input.json

## Task: Independently encode all-grid TVD for linear stencil inputs

Write one standalone auditable Python 3.12 standard-library file tvd_encoder.py that independently translates the supplied 38 original mathematical inputs to equivalent all-grid TVD violation queries in portable SMT-LIB 2 QF_LRA for the linear affine-in-step fragment. Only input formulas are supplied. No other implementation, web, result data, subworkers or external packages. [Private naming restriction omitted.] Never publish, use network, seek secrets or edit inputs. Work only with scratch copies and the single output. Do not solve the benchmark, compute oracle verdicts or tune on outcomes. Test structure and synthetic examples. Output will be reviewed before any use.

Semantics. Each record specifies exact rational params, physical flux a*u with a nonzero, a quoted closed interval [lo,hi] on signed nu=a*lam (no blanket lam>0), and either a direct update in um1,u0,up1 or numerical flux F(uL,uR) giving u0-lam*(F(u0,up1)-F(um1,u0)). All cells share one lam. Every denominator depending on lam excludes its original zeros even after cancellation. Require nonempty domain. Independently parse original syntax (+,-,*,/, parentheses, integer powers ^, abs, max, min, sqrt; exact rational constants). Avoid eval, floating point, external symbolic engines, formula string lookup, IDs for logic or assumed conservation. Check physical linearity, homogeneity, constant coefficients across cells and state-independent domains before using the theorem. Track exact rational Laurent polynomials including denominators of the original trees. Refuse unsupported expressions, unknown names, state-dependent division, unproved roots, unsupported dimensions or non-affine final coefficients explicitly, never silently approximate. Recognize the two wide nonlinear limiter expressions as unsupported for this reduction. Explain restrictions.

For translation-invariant 3-point linear updates, at each admissible lam, all finite periodic grids are TVD exactly when sum of absolute weights <=1. Triangle inequality proves sufficiency; two opposite jumps separated by three in periodic 000111 give equality. This needs no sum-one premise. Explain this reduction and its precise boundary in the module docstring. Emit one existential counterexample query for an admissible lam with sum |weights|>1 using ite or all eight signed sums, explicit exact domains, no division by variables in the emitted query, syntax compatible with Z3 and cvc5. No solver invocation. Emit deterministic JSON via python3 tvd_encoder.py INPUT.json to stdout as a list keyed by id, including per-row supported/unsupported status, reason if refused, exact domain and coefficients with ordering stated, whether the coefficients sum identically to one, and SMT-LIB text for supported rows. Supply a --self-test using synthetic controls including zero excluded, negative speed, unsupported cases, no solving of benchmark queries. Keep code small and readable. Report assumptions and test commands. No claims of novelty or formal verification.


## Output
Write your result to /work/tvd_encoder.py. That file is the only thing that is kept and read afterwards. If you can't
finish, still write it, saying what you did and what is missing.

When you're done, reply with two or three sentences on what you produced.
```

## tvd_check.py

Model gpt-6.3-astra, effort medium, codex-cli 0.177.3

Original prompt SHA-256 `924e2ce77d901ab1a420ee634e5489cf76063965d7c859706a978989b4ec537c`

Output SHA-256 `e113b7284d3128b4bd1a10c9a4d3be95677205835b55ff41a3439301d6e45106`

```text
You are working alone on one task. Everything you need is in your working folder, /work; nothing outside it is
available to you, and you don't need it. Don't go looking for other files, earlier work, or anything on the web.

Files you were given (copies, in /work):
- /work/sclit-tvd-input.json

## Task: Check TVD evidence by independent degree bounds and direct periodic replay

Develop an independent exact checker in one Python 3.12 standard library file tvd_check.py for the supplied 38 mathematical inputs. This is preparatory work. No solver, no checking benchmark conclusions, no computing expected answers, no network, no subworkers. Only inspect the input syntax and metadata. Run synthetic tests via python3 tvd_check.py --self-test. No modifications to inputs. [Private naming restriction omitted.] No public posting, no secrets.

Your file will check an independent implementation's proposed three-point affine coefficients and witness steps. You do not have its source or data. Use a different construction. Parse the original expression using a tightly restricted Python ast after replacing ^ with **, no eval or exec. Support the exact integer and rational syntax, abs/min/max and rational sqrt needed here. Verify a*u physical flux with nonzero rational a, signed nu=a*lam on the quoted closed interval (no lam>0), original lam denominator exclusions including before cancellation, nonempty domain and fixed rational parameters. Refuse unsupported grammar or unbound inputs. No case IDs or oracle tables for logic. For a direct update states are um1,u0,up1. Numerical flux uses uL,uR, with uLL one more left for the limiter. Use u0-lam*(F(u0,up1)-F(um1,u0)) and the wide analog. All indices periodic. No assumptions on conservation.

For linear rows use a structural degree bound and exact interpolation/evaluation in a basis independent of symbolic expansion. Prove homogeneity and state-linearity, only expected three-point support and a bound on lam degree AFTER the update, including any exact cancellation of 1/lam at a flux face by the outer lam multiplier. Justify sample points and identity for the full domain. Specialize to the corpus grammar where convenient, refuse unproved cases. No fitting on unbounded degree. Confirm the actual domain, ordered coefficients and sum-one flag supplied by the caller exactly. Independently evaluate the ORIGINAL AST at a SAT rational step on periodic 000111, check all denominators and strict TV increase. For UNSAT certify both closure endpoints by convexity of sum of absolute affine weights and explain why this gives an all-grid result. For wide minmod cases only, separately evaluate original flux on periodic 01 at the upper endpoint, including modular repeats, minmod(x,y) gives common sign times min(abs(x),abs(y)) for same nonzero signs, else 0. Return unresolved if no increase.

API: check(row, proposed, verdict, lam=None) where row is an input object. proposed is dict with stencil_order ["um1","u0","up1"], coefficient_order ["constant","lam"], coefficients three pairs of exact rational strings, sum_identically_one bool, domain dict with nu_closed, lam_closed sorted endpoint pairs, a and excluded_lam sorted list (all numbers strings). Ignore extra metadata. verdict 'sat' (lam rational string required), 'unsat' (no lam), or 'limiter' (no lam, proposed None). Return JSON-ready exact evidence including steps, before/after TV and outputs or endpoint values as applicable and an explicit status. Raise ValueError or explicit refusal on mismatch or unsupported data. Never treat incomplete evidence as checked. Document API and limitations. No need to check SMT-LIB. Include synthetic negative controls for swapped coefficients, domain loss, false bounds, invalid steps, higher degree or nonlinearity, and tests for negative speed, nonconservative and limiter wrapping. Keep small and auditable. No real data verdicts before the harness is frozen.


## Output
Write your result to /work/tvd_check.py. That file is the only thing that is kept and read afterwards. If you can't
finish, still write it, saying what you did and what is missing.

When you're done, reply with two or three sentences on what you produced.
```
