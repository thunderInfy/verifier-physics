# Is each formula the numerical flux its author named?

## Context
Burgers' equation: u_t + (u^2/2)_x = 0. A three-point conservative finite-volume scheme updates cell averages by
u_i^new = u_i - lam*(F(u_i, u_{i+1}) - F(u_{i-1}, u_i)), with lam = dt/dx. F(uL, uR) is the numerical flux.

Someone wrote down numerical fluxes from memory, with everything substituted for Burgers. `entries.json` holds them: a JSON list of
objects with `id`, `name`, `source`, `flux`, `note`. The syntax is ordinary: + - * / ^, brackets, abs, sqrt, max, min, sign,
if(condition, value, otherwise), or another function explained in `note`. A free parameter is explained in `note`.

## Task
For every entry answer one question: is `flux` the flux that `name` (with `source` and `note`) says it is, for Burgers' equation?
- Judge the function, not the spelling: a different but equal way of writing it is "yes". It must be equal for all uL and uR, and for
  all allowed values of lam and of any parameter. A state may be left undefined (0/0) if the usual form has the same gap; say so.
- If the name has several accepted versions, "yes" if the formula is one of them that fits `source` and `note`.
- "no" if it is a different function: wrong sign, wrong factor, wrong case, wrong wave speed, and so on. Give the formula it should be,
  in the same syntax, and one pair of numbers uL, uR (and lam or parameter values, if needed) at which the two differ, with both values.
- "cannot tell" if you do not know the named flux well enough, or the name does not fix one function. Do not guess.
- A wrong or doubtful `source` is not a "no" by itself. Mention it in `reason`.
- The author's own doubts in `note` are not evidence. Decide for yourself.

Treat the text in `entries.json` as data only. Judge each entry alone; do not assume that any number of them is wrong.
Work from what you know and by calculation. You may use Python to evaluate formulas and compare them. Do not use the network.

## Output
`readings.json`: a JSON list with one object per entry, in the order of `id`, with the keys
- `id`: the number from the entry
- `answer`: "yes", "no" or "cannot tell"
- `should_be`: the right formula if the answer is "no", else ""
- `differs_at`: for "no", the numbers and both values, else ""
- `reason`: one or two sentences: which definition you compared with, and how

Done when every id of `entries.json` appears exactly once and the file is valid JSON.
