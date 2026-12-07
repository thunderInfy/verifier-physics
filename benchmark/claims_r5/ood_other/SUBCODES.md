# Sub-codes for round-5 OUT OF DOMAIN claims with reason code `other`

Report-side analysis only. It changes no verdict, prediction, threshold or pinned file. The population is the
`no_adapter` list of benchmark/adapters_r5/QUEUE.json (STAGE B QUEUE entry, sha256 22165813...): 41 claims whose
first 15.A5 reason code is `other`, and 8 more that carry `other` after another first code. `other` comes from
benchmark/claims_r5/domain.py `classify`: the resolved claim's method_class is `other`, either because the writer(s)
wrote `other` or because the two writers disagreed on method_class (resolve.py METHOD_CLASS_DISAGREE).

We read every claim (function string, scheme, order, method_class, the quoted doc lines of both writers) before
fixing this set. Each claim gets exactly one sub-code: the main reason the claim, as written, is not an explicit
Runge-Kutta claim the verifier could run.

| sub-code | definition |
|---|---|
| `multirate` | A multirate / multiple-time-stepping method (multirate infinitesimal step, Wicker-Skamarock split-explicit RK): the right-hand side is split into fast and slow parts integrated on different step sizes, so there is no single Butcher tableau acting on one f(t, u). |
| `euler_labelled_other` | The quoted scheme is forward (explicit) Euler, the one-stage explicit RK, but method_class was written `other`; with `explicit_rk` it would have been a candidate for the domain. A labelling choice, not a structural reason. |
| `implicit_labelled_other` | The quoted scheme is implicit or has an implicit stage (DIRK / ESDIRK tableau, Crank-Nicolson or another theta > 0 member of the theta method), but method_class was written `other` (or disputed), so the `implicit` reason code did not fire. Out of domain either way. |
| `relaxation_rk` | A relaxation Runge-Kutta method: an explicit RK step whose update is rescaled by a relaxation parameter found by a scalar nonlinear solve each step; a base tableau exists but the step map is not the tableau's. |
| `needs_problem_structure` | The time update is not a one-step method for a black-box first-order ODE u' = f(t, u): it uses the second-order form u'' = M^-1 F (central difference), a pressure projection, spatial derivatives of the PDE (ADER / Cauchy-Kovalewski or MUSCL-Hancock-type predictor-corrector), or time periodicity (time-spectral). |
| `no_scheme_stated` | The claim names a function, class or term but the quoted lines state no particular time-stepping scheme (an undocumented class, a usage example, a generic "explicit solver" or "Runge-Kutta" line): too vague to formalise as a tableau claim. |
