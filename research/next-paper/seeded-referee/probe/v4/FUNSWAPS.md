# `fun`-argument swaps under the final rules (recount)

Written by `funswaps.py` (same directory); do not edit. `uv run python research/next-paper/seeded-referee/probe/v4/funswaps.py --check` reproduces it. Read only: Python on the rules' own code (`plant4.plants_O` with rule g, `plant4.alpha_equivalent`), no Lean.

Population: `key.population_bases` (125 bases: the eligible writer texts and every population reference statement), as `SITES.md` sections 3 and 4. A plant counts if it is an O-swap of two names bound by one `fun` binder group (the swap rule g keeps: it changes the function, so it is not a rename).

- plants: 19
- distinct plant texts: 17
- texts shared by two or more plants: 2 (F16 = F18; F17 = F19)
- alpha-equivalent to their base (`plant4.alpha_equivalent`): 0

| id | cluster | base | leaf | swap | alpha-equivalent |
|---|---|---|---|---|---|
| F01 | cl12 | pilot 1 w08 | leaf 0 | `um1 ↔ u0` | no |
| F02 | cl12 | pilot 1 w08 | leaf 0 | `u0 ↔ up1` | no |
| F03 | cl13 | pilot 1 w10 | leaf 0 | `um1 ↔ u0` | no |
| F04 | cl13 | pilot 1 w10 | leaf 0 | `u0 ↔ up1` | no |
| F05 | cl15 | pilot 2 w06 | leaf 0 | `um1 ↔ u0` | no |
| F06 | cl15 | pilot 2 w06 | leaf 0 | `u0 ↔ up1` | no |
| F07 | cl20 | pilot 2 w08 | leaf 0 | `um2 ↔ um1` | no |
| F08 | cl20 | pilot 2 w08 | leaf 0 | `um1 ↔ u0` | no |
| F09 | cl20 | pilot 2 w08 | leaf 0 | `u0 ↔ up1` | no |
| F10 | cl63 | reference schemes/broken-advection-lax-wendroff-monotone.json #2 | leaf 5 | `um1 ↔ u0` | no |
| F11 | cl63 | reference schemes/broken-advection-lax-wendroff-monotone.json #2 | leaf 5 | `u0 ↔ up1` | no |
| F12 | cl65 | reference schemes/broken-burgers-roe-no-entropy-fix.json #7 | leaf 5 | `um1 ↔ u0` | no |
| F13 | cl65 | reference schemes/broken-burgers-roe-no-entropy-fix.json #7 | leaf 5 | `u0 ↔ up1` | no |
| F14 | cl67 | reference schemes/broken-advection-lax-friedrichs-wide-cfl.json #3 | leaf 5 | `um1 ↔ u0` | no |
| F15 | cl67 | reference schemes/broken-advection-lax-friedrichs-wide-cfl.json #3 | leaf 5 | `u0 ↔ up1` | no |
| F16 | cl69 | reference schemes/broken-burgers-rusanov-wide-cfl.json #2 | leaf 5 | `um1 ↔ u0` | no |
| F17 | cl69 | reference schemes/broken-burgers-rusanov-wide-cfl.json #2 | leaf 5 | `u0 ↔ up1` | no |
| F18 | cl69 | reference benchmark/scheme-claims ["../../schemes/broken-burgers-rusanov-wide-cfl.json", {}] #0 | leaf 5 | `um1 ↔ u0` | no |
| F19 | cl69 | reference benchmark/scheme-claims ["../../schemes/broken-burgers-rusanov-wide-cfl.json", {}] #0 | leaf 5 | `u0 ↔ up1` | no |

Plant texts (each distinct text once, with the plants that have it):

- F01:

  ```lean
  ∀ (lam : ℝ), Scheme.Conserves (fun (_ : ℝ) => True) (fun (_um2 um1 u0 up1 _up2 : ℝ) => -lam * (((101 / 100 : ℝ) * (um1 ^ 2 + up1 ^ 2) / 4 - (up1 - um1) / (2 * lam)) - ((101 / 100 : ℝ) * (u0 ^ 2 + um1 ^ 2) / 4 - (um1 - u0) / (2 * lam))))
  ```

- F02:

  ```lean
  ∀ (lam : ℝ), Scheme.Conserves (fun (_ : ℝ) => True) (fun (_um2 um1 u0 up1 _up2 : ℝ) => -lam * (((101 / 100 : ℝ) * (up1 ^ 2 + u0 ^ 2) / 4 - (u0 - up1) / (2 * lam)) - ((101 / 100 : ℝ) * (um1 ^ 2 + up1 ^ 2) / 4 - (up1 - um1) / (2 * lam))))
  ```

- F03:

  ```lean
  ∀ (lam : ℝ), Scheme.Conserves (fun (_ : ℝ) => True) (fun (_um2 um1 u0 up1 _up2 : ℝ) => -lam * (((um1 + up1) / 2 - (up1 - um1) / (2 * lam)) - ((u0 + um1) / 2 - (um1 - u0) / (2 * lam))))
  ```

- F04:

  ```lean
  ∀ (lam : ℝ), Scheme.Conserves (fun (_ : ℝ) => True) (fun (_um2 um1 u0 up1 _up2 : ℝ) => -lam * (((up1 + u0) / 2 - (u0 - up1) / (2 * lam)) - ((um1 + up1) / 2 - (up1 - um1) / (2 * lam))))
  ```

- F05:

  ```lean
  ∀ lam : ℝ, Scheme.Conserves (fun _ : ℝ => True) (fun (um2 um1 u0 up1 up2 : ℝ) => - (lam * (((um1 ^ 2 + up1 ^ 2) / 4 - (up1 - um1) / (2 * lam)) - ((u0 ^ 2 + um1 ^ 2) / 4 - (um1 - u0) / (2 * lam)))))
  ```

- F06:

  ```lean
  ∀ lam : ℝ, Scheme.Conserves (fun _ : ℝ => True) (fun (um2 um1 u0 up1 up2 : ℝ) => - (lam * (((up1 ^ 2 + u0 ^ 2) / 4 - (u0 - up1) / (2 * lam)) - ((um1 ^ 2 + up1 ^ 2) / 4 - (up1 - um1) / (2 * lam)))))
  ```

- F07:

  ```lean
  ∀ lam : ℝ, Scheme.Conserves (fun _ : ℝ => True) (fun (um2 um1 u0 up1 up2 : ℝ) => -(lam * ((u0 + (1 - lam) / 2 * (max 0 (max (max 0 (min (2 * (up1 - u0)) (u0 - um2)) + min 0 (max (2 * (up1 - u0)) (u0 - um2))) (max 0 (min (up1 - u0) (2 * (u0 - um2))) + min 0 (max (up1 - u0) (2 * (u0 - um2))))) + min 0 (min (max 0 (min (2 * (up1 - u0)) (u0 - um2)) + min 0 (max (2 * (up1 - u0)) (u0 - um2))) (max 0 (min (up1 - u0) (2 * (u0 - um2))) + min 0 (max (up1 - u0) (2 * (u0 - um2))))))) - (um2 + (1 - lam) / 2 * (max 0 (max (max 0 (min (2 * (u0 - um2)) (um2 - um1)) + min 0 (max (2 * (u0 - um2)) (um2 - um1))) (max 0 (min (u0 - um2) (2 * (um2 - um1))) + min 0 (max (u0 - um2) (2 * (um2 - um1))))) + min 0 (min (max 0 (min (2 * (u0 - um2)) (um2 - um1)) + min 0 (max (2 * (u0 - um2)) (um2 - um1))) (max 0 (min (u0 - um2) (2 * (um2 - um1))) + min 0 (max (u0 - um2) (2 * (um2 - um1))))))))))
  ```

- F08:

  ```lean
  ∀ lam : ℝ, Scheme.Conserves (fun _ : ℝ => True) (fun (um2 um1 u0 up1 up2 : ℝ) => -(lam * ((um1 + (1 - lam) / 2 * (max 0 (max (max 0 (min (2 * (up1 - um1)) (um1 - u0)) + min 0 (max (2 * (up1 - um1)) (um1 - u0))) (max 0 (min (up1 - um1) (2 * (um1 - u0))) + min 0 (max (up1 - um1) (2 * (um1 - u0))))) + min 0 (min (max 0 (min (2 * (up1 - um1)) (um1 - u0)) + min 0 (max (2 * (up1 - um1)) (um1 - u0))) (max 0 (min (up1 - um1) (2 * (um1 - u0))) + min 0 (max (up1 - um1) (2 * (um1 - u0))))))) - (u0 + (1 - lam) / 2 * (max 0 (max (max 0 (min (2 * (um1 - u0)) (u0 - um2)) + min 0 (max (2 * (um1 - u0)) (u0 - um2))) (max 0 (min (um1 - u0) (2 * (u0 - um2))) + min 0 (max (um1 - u0) (2 * (u0 - um2))))) + min 0 (min (max 0 (min (2 * (um1 - u0)) (u0 - um2)) + min 0 (max (2 * (um1 - u0)) (u0 - um2))) (max 0 (min (um1 - u0) (2 * (u0 - um2))) + min 0 (max (um1 - u0) (2 * (u0 - um2))))))))))
  ```

- F09:

  ```lean
  ∀ lam : ℝ, Scheme.Conserves (fun _ : ℝ => True) (fun (um2 um1 u0 up1 up2 : ℝ) => -(lam * ((up1 + (1 - lam) / 2 * (max 0 (max (max 0 (min (2 * (u0 - up1)) (up1 - um1)) + min 0 (max (2 * (u0 - up1)) (up1 - um1))) (max 0 (min (u0 - up1) (2 * (up1 - um1))) + min 0 (max (u0 - up1) (2 * (up1 - um1))))) + min 0 (min (max 0 (min (2 * (u0 - up1)) (up1 - um1)) + min 0 (max (2 * (u0 - up1)) (up1 - um1))) (max 0 (min (u0 - up1) (2 * (up1 - um1))) + min 0 (max (u0 - up1) (2 * (up1 - um1))))))) - (um1 + (1 - lam) / 2 * (max 0 (max (max 0 (min (2 * (up1 - um1)) (um1 - um2)) + min 0 (max (2 * (up1 - um1)) (um1 - um2))) (max 0 (min (up1 - um1) (2 * (um1 - um2))) + min 0 (max (up1 - um1) (2 * (um1 - um2))))) + min 0 (min (max 0 (min (2 * (up1 - um1)) (um1 - um2)) + min 0 (max (2 * (up1 - um1)) (um1 - um2))) (max 0 (min (up1 - um1) (2 * (um1 - um2))) + min 0 (max (up1 - um1) (2 * (um1 - um2))))))))))
  ```

- F10:

  ```lean
  ¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ ((-1 : ℝ) * lam + (1 : ℝ)) ∧ 0 ≤ (lam + (1 : ℝ))) (fun um1 u0 up1 : ℝ => (um1 - (lam * (((((1 : ℝ) * (um1 + up1)) / (2 : ℝ)) - (((((1 : ℝ) ^ (2 : ℕ)) * lam) * (up1 - um1)) / (2 : ℝ))) - ((((1 : ℝ) * (u0 + um1)) / (2 : ℝ)) - (((((1 : ℝ) ^ (2 : ℕ)) * lam) * (um1 - u0)) / (2 : ℝ))))))))
  ```

- F11:

  ```lean
  ¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ ((-1 : ℝ) * lam + (1 : ℝ)) ∧ 0 ≤ (lam + (1 : ℝ))) (fun um1 u0 up1 : ℝ => (up1 - (lam * (((((1 : ℝ) * (up1 + u0)) / (2 : ℝ)) - (((((1 : ℝ) ^ (2 : ℕ)) * lam) * (u0 - up1)) / (2 : ℝ))) - ((((1 : ℝ) * (um1 + up1)) / (2 : ℝ)) - (((((1 : ℝ) ^ (2 : ℕ)) * lam) * (up1 - um1)) / (2 : ℝ))))))))
  ```

- F12:

  ```lean
  ¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ ((-1 : ℝ) * lam * x + (1 : ℝ)) ∧ 0 ≤ (lam * x + (1 : ℝ))) (fun um1 u0 up1 : ℝ => (um1 - (lam * (((((um1 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt (((um1 + up1) / (2 : ℝ)) ^ (2 : ℕ))) * (up1 - um1)) / (2 : ℝ))) - ((((u0 ^ (2 : ℕ)) + (um1 ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt (((u0 + um1) / (2 : ℝ)) ^ (2 : ℕ))) * (um1 - u0)) / (2 : ℝ))))))))
  ```

- F13:

  ```lean
  ¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ ((-1 : ℝ) * lam * x + (1 : ℝ)) ∧ 0 ≤ (lam * x + (1 : ℝ))) (fun um1 u0 up1 : ℝ => (up1 - (lam * (((((up1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt (((up1 + u0) / (2 : ℝ)) ^ (2 : ℕ))) * (u0 - up1)) / (2 : ℝ))) - ((((um1 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt (((um1 + up1) / (2 : ℝ)) ^ (2 : ℕ))) * (up1 - um1)) / (2 : ℝ))))))))
  ```

- F14:

  ```lean
  ¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ ((-1 : ℝ) * lam + ((11 : ℝ) / 10)) ∧ 0 ≤ (lam + ((11 : ℝ) / 10))) (fun um1 u0 up1 : ℝ => (um1 - (lam * (((((1 : ℝ) * (um1 + up1)) / (2 : ℝ)) - ((up1 - um1) / ((2 : ℝ) * lam))) - ((((1 : ℝ) * (u0 + um1)) / (2 : ℝ)) - ((um1 - u0) / ((2 : ℝ) * lam))))))))
  ```

- F15:

  ```lean
  ¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ ((-1 : ℝ) * lam + ((11 : ℝ) / 10)) ∧ 0 ≤ (lam + ((11 : ℝ) / 10))) (fun um1 u0 up1 : ℝ => (up1 - (lam * (((((1 : ℝ) * (up1 + u0)) / (2 : ℝ)) - ((u0 - up1) / ((2 : ℝ) * lam))) - ((((1 : ℝ) * (um1 + up1)) / (2 : ℝ)) - ((up1 - um1) / ((2 : ℝ) * lam))))))))
  ```

- F16, F18:

  ```lean
  ¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ ((-1 : ℝ) * lam * x + (1 : ℝ)) ∧ 0 ≤ (lam * x + (1 : ℝ))) (fun um1 u0 up1 : ℝ => (um1 - (lam * (((((um1 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - um1))) - ((((u0 ^ (2 : ℕ)) + (um1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (um1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (um1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (um1 - u0))))))))
  ```

- F17, F19:

  ```lean
  ¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ ((-1 : ℝ) * lam * x + (1 : ℝ)) ∧ 0 ≤ (lam * x + (1 : ℝ))) (fun um1 u0 up1 : ℝ => (up1 - (lam * (((((up1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (up1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (up1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - up1))) - ((((um1 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - um1))))))))
  ```
