"""Write one standalone C program that shows a failure found by audit.py on the original functions.

    uv run --with pycparser python research/code-audit/repro.py RUNS.json RESULT.json b|c OUT.c

RUNS.json: {"file": FILE.c, "mapping": MAPPING.json, "steps": N, "more"?: [[STEPS, CFL], ...], "controls": [{"name", "file", "mapping", "state"}]}, paths
relative to RUNS.json. The program includes the original files unchanged (functions renamed, so that two files can be
in one program). Part 1 needs no driver: it calls the original functions at the witness. Part 2 is a time-stepping
run with OUR driver: first order, periodic, constant state plus noise of size 1e-6. The controls use the same driver.
The first run has CFL 0.5 on the larger of the true and the stated largest speed. Each run in "more" has its CFL on
the stated largest speed, which is what a solver that trusts its own speeds would use.

    gcc -O2 -ffp-contract=off -w OUT.c -o repro -lm && ./repro
"""
from __future__ import annotations

import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import audit  # noqa: E402
import recheck  # noqa: E402
from physverify.schemes import wavespeeds as ws  # noqa: E402

F = Fraction
TAGS = {"state": "u", "parameters": "p", "left": "ul", "right": "ur"}

DRIVER = r"""
typedef struct {
  const char *name; int n; const double *u, *p; double top; /* top: largest true |speed| at u, from the exact Jacobian */
  void (*flux)(const double *, const double *, double *), (*speeds)(const double *, const double *, double *);
  void (*outer)(const double *, const double *, const double *, double *);
  void (*left)(const double *, const double *, const double *, double *);
  void (*right)(const double *, const double *, const double *, double *);
} Case;

static double determinant(int n, double A[MAX][MAX]) { /* partial pivoting */
  double d = 1;
  for (int c = 0; c < n; c++) {
    int k = c;
    for (int i = c; i < n; i++) if (fabs(A[i][c]) > fabs(A[k][c])) k = i;
    if (A[k][c] == 0) return 0;
    if (k != c) { d = -d; for (int j = 0; j < n; j++) { double t = A[c][j]; A[c][j] = A[k][j]; A[k][j] = t; } }
    d *= A[c][c];
    for (int i = c + 1; i < n; i++) { double q = A[i][c] / A[c][c]; for (int j = c; j < n; j++) A[i][j] -= q * A[c][j]; }
  }
  return d;
}

/* det(x I - A), A by central differences of the original flux */
static double charpoly(const Case *k, double x) {
  double A[MAX][MAX], u[MAX], hi[MAX], lo[MAX];
  for (int j = 0; j < k->n; j++) {
    double h = 1.0 / 8192;
    memcpy(u, k->u, sizeof(double) * k->n);
    u[j] = k->u[j] + h; k->flux(u, k->p, hi);
    u[j] = k->u[j] - h; k->flux(u, k->p, lo);
    for (int i = 0; i < k->n; i++) A[i][j] = (i == j ? x : 0) - (hi[i] - lo[i]) / (2 * h);
  }
  return determinant(k->n, A);
}

/* First-order fluctuation update on a periodic grid. Returns how much the noise grew. */
static double march(const Case *k, int cells, int steps, double cfl, int trust) {
  static double u[1000][MAX], L[1001][MAX], R[1001][MAX];
  double mu[MAX], s[2], stated = 0, start = 0, now = 0;
  unsigned long long seed = 12345;
  k->speeds(k->u, k->p, mu);
  for (int i = 0; i < k->n; i++) stated = fmax(stated, fabs(mu[i]));
  k->outer(k->u, k->u, k->p, s);
  double r = cfl / (trust ? stated : fmax(stated, k->top)); /* dt / dx */
  for (int i = 0; i < cells; i++) for (int j = 0; j < k->n; j++) {
    seed = seed * 6364136223846793005ULL + 1442695040888963407ULL;
    double e = 1e-6 * (2.0 * (double)(seed >> 40) / 16777216.0 - 1.0);
    u[i][j] = k->u[j] + e; start = fmax(start, fabs(e));
  }
  int t = 0;
  for (; t < steps; t++) {
    for (int i = 0; i < cells; i++) {
      int m = (i + cells - 1) % cells;
      k->left(u[m], u[i], k->p, L[i]); k->right(u[m], u[i], k->p, R[i]);
    }
    memcpy(L[cells], L[0], sizeof L[0]);
    now = 0;
    for (int i = 0; i < cells; i++) for (int j = 0; j < k->n; j++) {
      u[i][j] -= r * (R[i][j] + L[i + 1][j]);
      now = fmax(now, fabs(u[i][j] - k->u[j]));
    }
    if (!(now < 1e4 * start)) { t++; break; }
  }
  printf("  %-44s outer speeds [%g, %g]  CFL %.3f with the true largest speed, %.3f with the stated  %d cells, %d steps: "
         "noise times %.3g\n", k->name, s[0], s[1], r * k->top, r * stated, cells, t, now / start);
  return now / start;
}
"""


def number(x) -> str:
    return repr(float(x))


def bind(model, fn, args) -> str:
    """Wrapper body: fill the structs of `fn` from u, p, ul, ur by member name and call it."""
    lines, call = [], []
    out = None
    if model.c.defines or "components" in model.map or not all(p.struct for p in model.c.params(fn)):
        raise audit.Refused(f"{fn}: a program is written only for struct parameters named as in C, without -D options")
    for i, p in enumerate(model.c.params(fn)):
        names = [m for m, _ in p.struct.fields]
        lines.append(f"  {p.struct.name} a{i}; memset(&a{i}, 0, sizeof a{i});")
        call.append(f"&a{i}")
        if not p.const:
            out = i
            continue
        kind = model.map["roles"].get(p.name) or ("state" if names == model.state else
                                                  "parameters" if names == model.params else None)
        if kind:
            order = model.params if kind == "parameters" else model.state
            lines += [f"  a{i}.{m} = {TAGS[kind]}[{order.index(m)}];" for m in names]
    text = f"{fn}({', '.join(call)});"
    if out is None:
        lines.append("  return " + text)
    else:
        lines.append(f"  {text} memcpy(out, &a{out}, sizeof a{out});")
    head = {"flux": "void", "check": "int"}["check" if out is None else "flux"]
    return head, "\n".join(lines)


def wrappers(model, k) -> str:
    one, two = "const double *u, const double *p", "const double *ul, const double *ur, const double *p"
    out = []
    for role in ("flux", "speeds", "interface_speeds", "left", "right", "state_valid", "parameters_valid"):
        check = role.endswith("valid")
        args = one if role in ("flux", "speeds") or check else two
        head, body = bind(model, model.map[role], args)
        out.append(f"static {head} {role}_{k}({args}{'' if check else ', double *out'}) {{\n{body}\n}}")
    return "\n".join(out)


def include(model, k) -> str:
    """The original file with every function name given a suffix, so that two files can be in one program."""
    names = sorted(set(model.c.functions) | {"main"})
    return "\n".join([f"#define {f} {f}_{k}" for f in names] + [f'#include "{model.path}"'])


def undo(model) -> str:
    return "\n".join(f"#undef {f}" for f in sorted(set(model.c.functions) | {"main"}))


def true_speeds(model, state) -> list[float]:
    both = {**state, **{q + t: state[q] for q in model.state for t in ("@L", "@R")}}
    out = []
    for r in ws.real_roots(ws.U.squarefree(ws.characteristic(audit.matrix(model, both)))[1]):
        for _ in range(0 if r.value is not None else 50):
            r.halve()
        out += [float(r.value if r.value is not None else (r.lo + r.hi) / 2)] * r.multiplicity
    return sorted(out)


def write(runs: dict, base: str, result: dict, prop: str) -> str:
    models, cases, text = {}, [], []
    hit = result["properties"][prop]["witness"]

    def load(file, mapping):
        key = os.path.abspath(os.path.join(base, file))
        if key not in models:
            with open(os.path.join(base, mapping)) as f:
                models[key] = (len(models), audit.Model(key, json.load(f)))
        return models[key]

    k, model = load(runs["file"], runs["mapping"])
    state = {q: F(v) for q, v in hit["state"].items()}
    rows = [("the state of the counterexample", k, model, state)]
    rows += [(c["name"], *load(c["file"], c["mapping"]), {q: F(v) for q, v in c["state"].items()})
             for c in runs["controls"]]
    text.append("/* Written by research/code-audit/repro.py. The included files are the originals, unchanged. The driver\n"
                "   (determinant, charpoly, march, main) is ours and is not part of them. */\n"
                "#include <math.h>\n#include <stdio.h>\n#include <string.h>\n#include <stdbool.h>\n"
                f"#define MAX {max(m.n for _, _, m, _ in rows)}")
    for i, m in models.values():
        text += [include(m, i), wrappers(m, i), undo(m)]
    text.append(DRIVER)
    for i, (name, j, m, s) in enumerate(rows):
        text.append(f"static const double u{i}[] = {{{', '.join(number(s[q]) for q in m.state)}}}, "
                    f"p{i}[] = {{{', '.join(number(s[q]) for q in m.params)}}};")
        cases.append(f'  {{"{name}", {m.n}, u{i}, p{i}, {number(max(map(abs, true_speeds(m, s))))}, flux_{j}, speeds_{j}, '
                     f"interface_speeds_{j}, left_{j}, right_{j}}}")
    text.append("static const Case cases[] = {\n" + ",\n".join(cases) + "\n};\n")
    n, x = model.n, F(hit["x"])
    body = ['  const Case *k = &cases[0];', f'  printf("1. No driver. State: {", ".join(f"{q}={v}" for q, v in state.items())}\\n");',
            f'  printf("  the file\'s own checks: state_valid %d, parameters_valid %d\\n", state_valid_{k}(k->u, k->p), '
            f"parameters_valid_{k}(k->u, k->p));"]
    if prop == "b":
        body += [f"  static const double truth[] = {{{', '.join(map(number, true_speeds(model, state)))}}};",
                 f"  double mu[{n}], prod = 1, x = {number(x)};", "  k->speeds(k->u, k->p, mu);",
                 f"  for (int i = 0; i < {n}; i++) for (int j = i + 1; j < {n}; j++) if (mu[j] < mu[i]) "
                 "{ double t = mu[i]; mu[i] = mu[j]; mu[j] = t; }",
                 '  printf("  stated speeds, original function, sorted:");',
                 f'  for (int i = 0; i < {n}; i++) printf(" %.6g", mu[i] + 0.0);',
                 '  printf("\\n  true speeds, exact Jacobian, sorted:      ");',
                 f'  for (int i = 0; i < {n}; i++) printf(" %.6g", truth[i]);',
                 f"  for (int i = 0; i < {n}; i++) prod *= x - mu[i];",
                 '  printf("\\n  at x = %g: det(xI - A) = %.9g with A from the original flux; product of (x - stated speed) = %.9g\\n",'
                 " x, charpoly(k, x), prod + 0.0);"]
    else:
        J = audit.matrix(model, {**state, **{q + t: state[q] for q in model.state for t in ("@L", "@R")}})
        _, v = recheck.eliminate(recheck.shifted(J, x))
        body += [f"  static const double v[] = {{{', '.join(map(number, v))}}};",
                 f"  double s[2], ul[{n}], ur[{n}], L[{n}], R[{n}], e = 1.0 / 1048576, vv = 0, q = 0, x = {number(x)};",
                 "  k->outer(k->u, k->u, k->p, s);",
                 f"  for (int i = 0; i < {n}; i++) {{ ul[i] = k->u[i] - e * v[i] / 2; ur[i] = k->u[i] + e * v[i] / 2; vv += v[i] * v[i]; }}",
                 "  k->left(ul, ur, k->p, L); k->right(ul, ur, k->p, R);",
                 f"  for (int i = 0; i < {n}; i++) q += (R[i] - L[i]) * v[i] / (e * vv);",
                 '  printf("  outer speeds, original function: [%g, %g]; true speed %g is outside\\n", s[0], s[1], x);',
                 '  printf("  numerical viscosity of that wave, from the original fluctuations: %.9g; it must be >= 0, and the "'
                 '\n         "exact upwind value is %.9g\\n", q, fabs(x));']
    body += ['  printf("2. Time stepping with OUR driver (the file has none): first order, periodic, noise of size 1e-6\\n");',
             "  double g, worst;"]
    for steps, cfl, trust in [(runs["steps"], 0.5, 0)] + [(s, c, 1) for s, c in runs.get("more", [])]:
        body += [f'  printf("  -- {steps} steps, CFL {cfl} on the {"stated speed" if trust else "larger of true and stated"}\\n");',
                 f"  g = march(k, 100, {steps}, {cfl}, {trust}); worst = 0;",
                 "  for (int i = 1; i < (int)(sizeof cases / sizeof *cases); i++) "
                 f"worst = fmax(worst, march(&cases[i], 100, {steps}, {cfl}, {trust}));",
                 '  printf("  visible by our rule (more than 1000 times, controls at most 10 times): %s\\n", '
                 'g > 1000 && worst <= 10 ? "yes" : "no");']
    body += ["  return 0;"]
    text.append("int main(void) {\n" + "\n".join(body) + "\n}\n")
    return "\n".join(text)


def main():
    runs, result, prop, target = sys.argv[1:]
    with open(runs) as f, open(result) as g:
        r, res = json.load(f), json.load(g)
    if res["properties"][prop]["verdict"] != "REFUTED" or not res["properties"][prop].get("witness", {}).get("x"):
        sys.exit("no witness of the kind this writer knows")
    text = write(r, os.path.dirname(os.path.abspath(runs)), res, prop)
    with open(target, "w") as f:
        f.write(text)


if __name__ == "__main__":
    main()
