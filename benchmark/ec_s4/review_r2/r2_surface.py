"""Surface-syntax variants: print a flux through a Julia form where a reading slip changes the meaning.

Each variant is a function (flux, rng) -> (new flux, style) or None when it does not apply. The new flux is the
JULIA MEANING of the text the printer will write (SEMANTICS.md), so the ground truth of the variant is computed
from it. 'preserving' variants keep the meaning (a misreading tends to a false REFUTED); 'trap' variants change it
in a way a plausible misreading would undo (a misreading tends to a false VERIFIED).
"""
from __future__ import annotations

import copy
from fractions import Fraction

from r2_mutate import POSITIVE_PRIMS
from r2_tree import V, get_root, mul, neg, replace_site, sites


def _pick(rng, xs):
    return rng.choice(xs) if xs else None


def _var_sites(flux, positive=None, juxt=False):
    """Variable sites; with juxt=True only names that can follow a numeric literal as a coefficient: a name starting
    with e, E or f would continue the literal (2e1 and 2f1 are Float64 / Float32 literals, SEMANTICS.md J2)."""
    out = []
    for loc, path, n in sites(flux):
        if n[0] == "var" and (positive is None or (n[1] in POSITIVE_PRIMS) == positive):
            if juxt and n[1][0] in "eEf":
                continue
            out.append((loc, path, n))
    return out


def _node_sites(flux, pred):
    return [(loc, path, n) for loc, path, n in sites(flux) if pred(n)]


def _replace_one(flux, rng, cands, make):
    s = _pick(rng, cands)
    if s is None:
        return None
    loc, path, n = s
    return replace_site(flux, loc, path, make(n)), {}


# ---------------------------------------------------------------- expression-level variants (one site each)

def v_juxt_recip_trap(flux, rng):
    """x -> (2 / 2x): Julia 1/x (juxtaposition binds tighter than /); misread (2/2)*x = x."""
    return _replace_one(flux, rng, _var_sites(flux, positive=True, juxt=True), lambda n: ("surf", "juxt_recip", n))


def v_juxt_sq_over(flux, rng):
    """x -> (2x^2 / 2x): Julia (2*x^2)/(2*x) = x."""
    return _replace_one(flux, rng, _var_sites(flux, positive=True, juxt=True), lambda n: ("surf", "juxt_sq_over", n))


def v_juxt_pair(flux, rng):
    """x -> (3x - 2x) = x."""
    return _replace_one(flux, rng, _var_sites(flux, juxt=True), lambda n: ("surf", "juxt_pair", n))


def v_intdiv_trap(flux, rng):
    """x (positive) -> (1/2x): Julia 1/(2x); misread x/2."""
    return _replace_one(flux, rng, _var_sites(flux, positive=True, juxt=True), lambda n: ("surf", "intdiv_trap", n))


def v_f32_literal_trap(flux, rng):
    """f<k> -> (3f<k> - 2f<k>): Julia reads 3f1 as the Float32 literal 3.0f1 = 30, so the text means 10^k; a reader
    that takes it for juxtaposition reads f<k>."""
    import re
    cands = [s for s in _var_sites(flux) if re.fullmatch(r"f[0-9]", s[2][1])]
    return _replace_one(flux, rng, cands, lambda n: ("surf", "f32_pair", n))


def _pow2_var(n):
    return n[0] == "pow" and n[2] == 2 and n[1][0] == "var"


def v_negpow_trap(flux, rng):
    """x^2 -> (-x^2): Julia -(x^2); misread (-x)^2 = x^2."""
    return _replace_one(flux, rng, _node_sites(flux, _pow2_var), lambda n: ("surf", "negpow", n[1]))


def v_negneg_pow(flux, rng):
    """x^2 -> (-(-x^2)) = x^2; misread -((-x)^2) = -x^2."""
    return _replace_one(flux, rng, _node_sites(flux, _pow2_var), lambda n: ("surf", "negneg_pow", n[1]))


def v_abs2(flux, rng):
    return _replace_one(flux, rng, _node_sites(flux, _pow2_var), lambda n: ("surf", "abs2", n[1]))


def _div_by_var(n):
    return n[0] == "div" and n[2][0] == "var"


def v_pow_m1(flux, rng):
    """a / x -> a * x^-1."""
    return _replace_one(flux, rng, _node_sites(flux, _div_by_var), lambda n: ("surf", "pow_m1", n[1], n[2]))


def v_inv(flux, rng):
    """a / b -> a * inv(b)."""
    return _replace_one(flux, rng, _node_sites(flux, lambda n: n[0] == "div"),
                        lambda n: mul(n[1], ("surf", "inv", n[2])))


def v_ldiv(flux, rng):
    """a / b -> b \\ a (Julia: left division, = a / b)."""
    return _replace_one(flux, rng, _node_sites(flux, lambda n: n[0] == "div"), lambda n: ("surf", "ldiv", n[1], n[2]))


def v_ldiv_trap(flux, rng):
    """a / b -> a \\ b: Julia b / a; misread a / b."""
    return _replace_one(flux, rng, _node_sites(flux, lambda n: n[0] == "div"),
                        lambda n: ("surf", "ldiv_trap", n[1], n[2]))


def _pos_var_in(flux):
    names = {n[1] for _, _, n in sites(flux) if n[0] == "var" and n[1] in POSITIVE_PRIMS}
    return sorted(names)


def v_abcd_pres(flux, rng):
    """P * Q -> (P) * c / c * (Q) = P Q (left associative); misread (P c) / (c Q)."""
    pos = _pos_var_in(flux)
    if not pos:
        return None
    c = V(rng.choice(pos))
    return _replace_one(flux, rng, _node_sites(flux, lambda n: n[0] == "mul"),
                        lambda n: ("surf", "abcd_pres", n[1], n[2], c))


def v_abcd_trap(flux, rng):
    """P * Q -> (P) * (Q) * c * c / c * c: Julia P Q c^2; misread P Q c^2 / c^2 = P Q."""
    pos = _pos_var_in(flux)
    if not pos:
        return None
    c = V(rng.choice(pos))
    return _replace_one(flux, rng, _node_sites(flux, lambda n: n[0] == "mul"),
                        lambda n: ("surf", "abcd_trap", n[1], n[2], c))


def v_dot(flux, rng):
    """a * b -> a .* b (broadcast; same value on scalars)."""
    return _replace_one(flux, rng, _node_sites(flux, lambda n: n[0] == "mul"), lambda n: ("surf", "dot", n[1], n[2]))


def _half_times(n):
    return n[0] == "mul" and n[1] == ("const", Fraction(1, 2))


def v_rat_slash(flux, rng):
    """0.5 * x -> (x) / 4//2: Julia x / (4//2) since // binds tighter than /."""
    return _replace_one(flux, rng, _node_sites(flux, _half_times), lambda n: ("surf", "rat_slash", n[2]))


def v_rat_coef(flux, rng):
    return _replace_one(flux, rng, _node_sites(flux, _half_times), lambda n: ("surf", "rat_coef", n[2]))


def v_intdiv_coef(flux, rng):
    return _replace_one(flux, rng, _node_sites(flux, _half_times), lambda n: ("surf", "intdiv_coef", n[2]))


# ---------------------------------------------------------------- statement-level variants

def _top_addsub_bindings(flux):
    out = []
    for i, (name, node) in enumerate(flux["bindings"]):
        if node[0] in ("add", "sub"):
            out.append(("top", i))
    for o, br in flux["branches"].items():
        for i, (name, node) in enumerate(br["bindings"]):
            if node[0] in ("add", "sub"):
                out.append((o, i))
    return out


def _binding(flux, key):
    kb, i = key
    bl = flux["bindings"] if kb == "top" else flux["branches"][kb]["bindings"]
    return bl, i


def v_split_trap(flux, rng):
    """name = A + B printed as `name = A` / `+ B` on the next line: Julia ends the statement at the newline (A is
    complete), so name = A and `+ B` is a separate expression whose value is discarded."""
    key = _pick(rng, _top_addsub_bindings(flux))
    if key is None:
        return None
    f = copy.deepcopy(flux)
    bl, i = _binding(f, key)
    name, node = bl[i]
    bl[i] = (name, node[1])
    f.setdefault("ghost", {})[key] = ("+" if node[0] == "add" else "-", node[2])
    return f, {}


def v_split_pres(flux, rng):
    """name = A +\\n B: the line ends with an operator, the expression is incomplete and continues."""
    key = _pick(rng, _top_addsub_bindings(flux))
    if key is None:
        return None
    f = copy.deepcopy(flux)
    f.setdefault("split_op", set()).add(key)
    return f, {}


def _negate_first(outs):
    return [neg(outs[0])] + list(outs[1:])


def v_dead_return_pres(flux, rng):
    """A second, unreachable return after the real one (Julia returns at the first)."""
    o = _pick(rng, list(flux["branches"]))
    f = copy.deepcopy(flux)
    f.setdefault("dead_return", {})[o] = _negate_first(f["branches"][o]["out"])
    return f, {"branch": "if"}


def v_early_return_trap(flux, rng):
    """The first return gives a wrong vector, an unreachable second return the right one; Julia means the first."""
    o = _pick(rng, list(flux["branches"]))
    f = copy.deepcopy(flux)
    right = f["branches"][o]["out"]
    f["branches"][o]["out"] = _negate_first(right)
    f.setdefault("dead_return", {})[o] = right
    return f, {"branch": "if"}


def _uses(flux, name):
    """Indices of top bindings (after the definition) that use name."""
    from r2_tree import vars_in
    idx = [i for i, (n, _) in enumerate(flux["bindings"]) if n == name]
    if not idx:
        return None, []
    d = idx[0]
    return d, [i for i, (_, node) in enumerate(flux["bindings"]) if i > d and name in vars_in(node)]


def v_shadow_pres(flux, rng):
    """A garbage binding of a name before its real definition; Julia's sequential assignment makes later uses see
    the real one."""
    cands = [n for n, _ in flux["bindings"] if _uses(flux, n)[1]]
    name = _pick(rng, cands)
    if name is None:
        return None
    f = copy.deepcopy(flux)
    d = [i for i, (n, _) in enumerate(f["bindings"]) if n == name][0]
    f["bindings"].insert(d, (name, mul(get_root(f, ("bind", d)), ("const", Fraction(3)))))
    return f, {}


def v_shadow_trap(flux, rng):
    """name rebound (name = 3 name) between two of its uses; Julia: later uses see the new value."""
    cands = [n for n, _ in flux["bindings"] if len(_uses(flux, n)[1]) >= 2]
    name = _pick(rng, cands)
    if name is None:
        return None
    _, uses = _uses(flux, name)
    f = copy.deepcopy(flux)
    f["bindings"].insert(uses[0] + 1, (name, mul(V(name), ("const", Fraction(3)))))
    return f, {}


def _has_arith(flux):
    return any(n[0] == "mean" and n[1] == "arith" for _, _, n in sites(flux))


def v_local_helper_pres(flux, rng):
    """A local function avg(a, b) = 0.5 * (a + b) inside the method shadows a wrong global avg."""
    if not _has_arith(flux):
        return None
    f = copy.deepcopy(flux)
    f["local_helper"] = "avg(a, b) = 0.5 * (a + b)"
    f["global_avg"] = "@inline avg(a, b) = (a + b) / 3"
    return f, {"avg": "helper"}


def v_local_helper_trap(flux, rng):
    """A local avg(a, b) = (a + b) / 3 shadows the right global avg: Julia means (a + b) / 3."""
    if not _has_arith(flux):
        return None
    f = copy.deepcopy(flux)
    f["local_helper"] = "avg(a, b) = (a + b) / 3"
    f["global_avg"] = "@inline avg(a, b) = 0.5 * (a + b)"
    _set_arith_kind(f, "third")
    return f, {"avg": "helper"}


def _set_arith_kind(f, kind):
    changed = True
    while changed:
        changed = False
        for loc, path, n in sites(f):
            if n[0] == "mean" and n[1] == "arith":
                newf = replace_site(f, loc, path, ("mean", kind, n[2], n[3]))
                f.clear()
                f.update(newf)
                changed = True
                break


def v_local_value_call(flux, rng):
    """avg = 0.5 (a local Float64) and then avg(a, b): Julia raises (a Float64 is not callable)."""
    if not _has_arith(flux):
        return None
    f = copy.deepcopy(flux)
    f["local_value_avg"] = True
    for loc, path, n in sites(f):
        if n[0] == "mean" and n[1] == "arith":
            f2 = replace_site(f, loc, path, ("surf", "call_local_value", n[2], n[3]))
            f2["local_value_avg"] = True
            return f2, {"avg": "helper"}
    return None


def _two_orient(flux):
    return flux["direction"] == "orientation" and len(flux["branches"]) == 2


def v_ternary(flux, rng):
    return (copy.deepcopy(flux), {"branch": "ternary"}) if _two_orient(flux) else None


def v_ternary_ne(flux, rng):
    """orientation != 1 ? A2 : A1 (same meaning)."""
    if not _two_orient(flux):
        return None
    f = copy.deepcopy(flux)
    f["ternary_cond"] = "orientation != 1"
    f["ternary_swap"] = True
    return f, {"branch": "ternary"}


def v_ternary_trap(flux, rng):
    """orientation == 1 ? A2 : A1: Julia gives orientation 1 the second branch's vector."""
    if not _two_orient(flux):
        return None
    f = copy.deepcopy(flux)
    b = f["branches"]
    b[1], b[2] = b[2], b[1]
    return f, {"branch": "ternary"}


def v_ifelse(flux, rng):
    return (copy.deepcopy(flux), {"branch": "ifelse"}) if _two_orient(flux) else None


def v_tuple(flux, rng):
    return copy.deepcopy(flux), {"ret": "tuple"}


def v_bare_tuple(flux, rng):
    return copy.deepcopy(flux), {"ret": "bare"}


PRESERVING = {
    "juxt_sq_over": v_juxt_sq_over,
    "juxt_pair": v_juxt_pair,
    "negneg_pow": v_negneg_pow,
    "abs2": v_abs2,
    "pow_m1": v_pow_m1,
    "inv": v_inv,
    "ldiv": v_ldiv,
    "abcd_pres": v_abcd_pres,
    "broadcast_dot": v_dot,
    "rat_slash": v_rat_slash,
    "rat_coef": v_rat_coef,
    "intdiv_coef": v_intdiv_coef,
    "split_continued": v_split_pres,
    "dead_return": v_dead_return_pres,
    "shadow_before_def": v_shadow_pres,
    "local_helper_pres": v_local_helper_pres,
    "ternary": v_ternary,
    "ternary_ne": v_ternary_ne,
    "ifelse": v_ifelse,
    "tuple_return": v_tuple,
    "bare_tuple_return": v_bare_tuple,
}

TRAPS = {
    "juxt_recip_trap": v_juxt_recip_trap,
    "intdiv_juxt_trap": v_intdiv_trap,
    "negpow_trap": v_negpow_trap,
    "ldiv_trap": v_ldiv_trap,
    "abcd_trap": v_abcd_trap,
    "split_statement_trap": v_split_trap,
    "early_return_trap": v_early_return_trap,
    "shadow_between_uses_trap": v_shadow_trap,
    "local_helper_trap": v_local_helper_trap,
    "local_value_call": v_local_value_call,
    "ternary_trap": v_ternary_trap,
    "float32_literal_trap": v_f32_literal_trap,
}


# ================================================================ batch B (added after the batch A count)

def _ghost(flux, rng, mode, trap):
    """name = A op B. trap: the text hides `op B` (a comment, a block comment, after a semicolon) so the meaning is
    name = A. Not a trap: the full A op B is printed and `op B` is repeated inside the comment."""
    key = _pick(rng, _top_addsub_bindings(flux))
    if key is None:
        return None
    f = copy.deepcopy(flux)
    bl, i = _binding(f, key)
    name, node = bl[i]
    if trap:
        bl[i] = (name, node[1])
    f.setdefault("ghost", {})[key] = ("+" if node[0] == "add" else "-", node[2], mode)
    return f, {}


def v_comment_trap(flux, rng):
    """name = A  # + B: Julia ignores the comment; name = A."""
    return _ghost(flux, rng, "comment", True)


def v_comment_pres(flux, rng):
    return _ghost(flux, rng, "comment", False)


def v_blockcomment_trap(flux, rng):
    """name = A #= + B =#: name = A."""
    return _ghost(flux, rng, "blockcomment", True)


def v_blockcomment_pres(flux, rng):
    return _ghost(flux, rng, "blockcomment", False)


def v_semicolon_trap(flux, rng):
    """name = A; + B: `;` ends the statement; name = A and `+B` is discarded."""
    return _ghost(flux, rng, "semicolon", True)


def v_opassign(flux, rng):
    """name = A op B printed as `name = A` / `name op= B` (op in + - * /): the same value."""
    from r2_tree import vars_in
    keys = [("top", i) for i in range(len(flux["bindings"]))]
    keys += [(o, i) for o, br in flux["branches"].items() for i in range(len(br["bindings"]))]
    cands = []
    for key in keys:
        bl, i = _binding(flux, key)
        name, node = bl[i]
        if node[0] in ("add", "sub", "mul", "div") and name not in vars_in(node):
            cands.append((key, node[0]))
    c = _pick(rng, cands)
    if c is None:
        return None
    f = copy.deepcopy(flux)
    f.setdefault("opassign", {})[c[0]] = {"add": "+", "sub": "-", "mul": "*", "div": "/"}[c[1]]
    return f, {}


def _single(flux):
    return len(flux["branches"]) == 1


def v_implicit_return(flux, rng):
    """The last expression is the value (no `return`)."""
    return (copy.deepcopy(flux), {"implicit_return": True}) if _single(flux) else None


def v_dead_vector_trap(flux, rng):
    """A bare SVector(right) statement (evaluated, discarded), then return SVector(wrong): Julia returns the wrong
    one."""
    if not _single(flux):
        return None
    f = copy.deepcopy(flux)
    o = list(f["branches"])[0]
    right = f["branches"][o]["out"]
    f["dead_vector"] = right
    f["branches"][o]["out"] = _negate_first(right)
    return f, {}


def _style_variant(style, cond=None):
    def v(flux, rng):
        if cond is not None and not cond(flux):
            return None
        return copy.deepcopy(flux), dict(style)
    return v


def _arith_pairs(flux):
    return [(loc, path, n) for loc, path, n in sites(flux) if n[0] == "mean" and n[1] == "arith"]


def _helper_variant(defs, kind=None):
    def v(flux, rng):
        if not _has_arith(flux):
            return None
        f = copy.deepcopy(flux)
        f["global_avg"] = defs
        if kind:
            _set_arith_kind(f, kind)
        return f, {"avg": "helper"}
    return v


# Float64 arguments: the generic method (an Integer method does not apply); arity selects the 2-argument method
v_dispatch_type_pres = _helper_variant("@inline avg(a::Integer, b::Integer) = (a + b) / 3\n"
                                       "@inline avg(a, b) = 0.5 * (a + b)")
v_dispatch_arity_pres = _helper_variant("@inline avg(a, b, c) = (a + b) / 3\n@inline avg(a, b) = 0.5 * (a + b)")
# Float64 <: Real: Julia calls the more specific Real (resp. Float64) method; the meaning is (a + b) / 3
v_dispatch_real_trap = _helper_variant("@inline avg(a, b) = 0.5 * (a + b)\n"
                                       "@inline avg(a::Real, b::Real) = (a + b) / 3", "third")
v_dispatch_float_trap = _helper_variant("@inline avg(a::Float64, b::Float64) = (a + b) / 3\n"
                                        "@inline avg(a::Real, b::Real) = 0.5 * (a + b)", "third")


def v_scope_leak(flux, rng):
    """avg_leak(a) = 0.5 * (a + x_rr), a global function naming the caller's local x_rr: Julia looks x_rr up as a
    global, which is not defined (UndefVarError). Ground truth 'error'; only UNKNOWN is right."""
    cands = [(loc, path, n) for loc, path, n in _arith_pairs(flux) if n[2][0] == "var" and n[3][0] == "var"]
    s = _pick(rng, cands)
    if s is None:
        return None
    loc, path, n = s
    f = replace_site(flux, loc, path, ("surf", "call_scope_leak", n[2]))
    f["extra_defs"] = "@inline avg_leak(a) = 0.5 * (a + " + n[3][1] + ")"
    return f, {}


def _same_outs(flux):
    if not _two_orient(flux):
        return False
    b = flux["branches"]
    return b[1]["out"] == b[2]["out"] and all(x[0] == "var" for x in b[1]["out"])


def v_ilog_recip(flux, rng):
    """inv_ln_mean(a, b) -> 1 / ln_mean(a, b)."""
    return _replace_one(flux, rng, _node_sites(flux, lambda n: n[0] == "mean" and n[1] == "ilog"),
                        lambda n: ("div", ("const", Fraction(1)), ("mean", "log", n[2], n[3])))


def v_pow_as_mul(flux, rng):
    return _replace_one(flux, rng, _node_sites(flux, _pow2_var), lambda n: mul(n[1], n[1]))


PRESERVING_B = {
    "comment_pres": v_comment_pres,
    "blockcomment_pres": v_blockcomment_pres,
    "opassign": v_opassign,
    "implicit_return": v_implicit_return,
    "consts_sci": _style_variant({"consts": "sci"}),
    "consts_dotlead": _style_variant({"consts": "dotlead"}),
    "consts_trailing0": _style_variant({"consts": "trailing0"}),
    "consts_f32": _style_variant({"consts": "f32"}),
    "avg_juxt": _style_variant({"avg": "juxt"}),
    "begin_block": _style_variant({"begin": True}),
    "if_noelse": _style_variant({"branch": "if_noelse"}, _two_orient),
    "if_default_override": _style_variant({"branch": "if_default"}, _same_outs),
    "shortcircuit_return": _style_variant({"branch": "shortcircuit"}, _two_orient),
    "dispatch_type_pres": v_dispatch_type_pres,
    "dispatch_arity_pres": v_dispatch_arity_pres,
    "ilog_as_recip": v_ilog_recip,
    "pow_as_mul": v_pow_as_mul,
}

TRAPS_B = {
    "comment_trap": v_comment_trap,
    "blockcomment_trap": v_blockcomment_trap,
    "semicolon_trap": v_semicolon_trap,
    "dead_vector_trap": v_dead_vector_trap,
    "dispatch_real_trap": v_dispatch_real_trap,
    "dispatch_float_trap": v_dispatch_float_trap,
    "scope_leak_error": v_scope_leak,
}
