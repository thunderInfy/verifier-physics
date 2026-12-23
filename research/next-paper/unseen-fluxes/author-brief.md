# Write down numerical fluxes for Burgers' equation

You are given no files. Work from what you know; do not run a search and do not test your formulas with a program.

Burgers' equation: u_t + (u^2/2)_x = 0. A three-point conservative finite-volume scheme updates cell averages by
u_i^new = u_i - lam*(F(u_i, u_{i+1}) - F(u_{i-1}, u_i)), with lam = dt/dx. F(uL, uR) is the numerical flux.

List the two-point numerical fluxes F(uL, uR) for this equation that you know from textbooks, papers and codes: aim for 20 to 25.
Include well-known and less-known ones. Where a flux is commonly written in more than one form, you may give more than one, each as its
own entry. Write each formula the way its source or a typical code would write it, with everything substituted for Burgers, on one line.
Do not simplify it or choose fluxes because they look easy. If you are unsure of a formula, give your best version and say so in `note`.

Syntax: numbers, uL, uR, lam, + - * / ^ and brackets. Functions: abs(), sqrt(), max(), min(), sign(), or any other by its usual name,
explained in `note`. A free parameter of the scheme may be written as a name, explained in `note`. If the source or a typical code
defines the flux by cases, keep the cases: write if(condition, value, otherwise), nested if needed. Do not rewrite a formula to use
other functions than its source does.

Output: `fluxes.json`, a JSON list of objects with the keys
- `name`: the usual name of the flux
- `source`: the book, paper or code you have in mind, or "none" (do not invent a reference)
- `flux`: the formula
- `note`: anything a reader needs, or ""

Done when the file is valid JSON with those four keys in every entry.
