# Independent case checker

A fresh session received only the projected mathematical inputs and the prompt below. It had no access to the archive labels, witnesses, historical checker implementation or network. The case selection was retrospective. The audit flagged the literal operator tag `/lam` in a file-writing command. Inspection confirmed this was a string used for division by the step size.

Model gpt-6.3-astra, reasoning effort medium, codex-cli 0.177.3.

| Item | SHA-256 |
|---|---|
| Original prompt before redacting a private naming restriction | `85ec294a841b2742e3cbc70e254fe3dbbacc8d6ef4c4565237051552484a0d00` |
| nontvd-input.json | `24356a51fcefe58ead56db9850c72a33f5070608b91976e4d440496f9dc0cf22` |
| check_cases.py | `5c2f68d233fc1381d2f092cb7caea087e0770982115f55cc85f080a412093782` |

```text
You are working alone on one task. Everything you need is in your working folder, /work; nothing outside it is
available to you, and you don't need it. Don't go looking for other files, earlier work, or anything on the web.

Files you were given (copies, in /work):
- /work/nontvd-input.json

## Task: Independently verify positivity and entropy claims from original input formulas

Independently decide the 20 mathematical input specifications in nontvd-input.json, providing auditable exact evidence from the original syntax. Produce a single concise self-contained Python 3.12 standard-library file check_cases.py with documented proofs and limitations. No external packages, network, other agents, or files other than the input and local scratch. Do not seek expected results. [Private naming restriction omitted.] No public posting.

Semantics. Parameters are fixed rationals. Interpret ^ as integer exponent, sqrt as nonnegative real root, divisions on their original domains before cancellation. Real variables. Do not use eval, floats or ID-based logic. Treat every ID only as an opaque key. Unsupported input or unsettled evidence returns open with reason. You may restrict an explicitly documented grammar to the input families.

positive_cfl [lo,hi] is the following statement. The physical flux f(u)=a*u and for every step lam with lo <= nu=a*lam <= hi at which the flux is defined, and all nonnegative real um1,u0,up1, the value u0-lam*(F(u0,up1)-F(um1,u0)) is nonnegative. Here F is numerical_flux. Respect the original lam exclusions. Check nonempty step domain.

entropy_stability is an interface question. First verify the pair independently for all real w: eta''(w)>=0 and q'(w)=eta'(w)*f'(w). If invalid, classify as invalid_pair and identify which requirement fails, including an exact w and evaluated quantities. No claim of an entropy counterexample for such input. Distinguish the entropy flux field q from any same-named parameter in the numerical flux. With valid pair, v=eta', psi=v*f-q. For all lam>0, L=uL and R=uR real, require psi(R)-psi(L) - (v(R)-v(L))*F(L,R) >= 0. Where cfl=c exists require lam*abs(L)<=c and lam*abs(R)<=c, even if F does not use lam. Include zero, diagonal and both signs/orderings. No assumption of a strictly positive Hessian or fully discrete assertion.

Every negative decision needs an explicit rational witness computed and checked against the original formula including all hypotheses. Every positive decision needs an exact analytic derivation valid for the whole domain with arithmetic checks connecting to the actual formula. Neither grids nor tolerance estimates can establish the universal claim. Clearly distinguish the written argument from what the code checks. No priority or formal proof claims. Invoke via python3 -B -S check_cases.py nontvd-input.json for deterministic JSON records in original order with id, status (holds, fails, invalid_pair, open), exact evidence and reason as applicable. Include --self-test for synthetic perturbations and renaming. Report commands and any limitations.


## Output
Write your result to /work/check_cases.py. That file is the only thing that is kept and read afterwards. If you can't
finish, still write it, saying what you did and what is missing.

When you're done, reply with two or three sentences on what you produced.
```
