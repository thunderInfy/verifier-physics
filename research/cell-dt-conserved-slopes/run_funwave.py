"""Run FUNWAVE-TVD (github.com/fengyanshi/FUNWAVE-TVD at b4c322e, built from unmodified source).

    uv run --no-project --with numpy python run_funwave.py /path/to/funwave-executable /tmp/empty-run-dir

Flat bed, 61 x 3 cells of 100 m, g = 9.81, side walls, hot start from files.  Everything not named in the
input keeps the code's default (CFL 0.5, FroudeCap 3, MinDepth 0.1 m, HLLC, fourth-order reconstruction,
SSP-RK3, dispersion on); each run names what it changes.  The surface is written after every step and is not
clipped (ETA_LIMITER is off by default), so depth = eta + bed depth is raw.  The walls let no water through,
so the change of the summed depth is water the code made or lost.
Notch: middle depth 1 m (ten times MinDepth), outer depth M m.
Output k is the state after k steps.  The control is in face_speed_run.
"""
import subprocess
import sys
from pathlib import Path
import numpy as np

EXE, ROOT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
G, N, DX = 9.81, 61, 100.0
I = np.arange(N) - N // 2
SWE = {"DISPERSION": "F"}


def notch(M, F):
    return np.where(I == 0, 1.0, float(M)), np.sign(I) * F * np.sqrt(G * M)


def run(tag, h, u, steps=1, **keys):
    """Raw depth at the start and after each step (row through the middle of the strip) and the code's own wet mask."""
    d = ROOT / tag
    (d / "out").mkdir(parents=True, exist_ok=True)
    for old in (d / "out").iterdir():
        old.unlink()
    H0 = float(h.max())
    for name, a in (("eta", h - H0), ("u", u), ("v", 0 * u)):
        np.savetxt(d / f"{name}.txt", np.tile(a, (3, 1)), fmt="%.16e")
    dt = float(keys.get("CFL", 0.5)) * DX / (abs(u) + np.sqrt(G * h)).max()
    inp = dict(TITLE="t", DEPTH_TYPE="FLAT", DEPTH_FLAT=f"{H0:.12f}", RESULT_FOLDER="out/", Mglob=N, Nglob=3,
               TOTAL_TIME=f"{dt * (steps + 0.5):.9f}", PLOT_INTV=f"{dt / 1000:.9f}", PLOT_INTV_STATION="1000000.0",
               SCREEN_INTV="1000000.0", DX="100.0", DY="100.0", INI_UVZ="T", ETA_FILE="eta.txt", U_FILE="u.txt",
               V_FILE="v.txt", HotStartTime="0.0", OutputStartNumber=1, WAVEMAKER="nothing", ETA="T", U="T",
               MASK="T", Cd="0.0", **keys)
    (d / "input.txt").write_text("".join(f"{k} = {v}\n" for k, v in inp.items()))
    r = subprocess.run([str(EXE), "input.txt"], cwd=d, capture_output=True, text=True, timeout=60)
    (d / "screen.txt").write_text(r.stdout + r.stderr)

    def read(p):
        try:
            return np.loadtxt(p).reshape(3, N)[1]
        except (ValueError, UnicodeDecodeError):
            return np.fromfile(p).reshape(3, N)[1]
    H = [read(p) + H0 for p in sorted((d / "out").glob("eta_[0-9]*"))]
    masks = [read(p) for p in sorted((d / "out").glob("mask_[0-9]*"))]
    if not H:
        raise RuntimeError(f"no output, see {d}/screen.txt")
    return H, masks


def low(tag, h, u, steps=1, **keys):
    H, masks = run(tag, h, u, steps, **keys)
    first = next((k for k, x in enumerate(H) if np.nanmin(x) < 0), None)
    finite = [x for x in H if np.isfinite(x).all()]
    text = f"{len(H)} outputs, lowest depth {min(x.min() for x in finite):.4g} m, "
    text += "never negative" if first is None else (
        f"first negative at output {first}: {H[first].min():.4g} m in cell {I[H[first].argmin()]:+d}, "
        f"mask there {masks[first][H[first].argmin()]:.0f}")
    text += f", middle now {finite[-1][N // 2]:.4g} m"
    text += f", water made {100 * (finite[-1].sum() - h.sum()) / h.sum():.2g} %"
    return text + ("" if len(finite) == len(H) else ", then nan")


def threshold(F, steps, **keys):
    """Smallest M whose depth goes negative within the given steps (5 % scan, then bisection)."""
    def bad(M):
        H, _ = run("threshold", *notch(M, F), steps, **keys)
        return any(not np.nanmin(x) >= 0 for x in H)
    M = 1.05
    while not bad(M):
        M *= 1.05
        if M > 60:
            return "none to 60"
    lo, hi = M / 1.05, M
    for _ in range(8):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if bad(mid) else (mid, hi)
    return f"{hi:.2f}"


def face_speed_run(M, F, steps, middle=100.0):
    """True control: one step of the code at a time, restarted from its own output, dispersion off, with the CFL
    input reset each time so that dt = 0.5 dx / max(|HU_face| / H_face + sqrt(g H_face)), van Leer slopes.
    Depths are scaled up (middle 100 m) because the restart goes through its 4-decimal text output."""
    h, u = notch(M, F)
    h, u, log, t = h * middle, u * np.sqrt(middle), [], 0.0

    def slope(w):
        x, y, s = np.diff(w)[:-1], np.diff(w)[1:], np.zeros_like(w)
        ok = x * y > 0
        s[1:-1][ok] = 2 * x[ok] * y[ok] / (x[ok] + y[ok])
        return s
    for k in range(steps):
        sh, sq = slope(h), slope(h * u)
        face = max((abs(h * u + e * sq / 2) / (h + e * sh / 2) + np.sqrt(G * (h + e * sh / 2))).max() for e in (1, -1))
        cell = (abs(u) + np.sqrt(G * h)).max()
        H, _ = run("control", h, u, 1, CFL=f"{0.5 * cell / face:.9f}", **SWE)
        raw = (ROOT / "control" / "out" / "u_00002")
        h, t = H[1], t + 0.5 * DX / face
        u = np.loadtxt(raw).reshape(3, N)[1]
        log.append(f"{h[N // 2] / middle:.3g}")
        if h.min() <= 0.002 * middle:
            break
    return f"middle depth / start by step {log}, lowest {h.min() / middle:.3g}, time covered {t / (0.5 * DX / np.sqrt(G * M * middle) / (1 + F)):.3g} default steps"


def notch_runs():
    for name, keys in (("default", {}), ("no dispersion", SWE), ("no dispersion, 2nd order", {**SWE, "HIGH_ORDER": "SECOND"})):
        for M in (5, 16):
            tag = name.replace(" ", "-").replace(",", "")
            print(f"notch M {M}, F 1, {name}")
            print("   CFL 0.5, 2 steps :", low(f"{tag}-{M}", *notch(M, 1), 2, **keys))
            print("   CFL 0.5, 20 steps:", low(f"{tag}-{M}-20", *notch(M, 1), 20, **keys))
    for M in (5, 16):
        print(f"control, dt from face states at every step, M {M}, F 1:", face_speed_run(M, 1, 12))


def threshold_runs():
    print("smallest failing M at CFL 0.5: default 1 step | 20 steps || no dispersion 1 step | 20 steps")
    for F in (0.5, 0.75, 1, 2):
        print(f"  F {F}:", threshold(F, 1), "|", threshold(F, 20), "||", threshold(F, 1, **SWE), "|", threshold(F, 20, **SWE))


def natural_runs():
    c = np.sqrt(G * 10)
    print("ordinary data, depth 10 m, default settings, CFL 0.5, 60 steps")
    for F in (0.5, 1, 1.6, 2, 2.5):
        for u, what in ((np.sign(I) * F * c, "rest cell in the middle"), (np.where(I < 0, -1, 1) * F * c, "jump at a face"),
                        (np.tanh(I / 5) * F * c, "tanh(x/5)")):
            print(f"  F {F}, {what}:", low("natural", np.full(N, 10.0), u, 60))
    for F in (1.6, 2, 2.5):
        print(f"  F {F}, jump at a face, CFL 0.12, 250 steps:",
              low("natural", np.full(N, 10.0), np.where(I < 0, -1, 1) * F * c, 250, CFL="0.12"))
    for d in (0.3, 0.1):
        for w in (1, 2, 4):
            h = 10 * (1 - (1 - d) * np.exp(-(I / w) ** 2))
            print(f"  F 1, Gaussian trough to {d}, half width {w}:", low("natural", h, c * np.tanh(I / w), 60))


if __name__ == "__main__":
    groups = {"notch": notch_runs, "threshold": threshold_runs, "natural": natural_runs}
    for g in sys.argv[3:] or groups:
        groups[g]()
