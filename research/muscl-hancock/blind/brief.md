# Derive the exact step limit of a second-order scheme, for two fluxes

Your one input file, `scheme.py`, implements the definitions below. If they disagree, the text decides; say so. Write one file,
`answer.json`.

## Setting
The equation is u_t + (u^2/2)_x = 0. Real arithmetic. Parameters: theta in [1, 2] and lam = dt/dx > 0.

For a cell with value w_i put a = w_i - w_{i-1} and b = w_{i+1} - w_i.
- h_i = 0 if a b <= 0. Otherwise h_i has the common sign of a and b, and |h_i| = (1/2) min(theta |a|, theta |b|, |a + b|/2).
- R_i = w_i + h_i (1 - lam w_i),   L_i = w_i - h_i (1 + lam w_i).
- w_i' = w_i - lam (F(R_i, L_{i+1}) - F(R_{i-1}, L_i)).

Two fluxes F(a, b):
- Flux A: F = (a^2 + b^2)/4 - max(|a|, |b|) (b - a)/2.
- Flux B: F = (1/2) max(max(a, 0)^2, min(b, 0)^2).

The value w_i' depends on the five values w_{i-2}, ..., w_{i+2}. Call lam **safe** for theta if, for all real data with
|w| <= 1, w_i' lies between the smallest and the largest of these five values.

## Questions, for each flux separately
1. For every theta in [1, 2], which lam > 0 are safe? Give the exact answer as a function of theta, and say whether the end point
   itself is safe. If no lam > 0 is safe for some theta, say so.
2. Show that the answer cannot be raised: give explicit data that fail just above it.
3. Prove both directions for all theta, covering every case. If you cannot prove a direction, label it "numerical" and say what is
   missing.

Nobody is giving you an expected value. You may use Python for exploration. A failure may be very small, so confirm failing data in
exact rational arithmetic, and don't conclude that a lam is safe because a search in floating point found nothing. Do not present
a numerical finding as proved.

Keep each command under 10 minutes and use at most 2 processes. You have 2 hours 30 minutes in total; the session is cut off soon after.
Write a first `answer.json` within 30 minutes, with null or "numerical" where you have nothing better, and update it whenever you
learn something. It must always be valid JSON.

## Output: `answer.json`
{"flux_A": {
   "limit": "the exact answer as a function of theta, with every symbol defined",
   "end_point_safe": true/false/null,
   "values": {"1": x, "1.1": x, "1.25": x, "1.4": x, "1.5": x, "1.6": x, "1.75": x, "1.9": x, "2": x},
   "failing": [{"theta": "p/q", "lam": "p/q", "data": ["p/q", "p/q", "p/q", "p/q", "p/q"]}, ...],
   "status_safe_below": "proved|numerical",
   "status_fails_above": "proved|numerical",
   "proof": "..."},
 "flux_B": {same fields},
 "checks_run": "...",
 "weakest_step": "..."}

- `proof`: numbered steps, one case per paragraph (use \n\n between paragraphs), every symbol defined before it is used, and a list at
  the start of all the cases and why they cover everything.
- `values`: the limit at these nine theta as decimals, correct to 9 decimal places. Write 0 where no lam > 0 is safe.
- `failing`: one entry for each of the nine theta, with exact rationals, |data| <= 1 and lam at most 0.01 above your limit.
