"""Mutation operators on flux trees (one edit each; mutants of two edits compose two operators) and
equivalence-preserving rewrites.

Each operator returns a list of (description, mutant flux) for every site where it applies; the driver samples
from it with a seeded RNG. The operator never decides whether its mutant is EC: r2_truth.label does.
"""
from __future__ import annotations

import copy
from fractions import Fraction

from r2_tree import (C, GAMMA, GRAV, V, add, children, mul, pw, replace_site, sites, sub, walk)

SIDE = {"_ll": "_rr", "_rr": "_ll"}
POSITIVE_PRIMS = ("rho_ll", "rho_rr", "p_ll", "p_rr", "h_ll", "h_rr")


def _bound_names(flux):
    names = {n for n, _ in flux["bindings"]}
    for br in flux["branches"].values():
        names |= {n for n, _ in br["bindings"]}
    return names


def _prims(flux):
    out = set()
    for _, _, n in sites(flux):
        if n[0] == "var" and n[1] not in _bound_names(flux):
            out.add(n[1])
    return out


def _desc(loc, path, what):
    return f"{what} at {loc}{list(path)}"


# ------------------------------------------------------------------------------------------------ mutants

def op_sign_flip(flux):
    out = []
    for loc, path, n in sites(flux):
        if n[0] in ("add", "sub"):
            new = ("sub" if n[0] == "add" else "add",) + n[1:]
            out.append((_desc(loc, path, f"{n[0]} -> {new[0]}"), replace_site(flux, loc, path, new)))
        elif n[0] == "var" and loc[0] == "out":
            out.append((_desc(loc, path, f"negate {n[1]}"), replace_site(flux, loc, path, ("neg", n))))
    return out


def op_swap_lr(flux):
    out = []
    names = _prims(flux) | _bound_names(flux)
    for loc, path, n in sites(flux):
        if n[0] == "var" and n[1][-3:] in SIDE:
            other = n[1][:-3] + SIDE[n[1][-3:]]
            if other in names:
                out.append((_desc(loc, path, f"{n[1]} -> {other}"), replace_site(flux, loc, path, V(other))))
    return out


def op_swap_n12(flux):
    out = []
    for loc, path, n in sites(flux):
        if n[0] == "nrm" and n[1] in (1, 2) and flux["system"].endswith("2d"):
            out.append((_desc(loc, path, f"n{n[1]} -> n{3 - n[1]}"), replace_site(flux, loc, path, ("nrm", 3 - n[1]))))
    return out


def op_swap_v12(flux):
    out = []
    if not flux["system"].endswith("2d"):
        return out
    for loc, path, n in sites(flux):
        if n[0] == "var" and n[1][:2] in ("v1", "v2") and (len(n[1]) == 2 or n[1][2] == "_"):
            other = ("v2" if n[1][:2] == "v1" else "v1") + n[1][2:]
            out.append((_desc(loc, path, f"{n[1]} -> {other}"), replace_site(flux, loc, path, V(other))))
    return out


MEAN_KINDS = ("arith", "log", "geo", "prod")


def op_mean_replace(flux):
    out = []
    for loc, path, n in sites(flux):
        if n[0] == "mean" and n[1] in MEAN_KINDS:
            for k in MEAN_KINDS:
                if k != n[1]:
                    out.append((_desc(loc, path, f"mean {n[1]} -> {k}"),
                                replace_site(flux, loc, path, ("mean", k, n[2], n[3]))))
    return out


def op_lnmean(flux):
    """ln_mean <-> inv_ln_mean (not EC in general). Swapping the arguments is an equivalence (see eq_lnmean_swap)."""
    out = []
    for loc, path, n in sites(flux):
        if n[0] == "mean" and n[1] in ("log", "ilog"):
            k = "ilog" if n[1] == "log" else "log"
            out.append((_desc(loc, path, f"{n[1]} -> {k}"), replace_site(flux, loc, path, ("mean", k, n[2], n[3]))))
    return out


def _const_alt(q: Fraction):
    if q == Fraction(1, 2):
        return [Fraction(1, 3)]
    if q.denominator == 1:
        return [q + 1]
    return [Fraction(q.numerator, q.denominator + 1)]


def op_const_change(flux):
    out = []
    for loc, path, n in sites(flux):
        if n[0] == "const":
            for q in _const_alt(n[1]):
                out.append((_desc(loc, path, f"const {n[1]} -> {q}"), replace_site(flux, loc, path, C(q))))
    return out


def op_drop_term(flux):
    out = []
    for loc, path, n in sites(flux):
        if n[0] == "add":
            out.append((_desc(loc, path, "drop right term"), replace_site(flux, loc, path, n[1])))
            out.append((_desc(loc, path, "drop left term"), replace_site(flux, loc, path, n[2])))
        elif n[0] == "sub":
            out.append((_desc(loc, path, "drop subtracted term"), replace_site(flux, loc, path, n[1])))
            out.append((_desc(loc, path, "drop left term"), replace_site(flux, loc, path, ("neg", n[2]))))
    return out


def op_dup_term(flux):
    out = []
    for loc, path, n in sites(flux):
        if n[0] in ("add", "sub"):
            out.append((_desc(loc, path, "duplicate right term"), replace_site(flux, loc, path, (n[0], n, n[2]))))
    return out


def op_gamma(flux):
    out = []
    for loc, path, n in sites(flux):
        if n == ("sub", GAMMA, C(1)):
            for what, new in (("gamma - 1 -> gamma", GAMMA), ("gamma - 1 -> 0.4", C(Fraction(2, 5))),
                              ("gamma - 1 -> gamma - 2", sub(GAMMA, C(2)))):
                out.append((_desc(loc, path, what), replace_site(flux, loc, path, new)))
    return out


def _vanish_terms(flux):
    """Terms Z that, added to one output, break the identity; each vanishes at a special parameter value or on a
    submanifold (so a witness grid can miss it)."""
    sysn = flux["system"]
    if sysn.startswith("euler"):
        return [("(gamma - 7/5) * rho_ll * v1_rr", mul(sub(GAMMA, C(Fraction(7, 5))), mul(V("rho_ll"), V("v1_rr")))),
                ("(gamma - 7/5)(gamma - 5/3) * rho_ll * p_rr",
                 mul(mul(sub(GAMMA, C(Fraction(7, 5))), sub(GAMMA, C(Fraction(5, 3)))), mul(V("rho_ll"), V("p_rr")))),
                ("(rho_ll - rho_rr) * (p_ll - p_rr)", mul(sub(V("rho_ll"), V("rho_rr")), sub(V("p_ll"), V("p_rr")))),
                ("(v1_ll - v1_rr)^2 * v1_ll", mul(pw(sub(V("v1_ll"), V("v1_rr")), 2), V("v1_ll")))]
    if sysn.startswith("swe"):
        return [("(g - 1) * h_ll * v1_rr", mul(sub(GRAV, C(1)), mul(V("h_ll"), V("v1_rr")))),
                ("(h_ll - h_rr)^2 / 4", mul(C(Fraction(1, 4)), pw(sub(V("h_ll"), V("h_rr")), 2)))]
    return [("(ue_ll - ue_rr)^3 / 12", mul(C(Fraction(1, 12)), pw(sub(V("ue_ll"), V("ue_rr")), 3))),
            ("ue_ll * ue_rr * (ue_ll - ue_rr)", mul(mul(V("ue_ll"), V("ue_rr")), sub(V("ue_ll"), V("ue_rr"))))]


def op_vanish(flux):
    out = []
    for o, br in flux["branches"].items():
        for k in range(len(br["out"])):
            for what, z in _vanish_terms(flux):
                f = copy.deepcopy(flux)
                f["branches"][o]["out"][k] = add(br["out"][k], z)
                out.append((f"add {what} to out[{o}][{k}]", f))
    return out


def op_sqrt_sq(flux):
    out = []
    for loc, path, n in sites(flux):
        if n[0] == "var":
            sq = ("sqrt", pw(n, 2))
            out.append((_desc(loc, path, f"{n[1]} -> sqrt({n[1]}^2)"), replace_site(flux, loc, path, sq)))
    return out


def op_wrong_component(flux):
    out = []
    for o, br in flux["branches"].items():
        m = len(br["out"])
        if len(flux["branches"]) == 1 and o != "n":
            continue          # 1D orientation: no 'one orientation' to get wrong
        for i in range(1, m):
            for j in range(i + 1, m):
                if j - i > 1 and m > 3:
                    continue
                f = copy.deepcopy(flux)
                outs = f["branches"][o]["out"]
                outs[i], outs[j] = outs[j], outs[i]
                out.append((f"swap out[{o}] components {i + 1} and {j + 1}", f))
    return out


MUTANT_OPS = {
    "sign_flip": op_sign_flip,
    "swap_lr": op_swap_lr,
    "swap_n12": op_swap_n12,
    "swap_v12": op_swap_v12,
    "mean_replace": op_mean_replace,
    "lnmean_inv": op_lnmean,
    "const_change": op_const_change,
    "drop_term": op_drop_term,
    "dup_term": op_dup_term,
    "gamma_change": op_gamma,
    "vanishing_term": op_vanish,
    "sqrt_of_square": op_sqrt_sq,
    "wrong_component": op_wrong_component,
}


# ------------------------------------------------------------------------------------------------ equivalences

def eq_reassoc(flux):
    out = []
    for loc, path, n in sites(flux):
        if n[0] in ("add", "mul") and n[1][0] == n[0]:
            a, b, c = n[1][1], n[1][2], n[2]
            out.append((_desc(loc, path, f"reassociate {n[0]}"), replace_site(flux, loc, path, (n[0], a, (n[0], b, c)))))
    return out


def eq_commute(flux):
    out = []
    for loc, path, n in sites(flux):
        if n[0] in ("add", "mul"):
            out.append((_desc(loc, path, f"commute {n[0]}"), replace_site(flux, loc, path, (n[0], n[2], n[1]))))
    return out


def eq_half_forms(flux):
    out = []
    h = C(Fraction(1, 2))
    for loc, path, n in sites(flux):
        if n[0] == "mul" and n[1] == h:
            x = n[2]
            out.append((_desc(loc, path, "0.5x -> x/2"), replace_site(flux, loc, path, ("div", x, C(2)))))
            out.append((_desc(loc, path, "0.5x -> x*inv(2)"), replace_site(flux, loc, path, mul(x, ("inv", C(2))))))
            out.append((_desc(loc, path, "0.5x -> x*0.25*2"), replace_site(flux, loc, path,
                                                                           mul(mul(x, C(Fraction(1, 4))), C(2)))))
    return out


def eq_muladd(flux):
    out = []
    for loc, path, n in sites(flux):
        if n[0] == "add" and n[1][0] == "mul":
            for fn in ("muladd", "fma"):
                out.append((_desc(loc, path, f"a*b + c -> {fn}"),
                            replace_site(flux, loc, path, (fn, n[1][1], n[1][2], n[2]))))
    return out


def eq_lnmean_swap(flux):
    out = []
    for loc, path, n in sites(flux):
        if n[0] == "mean":
            out.append((_desc(loc, path, f"swap arguments of {n[1]} mean"),
                        replace_site(flux, loc, path, ("mean", n[1], n[3], n[2]))))
    return out


def eq_sqrt_sq_positive(flux):
    out = []
    for loc, path, n in sites(flux):
        if n[0] == "var" and n[1] in POSITIVE_PRIMS:
            out.append((_desc(loc, path, f"{n[1]} -> sqrt({n[1]}^2)"),
                        replace_site(flux, loc, path, ("sqrt", pw(n, 2)))))
    return out


def eq_split_div(flux):
    """x / (a * b) -> x / a / b."""
    out = []
    for loc, path, n in sites(flux):
        if n[0] == "div" and n[2][0] == "mul":
            out.append((_desc(loc, path, "x/(a b) -> x/a/b"),
                        replace_site(flux, loc, path, ("div", ("div", n[1], n[2][1]), n[2][2]))))
    return out


EQUIV_OPS = {
    "reassociate": eq_reassoc,
    "commute": eq_commute,
    "half_forms": eq_half_forms,
    "muladd_fma": eq_muladd,
    "mean_arg_swap": eq_lnmean_swap,
    "sqrt_sq_positive": eq_sqrt_sq_positive,
    "split_division": eq_split_div,
}

# printing-only equivalences: (name, style)
EQUIV_STYLES = [
    ("style_over2", {"avg": "over2"}),
    ("style_rational", {"consts": "rational"}),
    ("style_intdiv", {"consts": "intdiv"}),
    ("style_helper_avg", {"avg": "helper"}),
    ("style_cons2prim_fn", {"cons2prim": "function"}),
    ("style_let", {"let": True}),
    ("style_destructure", {"destructure": True}),
    ("style_tuple", {"ret": "tuple"}),
    ("style_bare_tuple", {"ret": "bare"}),
    ("style_if_assign", {"branch": "if_assign"}),
    ("style_ternary", {"branch": "ternary"}),
    ("style_ifelse", {"branch": "ifelse"}),
]

_ = children, walk
