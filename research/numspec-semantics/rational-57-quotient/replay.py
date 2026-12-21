"""Check the conditional integer obstruction for steps five and seven."""

from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-next-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
assemble = PARENT["assemble"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = ("r57QuotSquare", "r57QuotFive", "r57QuotSeven")
PUBLIC = ("compactDyadic_57_quotient",)
PRODUCER = PARENT["EXTENSION"]["PRIMARY"]["PRODUCER"]
REPORTS = PRODUCER["reports"](
    ((f"NumSpec.Edge.{name}", "depends on axioms: [propext, Quot.sound]")
     for name in PRIVATE),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
) + PRODUCER["standard"](f"NumSpec.Edge.{name}" for name in PUBLIC)
B = 2**106


def quotient(k, M, h, n, e, j, Z, X):
    P = B//M
    A = 160*M*M*h*P + 5*k*Z + 32*M*M*n
    beta = 5*k*j - 16*M*M*P
    W = A*(h*P+e*n) + 2*n*h*beta + 10*k*h*h*X
    u = h*P
    small = 32*M*M*(5*u*u + 5*e*u*n + e*n*n)
    if W-small != 5*k*(Z*(u+e*n) + 2*n*h*j + 2*h*h*X):
        raise ValueError("Unexpected quotient expansion.")
    return A, beta, W, small


def table(k, M, e, d):
    # Synthetic signed inputs covering every pair of residues for h and n.
    def root(h, n):
        if d == 5:
            return n % 5 == 0
        return h % k == 0 and n % (35 if d == 35 else k) == 0

    zeros = []
    for h in range(-d, 0):
        for n in range(d):
            _, _, W, small = quotient(k, M, h, n, e, h-n, h+n, -n)
            if W % d != small % d or (W % d == 0) != root(h, n):
                raise ValueError("Unexpected residue class.")
            if W % d == 0:
                zeros.append((h, n))
    if len(zeros) != {5: 5, 25: 25, 7: 1, 35: 5}[d]:
        raise ValueError("Unexpected number of roots.")
    if any(h % k for h, _ in zeros) != (d == 5):
        raise ValueError("Unexpected obstruction at this modulus.")
    return (
        f"let k : ℤ := {k}\n  let M : ℤ := {M}\n  let e : ℤ := {e}\n"
        f"  let d : ℤ := {d}\n  let P : ℤ := 2^106/M\n"
        "  let rows := (List.range d.toNat).flatMap fun i => (List.range d.toNat).map fun t =>\n"
        "    let h : ℤ := (i : ℤ)-d\n    let n : ℤ := t\n    let u := h*P\n"
        "    let A := 160*M^2*h*P + 5*k*(h+n) + 32*M^2*n\n"
        "    let b := 5*k*(h-n) - 16*M^2*P\n"
        "    let W := A*(u+e*n)+2*n*h*b+10*k*h^2*(-n)\n"
        "    let r := 32*M^2*(5*u^2+e*n*(5*u+n))\n"
        "    let hit := decide (W % d = 0)\n"
        "    let predicted := if d = 5 then decide (5 ∣ n) else\n"
        "      decide (k ∣ h ∧ (if d = 35 then 35 else k) ∣ n)\n"
        "    (decide (W % d = r % d ∧ W % (5*k) = r % (5*k) ∧ hit = predicted), hit)\n"
        "  (rows.all Prod.fst, (rows.filter Prod.snd).length)",
        f"(true, {len(zeros)})",
    )


def sample(k, M, h, n, e, j, Z, X, G, *, zero, valid=True, endpoints=None):
    P = B//M
    A, beta, W, small = quotient(k, M, h, n, e, j, Z, X)
    update = (G-32*B**2*h*P) % k == 0
    if (W == 0) != zero or update != valid:
        raise ValueError("Unexpected quotient or update premise.")
    if zero and valid and (h % k or G % k):
        raise ValueError("Unexpected failure of the obstruction.")
    if endpoints is None:
        inputs = f"  let Z : ℤ := {Z}\n  let G : ℤ := {G}\n"
    else:
        a, m = endpoints
        inputs = (
            f"  let a : ℤ := {a}\n  let m : ℤ := {m}\n  let l := j-h\n"
            "  let Z := 2*h*(a-2*(l+j))+m*(2*j+a+(a+m))\n"
            "  let f := fun (z Y x : ℤ) => 32*(M*P)^2*z-k*(e*(x^2-Y^2)+2*z*(2*z-x-Y))\n"
            "  let G := f (j*P) ((a+m)*P) (X+n) - f (l*P) (a*P) X\n"
        )
    return (
        f"let k : ℤ := {k}\n  let M : ℤ := {M}\n  let P : ℤ := 2^106/M\n"
        f"  let h : ℤ := {h}\n  let n : ℤ := {n}\n  let e : ℤ := {e}\n"
        f"  let j : ℤ := {j}\n  let X : ℤ := {X}\n" + inputs +
        "  let A := 160*M^2*h*P + 5*k*Z + 32*M^2*n\n"
        "  let b := 5*k*j - 16*M^2*P\n  let u := h*P\n"
        "  let W := A*(u+e*n)+2*n*h*b+10*k*h^2*X\n"
        "  let r := 32*M^2*(5*u^2+e*n*(5*u+n))\n"
        "  let update := decide (k ∣ G-32*(M*P)^2*h*P)\n"
        f"  decide (M*P = 2^106 ∧ Z = {Z} ∧ A = {A} ∧ b = {beta} ∧ G = {G} ∧\n"
        f"    W = {W} ∧ r = {small} ∧ W % (5*k) = r % (5*k) ∧\n"
        f"    decide (W = 0) = {str(zero).lower()} ∧ update = {str(valid).lower()} ∧\n"
        f"    h % k = {h%k} ∧ G % k = {G%k} ∧\n"
        "    (W = 0 → update = true → k ∣ h ∧ k ∣ G))",
        "true",
    )


def real(k, M, e, offset, h, i, m, n, X, gap, *, zero):
    P = B//M
    j = 16*M*B//(5*k) + offset
    l = j-h
    a = i-l
    d = a+m

    # Use both integer face expressions independently of the center formula.
    def face(x, y):
        return x*x + y*y - 2*max(abs(x), abs(y))*(y-x)

    def update(z, y, x):
        left, right = (x, y) if e == -1 else (y, x)
        if max(abs(left), abs(right)) > z:
            raise ValueError("Center does not supply both speeds.")
        return 32*B*B*z - k*(face(z, right)-face(left, z))

    G = update(j*P, d*P, X+n) - update(l*P, a*P, X)
    if G != gap or (e == -1 and m != 0):
        raise ValueError("Unexpected exact gap or far motion.")
    for top, step, far, move, x, delta, g in (
        (j, h, a, m, X, n, G), (l, -h, d, -m, X+n, -n, -G),
    ):
        Z = 2*step*(far-2*(l+j)) + move*(2*top+a+d)
        yield sample(k, M, step, delta, e, top, Z, x, g, zero=zero,
                     endpoints=(far, move))


def controls():
    for k, M in ((5, 1), (7, 2)):
        P = B//M
        for e in (-1, 1):
            for d in (k, 5*k):
                yield table(k, M, e, d)
            # Synthetic cancellation with nonzero h, then break just the update.
            Z = -32*M*M*P - 2*k
            for G in (-k, -1):
                yield sample(k, M, k, 0, e, -3, Z, P, G, zero=True, valid=G == -k)
            # A valid update with a nonzero quotient. Five alone misses this row.
            yield sample(k, M, 1, 0, e, 0, 0, 0, 32*B*B*P, zero=False)
            if k == 5:
                yield from real(k, M, e, 3, 1, 7, 0, 0, B//5, -8*B, zero=False)
                yield from real(k, M, e, 3, 1, 7, 0, 1, -35697040902426939946147162263390,
                                -194711132195056036069893612345767 if e == -1 else
                                519229685853482762853049632922023, zero=False)
            else:
                yield from real(k, M, e, 3, 1, 11, 0, 0, -B//14, -6*B, zero=False)
                yield from real(k, M, e, 3, 1, 9, 0, 1, 1158994834494381167082700073483,
                                -470551902804718753835576229835615 if e == -1 else
                                -503003758170561426513891831893153, zero=False)
    yield from real(5, 1, 1, 5, 5, 3, 1, 0, B//2, 0, zero=True)
    yield from real(7, 2, 1, 5, 7, 2, 1, 0, -B//4, 0, zero=True)
    yield from real(5, 1, 1, 14, 20, 1, 2, 25, 97355566097528018034946806172862, 575, zero=True)
    yield from real(5, 1, 1, 11, 15, 0, 4, 25, -32451855365842672678315602057643, 1225, zero=True)
    yield from real(7, 2, 1, 23, 35, 1, 4, 35, 68380695235168488857879304335690, 1757, zero=True)


CASES = tuple(controls())


def check(pair, reports, evaluations, *pins):
    check_prefix(pair, reports, evaluations, *pins)
    lines = pair[1].splitlines()
    if (sum(line.startswith(b"'") for line in lines) != reports or
            sum(not line.startswith((b"'", b"  ")) for line in lines) != evaluations):
        raise ValueError("Unexpected transcript counts.")


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Range57Quotient.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check(
        suffix, 4, 46, 47919,
        "e6213eea0726c150adb9f39a5ca361d4f17db5f68b883ba90200685dde226d2a",
        633, "875103528e4d48366edb677a236c8e93c95b6fadf766a307df2d62ed4a1586f9",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check(
        parent, 1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check(
        result, 1490, 3539, 6931564,
        "c5b55ff9567148eb710a6aab8d2a6ba16282ea06dfb673629e9438699b798054",
        171928, "a75ea72b2e75ff87acf8c24a80395a90323598e2842724fdf72a43572f55bea9",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Range57Quotient.lean", *parent) != suffix:
        raise ValueError("Inconsistent quotient stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
