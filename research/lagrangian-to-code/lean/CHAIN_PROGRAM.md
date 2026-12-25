# The program of the chain for every n, and what a rounded run of it says

This is the interface between two pieces of work. This one has the program and splits a rounded run into small rounded
evaluations. The next one bounds the errors of the small evaluations and adds them up. **There is no error bound here.**

Status: proved in `ChainProgram.lean`, without `sorry`. `check_chain_program.py` compiles it and lists the axioms.

## The program

`chainProg n D J`, for `n` particles, `n + 1` springs and `J` rounds of the iteration. `D : Expr` is the slope of the spring
energy. It reads variable 0 (the stretch at the start) and variable 6 (the stretch at the end).

    for b:  r_b = q_b - q_(b-1)          r_0 = q_0 and r_n = -q_(n-1), no rounding
    for i:  m_i = p_i
    J times:
        for i:  y_i = q_i + h*m_i
        for b:  s_b = y_b - y_(b-1)      ends as for r
        for b:  D_b = D with variable 0 := r_b, variable 6 := s_b
        for i:  m_i = p_i - (0.5*h)*(D_i - D_(i+1))
    for i:  q_i = q_i + h*m_i
    for i:  p_i = 2*m_i - p_i

Variables: `q_i = i`, `p_i = n + i`, `h = 2 n`, `m_i = 2 n + 1 + i`, `y_i = 3 n + 1 + i`, `r_b = 4 n + 1 + b`,
`s_b = 5 n + 2 + b`, `D_b = 6 n + 3 + b`, with `i < n` and `b ≤ n`.

## The small evaluations

Each reads a few fixed variables, whatever `n`, `i` and `b` are. All other variables are 0.

| name | expression | environment |
|---|---|---|
| slope | `D` | `springEnv r_b s_b`: 0 is `r_b`, 6 is `s_b` |
| place | `yE = q + h*m` | `placeEnv q_i h m_i`: 0 is `q_i`, 2 is `h`, 5 is `m_i` |
| middle momentum | `midE = mE (var 7 - var 8) = p - (0.5*h)*(d - d')` | `midEnv p_i h D_i D_(i+1)`: 1 is `p_i`, 2 is `h`, 7 is `D_i`, 8 is `D_(i+1)` |
| last momentum | `endE = 2*m - p` | `endEnv p_i m_i`: 1 is `p_i`, 5 is `m_i` |

`yE` and `mE` are the ones of `StepBoundIterate.lean`.

```lean
structure Stretch (n : ℕ) (x r : ℕ → ℝ) (t : ℕ → List Check) : Prop where
  left : r 0 = x 0 ∧ t 0 = []
  right : r n = -x (n - 1) ∧ t n = []
  inner : ∀ b, 0 < b → b < n → IsNearest (x b - x (b - 1)) (r b) ∧ t b = [.fits (x b - x (b - 1))]

structure RoundData where          -- what one round calculates before the next m, and the conditions of its evaluations
  y : ℕ → ℝ
  s : ℕ → ℝ
  d : ℕ → ℝ
  ty : ℕ → List Check
  ts : ℕ → List Check
  td : ℕ → List Check
  tm : ℕ → List Check

def RoundData.Ok (n : ℕ) (v : RoundData) : Prop :=
  (∀ i < n, AllOk (v.ty i)) ∧ (∀ b ≤ n, AllOk (v.ts b)) ∧ (∀ b ≤ n, AllOk (v.td b)) ∧ ∀ i < n, AllOk (v.tm i)

structure Round (n : ℕ) (D : Expr) (h : ℝ) (q p r m m' : ℕ → ℝ) (v : RoundData) : Prop where
  y : ∀ i < n, REval (placeEnv (q i) h (m i)) yE (v.y i) (v.ty i)
  s : Stretch n v.y v.s v.ts
  d : ∀ b ≤ n, REval (springEnv (r b) (v.s b)) D (v.d b) (v.td b)
  m : ∀ i < n, REval (midEnv (p i) h (v.d i) (v.d (i + 1))) midE (m' i) (v.tm i)

structure Step (n : ℕ) (D : Expr) (J : ℕ) (h : ℝ) (q p q' p' r : ℕ → ℝ) (m : ℕ → ℕ → ℝ) (v : ℕ → RoundData)
    (tr tq tp : ℕ → List Check) : Prop where
  stretch : Stretch n q r tr
  start : ∀ i < n, m 0 i = p i
  round : ∀ j < J, Round n D h q p r (m j) (m (j + 1)) (v j)
  q' : ∀ i < n, REval (placeEnv (q i) h (m J i)) yE (q' i) (tq i)
  p' : ∀ i < n, REval (endEnv (p i) (m J i)) endE (p' i) (tp i)
```

`Round` is the relation for an induction over `j`. The `q` and `p` in the fields `q'` and `p'` are the values before the step.

## The statements

(a) and (b):

```lean
theorem chain_split {n : ℕ} {D : Expr} {J : ℕ} (hn : 1 ≤ n) (hD : ReadsSpring D) {env env' : ℕ → ℝ} {t : List Check}
    (run : RExec (chainProg n D J) env env' t) :
    ∃ (r : ℕ → ℝ) (m : ℕ → ℕ → ℝ) (v : ℕ → RoundData) (tr tq tp : ℕ → List Check),
      Step n D J (env (2 * n)) (fun i => env i) (fun i => env (n + i)) (fun i => env' i) (fun i => env' (n + i))
        r m v tr tq tp ∧
      env' (2 * n) = env (2 * n) ∧
      (AllOk t ↔ (∀ b ≤ n, AllOk (tr b)) ∧ (∀ j < J, (v j).Ok n) ∧ (∀ i < n, AllOk (tq i)) ∧ ∀ i < n, AllOk (tp i))
```

`ReadsSpring D` is `∀ i ∈ D.vars, i = 0 ∨ i = 6`. It is decidable: `by decide` for a given `D`.

(c):

```lean
theorem chain_run_exists {D : Expr} (hD : D.Roundable) (n J : ℕ) (env : ℕ → ℝ) :
    ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env ∧ ∀ k, RExec (chainProg n D J) (z k) (z (k + 1)) (tr k)
```

## How to use it

`evalB_sound` applies to each `REval` above with one box per expression: the box gives windows for the variables of the table and
the window of 0, or none, for the others. A `Stretch` is not an `REval`: its inner springs have one rounded subtraction each, and
its two ends are exact.
