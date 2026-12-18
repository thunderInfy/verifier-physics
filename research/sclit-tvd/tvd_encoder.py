"""Encode existence of an all-grid TVD violation. No solver is used.

Run python3 tvd_encoder.py INPUT.json or python3 tvd_encoder.py --self-test.
Input is a list of records with string ids, rational parameters (including a),
physical flux equal to a*u, a scheme and a tvd_cfl claim. Output rationals
are strings. The lam interval is closed before removing the listed points.

For each fixed admissible real lam the same three real weights act at every
cell. Periodic forward differences commute with this linear update. Summing
the triangle inequality for the updated differences bounds total variation
by the old variation times the sum of absolute weights. On periodic 000111
the differences are opposite unit impulses three places apart. Their two
three-site responses are disjoint, so the bound is attained (even with zero
weights). Thus a strict excess over one witnesses failure on some finite
periodic grid, and only then. No conservation hypothesis is needed. This
argument does not certify arbitrary boundaries, a particular smaller grid,
varying coefficients, nonlinear limiters or state-dependent domains.

Only the specified local states, common lam and fixed rational parameters
are available. Reject products of state-bearing forms and require homogeneous
final updates. Functions and integer exponents must reduce to constants,
with exact rational square roots. Powers bind tighter than unary minus and
associate right. Divisors must be scalar Laurent monomials or a monomial
times a linear factor dividing exactly. Other roots and rational functions
are outside this implementation. Every subexpression must be defined, even
in zero products and zeroth powers (power zero returns one). Only final
weights affine in lam are emitted. The interval constrains signed a*lam.
"""

import argparse
from fractions import Fraction as Q
import json
from math import isqrt
import re


class Unsupported(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise Unsupported(reason)


# Sparse (state name or '', power of lam) -> nonzero rational.
UNIT = ('', 0)
LAM = {('', 1): Q(1)}
CELLS = ('um1', 'u0', 'up1')


def scalar(q):
    return {UNIT: Q(q)} if q else {}


def state(name):
    return {(name, 0): Q(1)}


def constant(p):
    require(not p.keys() - {UNIT}, "expected a rational constant")
    return p.get(UNIT, Q(0))


def add(p, q, sign=1):
    out = p.copy()
    for key, value in q.items():
        out[key] = out.get(key, 0) + sign * value
        if not out[key]:
            del out[key]
    return out


def mul(p, q):
    out = {}
    for (x, i), a in p.items():
        for (y, j), b in q.items():
            require(not (x and y), "nonlinear state product")
            key = (x or y, i + j)
            out[key] = out.get(key, 0) + a*b
    return {k: v for k, v in out.items() if v}


def divide(p, d, excluded):
    require(d, "identically zero denominator")
    require(all(not x for x, i in d), "state-dependent division")
    low = min(i for x, i in d)
    high = max(i for x, i in d)
    require(high - low <= 1, "cannot certify all denominator roots")
    if low:
        excluded.add(Q(0))
    # Strip lam^low. Earlier exclusions also cover any inherited poles.
    rem = {(x, i-low): v for (x, i), v in p.items()}
    a = d['', low]
    if high == low:
        return {k: v/a for k, v in rem.items()}
    b = d['', high]
    excluded.add(-a/b)
    # Divide each Laurent component by a+b*lam from its highest
    # exponent down. Its lowest exponent must be that of the quotient.
    out = {}
    for x in {x for x, i in rem}:
        powers = [i for y, i in rem if y == x]
        for i in range(max(powers), min(powers), -1):
            value = rem.get((x, i), 0) / b
            if value:
                out[x, i-1] = value
                rem[x, i-1] = rem.get((x, i-1), 0) - a*value
        require(not rem[x, min(powers)], "non-Laurent quotient")
    return out


def power(base, n, excluded):
    require(n.denominator == 1, "noninteger exponent")
    n = int(n)
    if n < 0:
        base = divide(scalar(1), base, excluded)
        n = -n
    result = scalar(1)
    while n:
        if n % 2:
            result = mul(result, base)
        n //= 2
        if n:
            base = mul(base, base)
    return result


def function(name, args):
    values = [constant(p) for p in args]
    if name in ('min', 'max') and len(values) >= 2:
        return scalar((min if name == 'min' else max)(values))
    if name == 'abs' and len(values) == 1:
        return scalar(abs(values[0]))
    if name == 'sqrt' and len(values) == 1:
        q = values[0]
        require(q >= 0, "negative radicand")
        root = Q(isqrt(q.numerator), isqrt(q.denominator))
        require(root*root == q, "unproved rational square root")
        return scalar(root)
    raise Unsupported("unknown function or wrong arity: " + name)


NAME = r'[A-Za-z_][A-Za-z_0-9]*'
NUMBER = r'[0-9]+(?:\.[0-9]+)?'
RESERVED = set(CELLS) | {'u', 'uL', 'uR', 'uLL', 'uRR', 'lam',
                          'abs', 'sqrt', 'min', 'max', 'minmod'}


class Parser:
    """Precedence parser evaluating directly into Laurent forms."""

    def __init__(self, source, params, states, excluded, allow_step=True):
        self.tokens = re.findall(f'{NAME}|{NUMBER}|\\S', source) + ['']
        self.pos = 0
        self.env = {k: scalar(v) for k, v in params.items()}
        self.env.update({x: state(x) for x in states})
        if allow_step:
            self.env['lam'] = LAM
        self.excluded = excluded
        self.states = states

    def take(self, expected):
        if self.tokens[self.pos] != expected:
            return False
        self.pos += 1
        return True

    def parse(self):
        p = self.expr()
        require(self.tokens[self.pos] == '', "unexpected trailing token")
        return p

    def expr(self, minimum=0):
        start = self.pos
        if self.take('-'):
            p = mul(scalar(-1), self.expr(3))
        elif self.take('+'):
            p = self.expr(3)
        elif self.take('('):
            p = self.expr()
            require(self.take(')'), "missing closing parenthesis")
        else:
            token = self.tokens[self.pos]
            require(token, "missing operand")
            self.pos += 1
            if re.fullmatch(NUMBER, token):
                p = scalar(Q(token))
            elif token == 'minmod':
                raise Unsupported("nonlinear minmod limiter with wider stencil")
            elif self.take('('):
                args = [self.expr()]
                while self.take(','):
                    args.append(self.expr())
                require(self.take(')'), "malformed function call")
                p = function(token, args)
            else:
                require(token in self.env, "unknown name or unsupported stencil: " + token)
                p = self.env[token]

        precedence = {'+': 1, '-': 1, '*': 2, '/': 2, '^': 3}
        while precedence.get(self.tokens[self.pos], -1) >= minimum:
            op = self.tokens[self.pos]
            self.pos += 1
            middle = self.pos
            rhs = self.expr(precedence[op] + (op != '^'))
            if op in ('+', '-'):
                p = add(p, rhs, 1 if op == '+' else -1)
            elif op == '*':
                p = mul(p, rhs)
            elif op == '/':
                self.check_scalar_source(middle, self.pos)
                p = divide(p, rhs, self.excluded)
            else:
                n = constant(rhs)
                if n < 0:
                    self.check_scalar_source(start, middle-1)
                p = power(p, n, self.excluded)
        return p

    def check_scalar_source(self, start, end):
        # Even cancelled state references in divisors are refused.
        require(not any(t in self.states for t in self.tokens[start:end]),
                "state-dependent division")


def rational(value):
    if type(value) is int:
        return Q(value)
    require(isinstance(value, str) and
            re.fullmatch(r'[+-]?[0-9]+(?:/[0-9]+|\.[0-9]+)?', value),
            "expected exact rational")
    return Q(value)


def literal(q):
    n, d = abs(q.numerator), q.denominator
    term = str(n) if d == 1 else f'(/ {n} {d})'
    return f'(- {term})' if q < 0 else term


def query(left, right, holes, weights):
    lines = ['(set-logic QF_LRA)', '(declare-fun lam () Real)',
             f'(assert (<= {literal(left)} lam))',
             f'(assert (<= lam {literal(right)}))']
    for h in holes:
        lines.append(f'(assert (not (= lam {literal(h)})))')
    terms = []
    for i, (c, m) in enumerate(weights):
        w = f'w{i}'
        lines.append(f'(define-fun {w} () Real (+ {literal(c)} (* {literal(m)} lam)))')
        terms.append(f'(ite (>= {w} 0) {w} (- {w}))')
    lines.extend(['(assert (> (+ ' + ' '.join(terms) + ') 1))', '(check-sat)'])
    return '\n'.join(lines) + '\n'


def translate(row):
    params = {k: rational(v) for k, v in row['params'].items()}
    require(all(re.fullmatch(NAME, k) and k not in RESERVED for k in params),
            "invalid or reserved parameter name")
    a = params.get('a')
    require(a, "missing or zero speed a")
    excluded = set()
    physical = Parser(row['pde_flux'], params, ('u',), excluded, False).parse()
    require(physical == {('u', 0): a}, "physical flux must equal a*u")

    claim = re.fullmatch(r'\s*tvd_cfl\s*\[\s*"([^"]+)"\s*,\s*"([^"]+)"\s*\]\s*',
                         row['claim'])
    require(claim, "expected quoted tvd_cfl interval")
    lo, hi = map(rational, claim.groups())
    require(lo <= hi, "reversed interval")
    left, right = sorted((lo/a, hi/a))

    kind, sep, source = row['scheme'].partition(':')
    kind = kind.strip()
    require(sep and kind in ('update', 'numerical_flux'), "unsupported scheme kind")
    if kind == 'update':
        update = Parser(source, params, CELLS, excluded).parse()
    else:
        flux = Parser(source, params, ('uL', 'uR'), excluded).parse()

        def face(l, r):
            names = {'uL': l, 'uR': r, '': ''}
            return {(names[x], i): v for (x, i), v in flux.items()}

        difference = add(face('u0', 'up1'), face('um1', 'u0'), -1)
        update = add(state('u0'), mul(LAM, difference), -1)

    require(all(x in CELLS for x, i in update), "inhomogeneous update")
    require(all(i in (0, 1) for x, i in update), "non-affine final weight")
    require(left < right or left not in excluded, "empty step domain")
    weights = [(update.get((x, 0), Q(0)), update.get((x, 1), Q(0))) for x in CELLS]
    holes = sorted(excluded)
    return dict(status='supported',
                domain=dict(nu_closed=[str(lo), str(hi)], a=str(a),
                            lam_closed=[str(left), str(right)],
                            excluded_lam=list(map(str, holes))),
                stencil_order=CELLS, coefficient_order=['constant', 'lam'],
                coefficients=[[str(c), str(m)] for c, m in weights],
                sum_identically_one=tuple(map(sum, zip(*weights))) == (1, 0),
                smtlib=query(left, right, holes, weights))


def encode(row):
    try:
        result = translate(row)
    except (ValueError, ZeroDivisionError, RecursionError, TypeError, KeyError,
            AttributeError) as exc:
        result = dict(status='unsupported', reason=str(exc))
    return dict(id=row['id'], **result)


def self_test():
    def trial(source, speed='-2', interval='"0", "1"', physical='a*u'):
        return encode(dict(id='control', params={'a': speed}, pde_flux=physical,
                           scheme=source, claim=f'tvd_cfl [{interval}]'))

    r = trial('numerical_flux: a*(uL+uR)/2-(uR-uL)/(2*lam)')
    assert r['domain']['lam_closed'] == ['-1/2', '0']
    assert r['domain']['excluded_lam'] == ['0']
    assert r['coefficients'] == [['1/2', '-1'], ['0', '0'], ['1/2', '1']]
    assert r['sum_identically_one']
    assert '(assert (not (= lam 0)))' in r['smtlib']
    assert '(<= (- (/ 1 2)) lam)' in r['smtlib']
    r = trial('update: (sqrt(a^2)+max(a,0)+min(abs(a),1)-2^2)*u0 + up1')
    assert r['coefficients'] == [['0', '0'], ['-1', '0'], ['1', '0']]
    assert not r['sum_identically_one']
    r = trial('update: (lam^2-1)/(lam+1)*um1 + 0*(lam^-1)')
    assert r['domain']['excluded_lam'] == ['-1', '0']
    assert r['coefficients'][0] == ['-1', '1']
    assert trial('update: u0', interval='"0", "0"')['status'] == 'supported'
    for result in [trial('update: lam/lam*u0', interval='"0", "0"'),
                   trial('update: u0', physical='a*u+1'),
                   trial('update: u0', speed='0'),
                   trial('numerical_flux: minmod(uR-uL,uL-uLL)'),
                   *(trial('update: '+s) for s in (
                       'u0^2', 'sqrt(2)*u0', 'u0+1', 'u0/u0', 'um2',
                       'lam^2*u0', 'u0/lam', 'u0/(lam^2-2)', 'abs(u0)',
                       'u0/(u0-u0+1)', 'u0 extra', 'u0/0', 'u0^(-1)'))]:
        assert result['status'] == 'unsupported' and result['reason'], result
    print('self-test passed')


def main():
    parser = argparse.ArgumentParser(description='Encode all-grid TVD violations')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--self-test', action='store_true')
    mode.add_argument('input', nargs='?')
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        with open(args.input, encoding='utf-8') as stream:
            rows = json.load(stream, parse_float=str)
        print(json.dumps([encode(row) for row in rows], indent=2))


if __name__ == '__main__':
    main()
