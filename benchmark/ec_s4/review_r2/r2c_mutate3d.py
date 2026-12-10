"""Batch C mutation operators: the batch A operators, with the 2D-only component swaps replaced by their 3D forms,
plus one operator that only exists with three orientations.

- swap_n3: n_i -> n_j (i != j, i, j in 1..3) at one site of the normal-vector form.
- swap_v3: v_i_S -> v_j_S (and v_i_avg -> v_j_avg) at one site.
- swap_orient_branches: the bodies of two orientation branches exchanged (orientation 2 computes the orientation-3
  flux and vice versa). Not EC: the flux for e_2 is the flux for e_3.
The operator never decides whether its mutant is EC: r2_truth.label does.
"""
from __future__ import annotations

import copy

import r2_mutate
from r2_tree import V, replace_site, sites


def op_swap_n3(flux):
    out = []
    if flux["system"] != "euler3d":
        return out
    for loc, path, n in sites(flux):
        if n[0] == "nrm":
            for j in (1, 2, 3):
                if j != n[1]:
                    out.append((r2_mutate._desc(loc, path, f"n{n[1]} -> n{j}"),
                                replace_site(flux, loc, path, ("nrm", j))))
    return out


def op_swap_v3(flux):
    out = []
    if flux["system"] != "euler3d":
        return out
    for loc, path, n in sites(flux):
        if n[0] == "var" and n[1][:2] in ("v1", "v2", "v3") and (len(n[1]) == 2 or n[1][2] == "_"):
            for j in ("v1", "v2", "v3"):
                if j != n[1][:2]:
                    other = j + n[1][2:]
                    out.append((r2_mutate._desc(loc, path, f"{n[1]} -> {other}"),
                                replace_site(flux, loc, path, V(other))))
    return out


def op_swap_orient_branches(flux):
    out = []
    keys = [k for k in flux["branches"] if k != "n"]
    for a in range(len(keys)):
        for b in range(a + 1, len(keys)):
            if len(keys) < 3:
                continue
            f = copy.deepcopy(flux)
            ka, kb = keys[a], keys[b]
            f["branches"][ka], f["branches"][kb] = f["branches"][kb], f["branches"][ka]
            out.append((f"swap the bodies of orientations {ka} and {kb}", f))
    return out


MUTANT_OPS = {k: v for k, v in r2_mutate.MUTANT_OPS.items() if k not in ("swap_n12", "swap_v12")}
MUTANT_OPS["swap_n3"] = op_swap_n3
MUTANT_OPS["swap_v3"] = op_swap_v3
MUTANT_OPS["swap_orient_branches"] = op_swap_orient_branches
