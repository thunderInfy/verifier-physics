"""Replay the conditional mesh and exact gap at steps five and seven."""

from fractions import Fraction as F
from math import ceil
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
_loader = runpy.run_path
PARENT = runpy.run_path(str(HERE.parent / "rational-next-verdict/replay.py"))
if runpy.run_path is not _loader:
    raise ValueError("Parent load changed the replay loader.")
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["EXTENSION"]["PRIMARY"]["PRODUCER"]
compact = PARENT["CLASSIFICATION"]["compact"]
triple = PARENT["EXTENSION"]["triple"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = ("r57GapVal", "r57GapFace", "r57GapPoly")
PUBLIC = ("compactDyadic_57_mesh", "compactDyadic_57_gap")
AXIOMS = {
    "r57GapVal": "depends on axioms: [propext]",
    "r57GapPoly": "depends on axioms: [propext, Quot.sound]",
}
REPORTS = PRODUCER["reports"](
    ((f"NumSpec.Edge.{name}", AXIOMS.get(name, PRODUCER["STANDARD"]))
     for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, N = 2**106, 10**32


def flux(p, q):
    return (p*p + q*q)/4 - max(abs(p), abs(q))*(q-p)/2


def update(r, state):
    left, center, right = state
    return center - r*(flux(center, right) - flux(left, center))


def pair(k, M, e, l, j, a, d, X, n, *, target=None):
    P, r = B//M, F(k, 2**109)
    if M*P != B or not compact(r, 33) or e not in (-1, 1) or (e == -1 and a != d):
        raise ValueError("Unexpected scale, step or orientation.")

    def endpoint(i, b, t):
        x, c, y = F(t, B), F(i, M), F(b, M)
        state = (x, c, y) if e == -1 else (y, c, x)
        if not all(compact(w, 32) for w in state) or max(abs(x), abs(y)) > c:
            raise ValueError("Endpoint fails compactness or center dominance.")
        z, Y = P*i, P*b
        value = 32*B**2*z - k*(e*(t**2-Y**2) + 2*z*(2*z-t-Y))
        if 2**323 * update(r, state) != value:
            raise ValueError("Scaled endpoint disagrees with rational flux.")
        return state, value

    u, lo = endpoint(l, a, X)
    v, hi = endpoint(j, d, X+n)
    h, G = j-l, hi-lo
    Z = 2*h*(a-2*(l+j)) + (d-a)*(2*j+a+d)
    A = 160*M**2*h*P + 5*k*Z + 32*M**2*n
    beta = 5*k*j - 16*M**2*P
    if (5*G != A*P**2 + 2*n*beta*P - 5*k*e*n**2 + 10*k*(h*P-e*n)*X
            or (G - 32*B**2*h*P) % k):
        raise ValueError("Incorrect expansion or unmultiplied residue.")
    if (target is None and G >= 0) or (target is not None and G != target):
        raise ValueError(f"Unexpected gap {G}.")

    return (
        f"let r57GapStep : ℤ := {k}\n"
        "  let k := r57GapStep\n"
        f"  let M : ℤ := {M}\n  let P : ℤ := {P}\n"
        f"  let e : ℤ := {e}\n  let X : ℤ := {X}\n  let n : ℤ := {n}\n"
        f"  let l : ℤ := {l}\n  let j : ℤ := {j}\n"
        f"  let a : ℤ := {a}\n  let d : ℤ := {d}\n"
        "  let h := j-l\n"
        "  let Z := 2*h*(a-2*(l+j))+(d-a)*(2*j+a+d)\n"
        "  let A := 160*M^2*h*P + 5*k*Z + 32*M^2*n\n"
        "  let β := 5*k*j - 16*M^2*P\n"
        "  let state := fun (i b t : ℤ) =>\n"
        "    let x := (t : ℚ)/2^106\n"
        "    let y := (b : ℚ)/M\n"
        "    let c := (i : ℚ)/M\n"
        "    if e = -1 then (x,c,y) else (y,c,x)\n"
        "  let u := state l a X\n  let v := state j d (X+n)\n"
        "  let fits := fun (s : ℕ) (x : ℚ) => decide\n"
        "    (x.num.natAbs < s ∧ x.den < s ∧ x.den = 2^x.den.log2)\n"
        "  let ok := fun (w : Triple ℚ) => [w.1,w.2.1,w.2.2].all (fits (10^32)) &&\n"
        "    decide (|w.1| ≤ w.2.1 ∧ |w.2.2| ≤ w.2.1)\n"
        "  let r := (k : ℚ)/2^109\n"
        "  let f := H Paper.localFlux r\n"
        "  let val := r57GapVal k (M*P) e\n"
        "  let lo := val (P*l) (P*a) X\n  let hi := val (P*j) (P*d) (X+n)\n"
        "  let G := hi-lo\n"
        "  fits (10^33) r && ok u && ok v &&\n"
        f"  decide (M*P = 2^106 ∧ (e = -1 → a = d) ∧ u = {triple(u)} ∧ v = {triple(v)}) &&\n"
        f"  decide (lo = {lo} ∧ hi = {hi} ∧ G = {G} ∧ Z = {Z} ∧ A = {A} ∧ β = {beta}) &&\n"
        "  decide (2^323*f u = lo ∧ 2^323*f v = hi ∧ 2^323*(f v-f u) = G) &&\n"
        "  decide (5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X ∧\n"
        "    k ∣ G - 32*(M*P)^2*h*P)",
        "true",
    )


def mesh(k, M, x, fits, large, grid):
    lower = F(16*B, 5*k) - 20000000
    if (lower <= F(N, 2*M)
            or (compact(x, 32), lower <= abs(x), (x*M).denominator == 1)
            != (fits, large, grid)):
        raise ValueError("Unexpected reduced denominator or mesh boundary.")
    return (
        f"let r57GapField : ℚ := {x}\n"
        "  let x := r57GapField\n"
        f"  let M : ℚ := {M}\n  let lower : ℚ := 16*2^106/(5*{k})-20000000\n"
        "  let fits := decide (x.num.natAbs < 10^32 ∧ x.den < 10^32 ∧ x.den = 2^x.den.log2)\n"
        f"  decide (10^32/(2*M) < lower ∧ x.den = {x.denominator} ∧\n"
        f"    fits = {str(fits).lower()} ∧ decide (lower ≤ |x|) = {str(large).lower()} ∧\n"
        f"    decide ((x*M).den = 1) = {str(grid).lower()})",
        "true",
    )


def controls():
    for k, M in ((5, 1), (7, 2)):
        R = F(16*B, 5*k)
        t = ceil(M*(R-20000000))
        for sign in (-1, 1):
            yield mesh(k, M, sign*F(t-1, M), True, False, True)
            yield mesh(k, M, sign*F(t, M), True, True, True)
            yield mesh(k, M, sign*F(2*t+1, 2*M), False, True, False)
            # The middle fraction reduces. Its two neighbors retain denominator 2M.
            yield mesh(k, M, sign*F(N-1, 2*M), True, False, False)
            yield mesh(k, M, sign*F(N, 2*M), True, False, True)
            yield mesh(k, M, sign*F(N+1, 2*M), False, False, False)

        base = int(M*R)
        for e in (-1, 1):
            # A speed tie at the lower far field, with and without small motion.
            l = base+2
            for n in (0, 1):
                yield pair(k, M, e, l, l+1, -l, -l, -B//2-1, n)
            # Both speeds tie at each endpoint. The small numerator moves backwards.
            yield pair(k, M, e, M, M, M, M, B, -2*B, target=-4*k*B**2)

        # Exact ties and small positive gaps with a moving left field.
        rows = (
            (5, 5, 3, 1, 0, B//2, 0),
            (14, 20, 1, 2, 25, 97355566097528018034946806172862, 575),
            (11, 15, 0, 4, 25, -32451855365842672678315602057643, 1225),
        ) if k == 5 else (
            (5, 7, 2, 1, 0, -B//4, 0),
            (23, 35, 1, 4, 35, 68380695235168488857879304335690, 1757),
        )
        for offset, h, i, m, n, X, target in rows:
            j = base+offset
            l = j-h
            a = i-l
            yield pair(k, M, 1, l, j, a, a+m, X, n, target=target)
            if target:
                yield pair(k, M, 1, j, l, a+m, a, X+n, -n, target=-target)

    # Synthetic modular control, independent of any flux inputs.
    x, y = 1, 2
    if (5*x-5*y) % 5 or (x-y) % 5 == 0:
        raise ValueError("Invalid cancellation counterexample.")
    yield (
        f"let r57GapMod : ℤ := {x}\n  let y : ℤ := {y}\n"
        "  decide ((5*r57GapMod)%5 = (5*y)%5 ∧ r57GapMod%5 ≠ y%5)",
        "true",
    )


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Range57Gap.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 5, 45, 54350,
        "2f4da2725a4d957aaf59d32f7cbaab8707f3cbf8cc58b9ef6425f42a3175f564",
        676, "3aa00babceafce8c3c7bbd3253cd96e3e019641c591e1c57db0c8dc834baea71",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    loader = runpy.run_path
    parent = PARENT["replay"]()
    if runpy.run_path is not loader:
        raise ValueError("Parent replay did not restore the loader.")
    check_prefix(
        parent, 1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1491, 3538, 6937995,
        "f3eab7ab9335b7b391d6729be82d6f745b001c916112e00840229de752434d2f",
        171971, "631d1208b8d3b519f888557aca6299d2bfe5322b753351918551e7f28c4efbdb",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Range57Gap.lean", *parent) != suffix:
        raise ValueError("Inconsistent step-five and step-seven gap stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
