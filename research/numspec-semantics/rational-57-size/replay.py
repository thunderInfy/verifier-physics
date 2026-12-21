"""Replay the conditional integer quotient estimate for steps five and seven."""

from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-next-verdict/replay.py"))
assemble = PARENT["assemble"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("NumSpec.Edge.r57Size" + name for name in (
    "Caps", "Gap", "A", "Limit", "Cancel", "Zero",
))
PRODUCER = PARENT["EXTENSION"]["PRIMARY"]["PRODUCER"]
REPORTS = PRODUCER["reports"](
    ((name, "depends on axioms: [propext, Quot.sound]" if name.endswith("Cancel")
      else PRODUCER["STANDARD"]) for name in PRIVATE + ("NumSpec.Edge.compactDyadic_57_size",)),
    PRIVATE,
)

B, L, N, H, T = 2**106, 3090000, 2*10**12, 2000000, 2**24
CAPS = ((5250000000000, 10*L), (6300000000000, 15*L//2))


def margins(k, M, upper):
    P = B//M
    b, f = CAPS[upper]
    a, d = (25, 12) if upper else (7, 4)
    cost = 319*d*b - 100*a*L**2
    room = 200*M*P**2 - (5*T + 10*N*M*L*P + 5*k*N**2 + 20*k*(P+N)*B)
    used = 5*H*T*k**2 + M*(f+200)*b**2
    total = k**2*(P-N)
    if min(cost, room, k*N-b, H*k-2*L*M, 93*total-100*used) <= 0:
        raise ValueError("Insufficient numerical margin.")
    return (
        f"let k : ℤ := {k}\n  let M : ℤ := {M}\n  let P : ℤ := {P}\n"
        f"  let L : ℤ := {L}\n  let N : ℤ := {N}\n  let b : ℤ := {b}\n  let f : ℤ := {f}\n"
        "  let bound := 5*2^24+2*N*(5*M*L)*P+5*k*N^2+20*k*(P+N)*(M*P)\n"
        "  let used := 5*2000000*2^24*k^2+M*(f+200)*b^2\n"
        f"  decide (M*P = 2^106 ∧ 319*{d}*b-100*{a}*L^2 = {cost} ∧\n"
        f"    200*M*P^2-bound = {room} ∧ (P-N)*k^2-used = {total-used} ∧\n"
        "    b < k*N ∧ 2*L*M < 2000000*k ∧ 100*used < 93*((P-N)*k^2))",
        "true",
    )


def probe(k, M, e, h, n, X, A, beta, G, *, large=False):
    P = B//M
    Q, D = h*P-e*n, 2*beta-5*k*h
    W = A*(h*P+e*n) + 2*n*h*beta + 10*k*h*h*X
    rhs = 5*h*h*G - n*n*(A+e*h*D)
    upper = 2*k*h > L*M
    b, f = CAPS[upper]
    if not (M*P == B and abs(e) == 1 and 0 < h < H and 0 <= n < N
            and 5*k*h-5*M*L <= beta <= 5*M*L and abs(X) <= 2*B
            and 319*n*M**2 <= 100*h*(5*L*M-3*k*h)
            and k*n <= b and abs(D) <= 10*M*L-5*k*h <= M*f
            and h*(P-N) <= Q <= h*(P+N) and Q*W == rhs):
        raise ValueError("Invalid integer data or cancellation.")
    if large:
        if abs(G) <= T or W == 0 or abs(rhs) < Q:
            raise ValueError("Expected a large gap with nonzero quotient.")
    elif abs(G) > T or abs(A) > 200*M*h or abs(rhs) >= Q or W:
        raise ValueError("Failed small gap test.")
    return (
        f"let k : ℤ := {k}\n  let M : ℤ := {M}\n  let P : ℤ := {P}\n"
        f"  let e : ℤ := {e}\n  let h : ℤ := {h}\n  let n : ℤ := {n}\n"
        f"  let X : ℤ := {X}\n  let A : ℤ := {A}\n  let β : ℤ := {beta}\n"
        f"  let G : ℤ := {G}\n  let L : ℤ := {L}\n"
        "  let Q := h*P-e*n\n  let D := 2*β-5*k*h\n"
        "  let W := A*(h*P+e*n)+2*n*h*β+10*k*h^2*X\n"
        "  let R := h^2*(5*G)-n^2*(A+e*h*D)\n"
        "  decide (M*P = 2^106 ∧ (e = -1 ∨ e = 1) ∧ 0 < h ∧ 0 ≤ n ∧\n"
        "    |β-5*k*h| ≤ 5*M*L ∧ |β| ≤ 5*M*L ∧ |X| ≤ 2*(M*P) ∧\n"
        "    319*k*n*M^2 ≤ 100*k*h*(5*L*M-3*k*h) ∧\n"
        f"    decide (2*k*h > L*M) = {str(upper).lower()} ∧ k*n ≤ {b} ∧ |D| ≤ M*{f} ∧\n"
        "    5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*Q*X ∧\n"
        f"    D = {D} ∧ Q = {Q} ∧ W = {W} ∧ R = {rhs} ∧ Q*W = R ∧\n"
        f"    decide (|G| ≤ 2^24) = {str(not large).lower()} ∧\n"
        f"    decide (|R| < Q) = {str(not large).lower()} ∧ decide (W = 0) = {str(not large).lower()})",
        "true",
    )


def endpoints(k, M, offset, h, i, m, n, X, target):
    # Small field on the right. Compute the gap before expanding its coefficients.
    P = B//M
    j = 16*M*B//(5*k) + offset
    lower = j-h
    a = i-lower

    def updated(center, far, x):
        z, y = P*center, P*far
        return 32*B*B*z - k*(x*x-y*y+2*z*(2*z-x-y))

    gap = updated(j, a+m, X+n) - updated(lower, a, X)
    if gap != target:
        raise ValueError("Unexpected endpoint difference.")
    A = (160*M*M*h*P + 5*k*(2*h*(a-2*(lower+j)) + m*(2*j+2*a+m))
         + 32*M*M*n)
    return probe(k, M, 1, h, n, X, A, 5*k*j-16*M*M*P, gap)


def controls():
    yield endpoints(5, 1, 5, 5, 3, 1, 0, B//2, 0)
    yield endpoints(7, 2, 5, 7, 2, 1, 0, -B//4, 0)
    yield endpoints(5, 1, 14, 20, 1, 2, 25, 97355566097528018034946806172862, 575)
    yield endpoints(5, 1, 11, 15, 0, 4, 25, -32451855365842672678315602057643, 1225)
    yield endpoints(7, 2, 23, 35, 1, 4, 35, 68380695235168488857879304335690, 1757)
    for k, M in ((5, 1), (7, 2)):
        P = B//M
        yield margins(k, M, False)
        yield margins(k, M, True)
        # Synthetic integer data, independent of the endpoint construction.
        cut, residue = divmod(L*M, 2*k)
        if (cut, residue) != {5: (309000, 0), 7: (441428, 8)}[k]:
            raise ValueError("Unexpected split.")
        for e in (-1, 1):
            for h in (cut-1, cut, cut+1, 5*L*M//(6*k)):
                A, beta = -10*k*h, 5*k*(h+e)
                n = 1000
                X = P-n
                yield probe(k, M, e, h, n, X, A, beta, e*k*n*n)
                # At the largest allowed motion, retain cancellation but violate tiny.
                n = 100*h*(5*L*M-3*k*h)//(319*M*M)
                beta = 5*M*L if e == 1 else 5*k*h-5*M*L
                X = -e*2*B
                G = (A//5)*P**2 + 2*n*(beta//5)*P - k*e*n*n + 2*k*(h*P-e*n)*X
                yield probe(k, M, e, h, n, X, A, beta, G, large=True)


CASES = tuple(controls())


def pinned(pair, source_lines, output_lines, *pins):
    check_prefix(pair, *pins)
    if tuple(stream.count(b"\n") for stream in pair) != (source_lines, output_lines):
        raise ValueError("Unexpected source or output newline count.")


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Range57Size.lean").read_text(encoding="utf-8")
    suffix = PARENT["FAMILY"]["stage"](source, REPORTS, CASES)
    pinned(
        suffix, 1084, 48, 7, 41, 48788,
        "437906cf8e70e7076e9d1a17105178e8f3e6184975889fa19b4f2be3861ed428",
        906, "b882c9be9b88c11d5a0ba5f9c1b00f35bb988335139b923fbdcbe9d0998a26e2",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    pinned(
        parent, 78531, 4981, 1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    pinned(
        result, 79615, 5029, 1493, 3534, 6932433,
        "1193a61e1d8bf308aa1f2ce5844f317fe7a13f6acf5e41d0d0548ea0ce590671",
        172201, "c3b49db80831b1ccb3c70699867009b77a15d57804e73334c487403500bef606",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Range57Size.lean", *parent) != suffix:
        raise ValueError("Inconsistent quotient size stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
