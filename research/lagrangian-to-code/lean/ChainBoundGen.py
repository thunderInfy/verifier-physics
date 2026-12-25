"""Propose the certificates of the energy bound of the chain (ChainBound.lean), for a bound N of the number of particles.

    uv run python research/lagrangian-to-code/lean/ChainBoundGen.py [--write]

Nothing here is trusted: Lean computes every number again and compares. All arithmetic is with exact rationals, or with
the integer evaluator of StepBoundEval.lean (repeated in StepBoundGen.py), and every rounding is upward.

The bound of one step is u E c(n), c(n) = A + B sqrt(n) + C sqrt(n) sqrt(n + 1).
"""
import argparse
import sys
from fractions import Fraction as F
from math import ceil, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from StepBoundGen import (MAX_J, ONE, U, Refused, ev, fam_d, fam_k, fam_v, grid, parse, rat, root_up,  # noqa: E402
                          smallest_count, up)

TINY = F(1, 2**200)   # above 2^-1075, the error of a rounded value near zero
SEXTIC = ("(q + y)*(0.5 + (0.25*(q*q + y*y) + 0.125*((q*q)*(q*q) + (q*q)*(y*y) + (y*y)*(y*y))))",
          (F(1, 2), F(1, 4), F(1, 8)))
QUARTIC = ("(q + y)*(0.5 + 0.25*(q*q + y*y))", (F(1, 2), F(1, 4), F(0)))
MID = "p - (0.5*h)*(lam - w)"      # `midE` of ChainProgram.lean; lam and w stand for the two bond terms


def of(n: int) -> F:
    return F(n, ONE)


def fam_c(a, x, y):
    """D(x, y) = (x + y) * fam_c(x, y)."""
    return a[0] + a[1] * (x * x + y * y) + a[2] * (x**4 + x * x * y * y + y**4)


def propose(program: tuple, energy: F, h: F, n_max: int, count: int | None = None) -> dict:
    """The numbers of a certificate, or `Refused` with the term that does not close."""
    d, a = parse(program[0]), program[1]
    h_max = 2 * energy * (1 + F(1, 1024))
    hb = h_max * (1 + F(1, 2**20))
    below, qb = F(0), F(1024)
    while qb - below > F(1, 2**18):
        middle = (below + qb) / 2
        below, qb = (below, middle) if fam_v(a, middle) > hb else (middle, qb)
    pb = grid(root_up(2 * hb), 20)
    rho = grid(root_up(hb / a[0]), 20)                       # |r|_2 <= rho
    root_n = grid(root_up(F(n_max + 1)), 20)                 # sqrt(N + 1)
    ys = grid(U * grid(root_up(rho * rho / 2), 20))          # error of y: ys sqrt(n + 1) + yc

    def at(r: F) -> dict:
        yc = grid(2 * U * h * r * (1 + F(1, 2**20)) + F(1, 2**150))
        ey = ys * root_n + yc
        s = qb + 2 * h * r                                   # the exact B(q + h m)
        s0 = grid(U * s * (1 + F(1, 2**20)) + 2 * yc * (1 + U))
        s1 = grid(2 * ys * (1 + U))
        es = s1 * root_n + s0                                # error of s
        sb = s + es
        er = U * qb + TINY
        bond = ev(d, {"q": (-up(qb), up(qb), up(er)), "y": (-up(sb), up(sb), 0)})
        mid = ev(parse(MID), {"p": (-up(pb), up(pb), 0), "h": (-up(h), up(h), 0), "lam": bond, "w": bond})
        return dict(yc=yc, ey=ey, s0=s0, s1=s1, es=es, sb=sb, em=of(mid[2]), need=of(max(-mid[0], mid[1]) + mid[2]),
                    size_d=of(max(-bond[0], bond[1])), ed=of(bond[2]))

    unit = F(1, 2**14)
    r = ceil(pb / unit) * unit
    while True:
        w = at(r)
        if w["need"] <= r:
            break
        r = ceil(w["need"] / unit) * unit
        if r > 1000:
            raise Refused("no window: the bound of |m| grows without limit")
    k = grid(fam_k(a, qb, w["sb"]), 14)
    contraction = grid(2 * h * h * k, 12)
    if contraction >= 1:
        raise Refused(f"no contraction: L = {float(contraction):.3f}")
    first = h * fam_d(a, qb, w["sb"])
    factor = (1 + contraction) / (1 - contraction)
    local0, local1 = w["em"] + h * k * w["s0"], h * k * w["s1"]      # local residual: local0 + local1 sqrt(n + 1)
    j = count or smallest_count(contraction, first, factor * local0 / 16)
    if count is None and j > MAX_J:
        raise Refused(f"too many iterations: L = {float(contraction):.3f}, so {j} are needed, and the cap is {MAX_J}")
    solver = contraction**j * first
    res0, res1 = grid(solver + factor * local0), grid(factor * local1)
    mu = grid(root_n * (res0 + res1 * root_n))               # |residual|_2, for every n <= N
    if h_max + 2 * (pb + mu) * mu > hb:
        raise Refused("the residual at N particles is too large for the windows")
    dmax = grid(2 * root_n * w["ey"])                        # |B (q' - q - h m)|_2
    kap = grid(fam_c(a, qb, qb + 2 * w["ey"]))
    dp = grid(U * pb + root_n * TINY)
    parts = {
        "p'": (pb * dp + dp * dp / 2, F(0), F(0)),
        "q'": (F(0), kap * (2 * rho + dmax) * 2 * w["yc"], kap * (2 * rho + dmax) * 2 * ys),
        "solver": (F(0), 2 * (pb + mu) * solver, F(0)),
        "iterate, no y": (F(0), 2 * (pb + mu) * factor * w["em"], F(0)),
        "iterate, y and s": (F(0), 2 * (pb + mu) * factor * h * k * w["s0"], 2 * (pb + mu) * factor * h * k * w["s1"]),
    }
    total = (pb * dp + dp * dp / 2, 2 * (pb + mu) * res0 + kap * (2 * rho + dmax) * 2 * w["yc"],
             2 * (pb + mu) * res1 + kap * (2 * rho + dmax) * 2 * ys)
    ca, cb, cc = (F(ceil(x / (U * energy) * 16), 16) for x in total)
    return {"N": n_max, "h": h, "E": energy, "Hb": hb, "Qb": qb, "Pb": pb, "rho": rho, "rootN": root_n, "R": r, "ys": ys,
            "yc": w["yc"], "s0": w["s0"], "s1": w["s1"], "Sb": w["sb"], "K": k, "L": contraction, "res0": res0,
            "res1": res1, "mu": mu, "dmax": dmax, "kap": kap, "dp": dp, "A": ca, "B": cb, "C": cc, "J": j,
            "_parts": parts, "_em": w["em"], "_first": first, "_ey": w["ey"], "_D": w["size_d"], "_ed": w["ed"]}


def bound(cert: dict, n: int) -> float:
    """c(n), as a float."""
    return float(cert["A"]) + float(cert["B"]) * sqrt(n) + float(cert["C"]) * sqrt(n * (n + 1))


def describe(cert: dict) -> str:
    n, e = cert["N"], cert["E"]
    out = [f"N = {n}, E = {e}, h = {cert['h']}: J = {cert['J']}, L = {float(cert['L']):.4f}, K = {float(cert['K']):.3f}",
           f"  |r_b| <= {float(cert['Qb']):.4f}  |s_b| <= {float(cert['Sb']):.4f}  |p_i| <= {float(cert['Pb']):.4f}  "
           f"|m_i| <= {float(cert['R']):.4f}  |r|_2 <= {float(cert['rho']):.4f}  |D| <= {float(cert['_D']):.3f}  "
           f"h Dmax = {float(cert['_first']):.4f}",
           f"  errors in u, at N: y {float(cert['_ey'] / U):.3f}  s {float((cert['s0'] + cert['s1'] * cert['rootN']) / U):.3f}  "
           f"D {float(cert['_ed'] / U):.3f}  iterate without y {float(cert['_em'] / U):.3f}  "
           f"residual {float((cert['res0'] + cert['res1'] * cert['rootN']) / U):.3f}",
           f"  c(n) = {float(cert['A'])} + {float(cert['B'])} sqrt(n) + {float(cert['C'])} sqrt(n (n+1)),  "
           f"c({n}) = {bound(cert, n):.1f},  c({n}) E = {bound(cert, n) * float(e):.1f}",
           "  parts of c(N) E: " + "  ".join(
               f"{name} {sum(float(x / U) * f for x, f in zip(part, (1, sqrt(n), sqrt(n * (n + 1))))):.2f}"
               for name, part in cert["_parts"].items())]
    return "\n".join(out)


def main() -> None:
    argparse.ArgumentParser(description=__doc__.split("\n")[0]).parse_args()
    for energy in (F(1), F(3, 4), F(1, 2)):
        for n in (1, 32, 1024):
            try:
                print(describe(propose(SEXTIC, energy, F(1, 8), n)))
            except Refused as why:
                print(f"N = {n}, E = {energy}, h = 1/8: refused, {why}")


if __name__ == "__main__":
    main()
