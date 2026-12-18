"""Exact checks for the supplied one-dimensional interface and update problems.

Run
    python3 -B -S check_cases.py nontvd-input.json
    python3 -B -S check_cases.py --self-test

Grammar and limits
------------------
Single claim per spec. Rational strings (signed integer or integer fraction).
Expressions use decimal integers, parameter names, u or uL,uR,lam as appropriate,
parentheses, unary signs, + - * / and ^ with literal exponent 0..12. For F
also allow abs, binary max and sqrt of a syntactic square. Divisors must be
nonzero literals or parameters, or in F, lam or such a factor times lam.
Thus each lam divisor excludes zero even if a numerator vanishes. No other
domain holes are admitted. Small trusted inputs only. Input JSON is assumed
well formed with distinct keys. Unsupported forms or inconclusive certificates
give open. Positivity supports counterexamples only. Searches are finite.

Argument behind the checks
---------------------------
Expand f, eta and the entropy flux q as polynomials in x=u, differentiating
term by term. Equality of coefficients proves compatibility everywhere.
A Hessian with nonnegative coefficients on even powers only is globally
nonnegative. Other Hessians need a negative point or remain unsettled.
The interface is considered only after both tests pass. For point checks
we use exact substitution in the original trees, with v from differentiation.

For the universal interface test choose independent signs and assign x and
x+y to the two magnitudes in either order. These eight closed regions cover
the plane, including all ties and zeros. Here x,y >= 0. With positive CFL c,
write 1/lam=(x+y)/c+h. Both step bounds together say exactly h>=0 for
positive lam. Without a bound use 1/lam=h. Allowing the extra points where
the reciprocal is zero in the polynomial proof is harmless since we prove
a sufficient inequality on a superset. This argument does not require F to
depend on lam. On each region, coefficient signs certify the branch of
abs(P), sqrt(P^2)=abs(P), and max(P,Q)=Q+max(P-Q,0), including ties.
The code substitutes directly into the syntax, forms psi=v*f-q and expands
psi(R)-psi(L)-(v(R)-v(L))*F. Every monomial x^i y^j h^k is nonnegative.
Thus nonnegative residual coefficients suffice, with no division by a state,
jump or Hessian. This is only an interface result. The covering and sign
arguments here are mathematical reasoning, the expansions and coefficient
tests below are executable arithmetic checks. Evidence lists nonzero terms
only, with missing terms zero. Witnesses require strict violation by exact
arithmetic, never inference from a failed sufficient test.
"""
import ast
import itertools
import json
import re
import sys
from fractions import Fraction as Q


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def rational(s):
    need(isinstance(s, str) and re.fullmatch(r'[+-]?[0-9]+(?:/[0-9]+)?', s),
         'expected rational string')
    return Q(s)


class Poly(dict):
    """Sparse exponent triples -> nonzero rational coefficients."""
    def __neg__(self):
        return Poly({m: -a for m, a in self.items()})

    def __add__(self, other):
        out = Poly(self)
        for m, a in other.items():
            out[m] = out.get(m, 0) + a
            if not out[m]:
                del out[m]
        return out

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        out = Poly()
        for (i, j, k), a in self.items():
            for (p, q, r), b in other.items():
                m = i+p, j+q, k+r
                out[m] = out.get(m, 0) + a*b
                if not out[m]:
                    del out[m]
        return out

    def __pow__(self, n):
        out = const(1)
        for _ in range(n):
            out = out * self
        return out

    def derivative(self):
        return Poly({(i-1, 0, 0): i*a for (i, j, k), a in self.items() if i})

    def at(self, z):  # univariate only
        if isinstance(z, Poly):
            return sum((const(a)*z**i for (i, j, k), a in self.items()), Poly())
        return sum((a*z**i for (i, j, k), a in self.items()), Q(0))

    def nonnegative(self):
        return all(a >= 0 for a in self.values())

    def show(self):
        return ' + '.join(str(a) + ''.join(
            '*' + name + ('^'+str(n) if n > 1 else '')
            for name, n in zip('xyh', m) if n)
            for m, a in sorted(self.items(), reverse=True)).replace('+ -', '- ') or '0'


def const(a):
    return Poly({(0, 0, 0): Q(a)}) if a else Poly()


X, Y, H = (Poly({m: Q(1)}) for m in ((1,0,0), (0,1,0), (0,0,1)))
functions = {'abs': 1, 'sqrt': 1, 'max': 2}


def parse(source, params, interface=False):
    """Compile to tuples. Record each division before doing polynomial algebra."""
    need(isinstance(source, str) and re.fullmatch(r'[A-Za-z0-9_ +*/^(),-]+', source)
         and '**' not in source, 'unsupported syntax')
    variables = {'uL', 'uR', 'lam'} if interface else {'u'}

    def visit(t):
        if isinstance(t, ast.Constant) and type(t.value) is int:
            need(ast.get_source_segment(src, t).isdigit(), 'decimal integers only')
            return Q(t.value)
        if isinstance(t, ast.Name):
            need(t.id in variables or t.id in params, 'unknown variable '+t.id)
            return params.get(t.id, t.id)
        if isinstance(t, ast.UnaryOp) and isinstance(t.op, (ast.UAdd, ast.USub)):
            arg = visit(t.operand)
            return arg if isinstance(t.op, ast.UAdd) else ('neg', arg)
        if isinstance(t, ast.BinOp):
            a, b = visit(t.left), visit(t.right)
            if isinstance(t.op, ast.Pow):
                need(isinstance(t.right, ast.Constant) and 0 <= b <= 12, 'bad exponent')
                return ('^', a, int(b))
            if isinstance(t.op, ast.Div):
                step = b == 'lam'
                d = Q(1) if step else b
                if isinstance(b, tuple) and b[0] == '*' and b[2] == 'lam':
                    step, d = True, b[1]
                need(isinstance(d, Q) and d, 'unsupported or zero divisor')
                return ('/lam' if step else '/', a, d)
            return ({ast.Add:'+', ast.Sub:'-', ast.Mult:'*'}[type(t.op)], a, b)
        if interface and isinstance(t, ast.Call) and isinstance(t.func, ast.Name):
            op = t.func.id
            need(functions.get(op) == len(t.args) and not t.keywords, 'bad function')
            args = tuple(map(visit, t.args))
            if op == 'sqrt':
                square = args[0]
                need(isinstance(square, tuple) and square[0] == '^' and square[2] == 2,
                     'sqrt requires a square')
                return ('abs', square[1])
            return (op, *args)
        raise ValueError('unsupported expression')

    src = source.strip().replace('^', '**')
    return visit(ast.parse(src, mode='eval').body)


def substitute(tree, env, symbolic=False):
    def lift(a):
        return const(a) if symbolic else a

    def walk(t):
        if isinstance(t, Q):
            return lift(t)
        if isinstance(t, str):
            need(t in env, 'positive powers of lam outside certificate grammar')
            return env[t]
        op, a, *tail = t
        a = walk(a)
        if op == 'neg':
            return -a
        if op == '^':
            return a ** tail[0]
        if op in ('/', '/lam'):
            d = tail[0]
            if not symbolic:
                return a / (d*env['lam'] if op == '/lam' else d)
            return a * const(1/d) * (env['inverse'] if op == '/lam' else const(1))
        if op == 'abs':
            if not symbolic:
                return abs(a)
            if a.nonnegative():
                return a
            need((-a).nonnegative(), 'unresolved absolute value')
            return -a
        b = walk(tail[0])
        if op == '+':
            return a+b
        if op == '-':
            return a-b
        if op == '*':
            return a*b
        need(op == 'max', 'unknown operator')
        if not symbolic:
            return max(a, b)
        if (a-b).nonnegative():
            return a
        need((b-a).nonnegative(), 'unresolved maximum')
        return b
    return walk(tree)


def point(F, L, R, step):
    return substitute(F, dict(uL=L, uR=R, lam=step))


def positive(bounds, a, f, F):
    need(isinstance(bounds, list) and len(bounds) == 2, "expected two bounds")
    lo, hi = map(rational, bounds)
    need(a > 0 and f == const(a)*X, 'expected positive speed and f=a*u')
    need(lo <= hi, 'empty interval')
    found = False
    for nu in (hi, lo, (lo+hi)/2):
        step = nu/a
        for left, center, right in ((Q(1), Q(0), Q(0)), (Q(0), Q(1), Q(0)),
                                    (Q(0), Q(0), Q(1))):
            try:
                incoming = point(F, left, center, step)
                outgoing = point(F, center, right, step)
            except ZeroDivisionError:
                continue
            found = True
            update = center-step*(outgoing-incoming)
            if update < 0:
                need(lo <= a*step <= hi and min(left, center, right) >= 0,
                     'bad update witness')
                return dict(status='fails', reason='negative update', a=a,
                            bounds=[lo, hi], lam=step, nu=a*step, um1=left,
                            u0=center, up1=right, F_left=incoming,
                            F_right=outgoing, update=update)
    need(found, 'empty defined step domain')
    return dict(status='open', reason='no negative basis update found')


def pair_check(f, v, dq):
    dd, df = v.derivative(), f.derivative()
    gap = dq-v*df
    proof = dict(v=v.show(), eta_second=dd.show(), q_prime=dq.show(),
                 v_times_f_prime=(v*df).show())
    failures = {}
    # A nonzero polynomial of degree n cannot vanish at n+1 distinct points.
    for i in range(max(3, 1+max((m[0] for m in gap), default=0))):
        w = Q(i-1)
        if dd.at(w) < 0:
            failures.setdefault('convexity', dict(w=w, eta_second=dd.at(w)))
        if dq.at(w) != v.at(w)*df.at(w):
            failures.setdefault('compatibility', dict(w=w, q_prime=dq.at(w),
                eta_prime=v.at(w), f_prime=df.at(w), product=v.at(w)*df.at(w)))
    if failures:
        return proof, dict(status='invalid_pair', reason=', '.join(failures),
                           violations=failures)
    need(not gap and dd.nonnegative() and all(i%2 == 0 for i,j,k in dd),
         'unsettled entropy pair')
    return proof, None


def entropy(claim, params, flux, f, F):
    need(set(claim) <= {'eta','q','cfl'}, 'unsupported entropy fields')
    c = rational(claim['cfl']) if 'cfl' in claim else None
    eta, q = (parse(claim[k], params) for k in ('eta','q'))
    v = substitute(eta, {'u': X}, True).derivative()
    entropy_flux = substitute(q, {'u': X}, True)
    proof, invalid = pair_check(f, v, entropy_flux.derivative())
    if invalid:
        return dict(pair=proof, **invalid)
    need(c is None or c > 0, 'only positive CFL bounds supported')
    psi = v*f-entropy_flux
    evidence = dict(pair=proof, psi=psi.show(), cfl=c)
    step = c if c is not None else Q(1)

    def potential(z):
        return v.at(z)*substitute(flux, {'u': z})-substitute(q, {'u': z})

    for L, R in itertools.permutations(map(Q, [-1, 0, 1, '9/10', '-9/10']), 2):
        need(step > 0 and (c is None or step*max(abs(L),abs(R)) <= c),
             'bad interface witness')
        value = point(F, L, R, step)
        jump = v.at(R)-v.at(L)
        diff = potential(R)-potential(L)
        residual = diff-jump*value
        if residual < 0:
            return dict(evidence, status='fails', reason='negative interface residual',
                        lam=step, L=L, R=R, F=value, delta_v=jump, delta_psi=diff,
                        residual=residual, step_max=step*max(abs(L),abs(R)))

    inverse = H if c is None else H+(X+Y)*const(1/c)
    regions = {}
    for A, B in ((X, X+Y), (X+Y, X)):
        for L, R in itertools.product((A,-A), (B,-B)):
            env = dict(uL=L, uR=R, inverse=inverse)
            value = substitute(F, env, True)
            residual = psi.at(R)-psi.at(L)-(v.at(R)-v.at(L))*value
            need(residual.nonnegative(), 'mixed residual coefficients or negative term')
            regions[L.show()+', '+R.show()] = residual.show()
    return dict(evidence, status='holds', inverse_lam=inverse.show(),
                reason='nonnegative coefficients on all eight regions, x,y,h >= 0',
                residual_by_L_R=regions)


def decide(spec):
    need(set(spec) == {'params','pde','scheme','claims'} and
         set(spec['pde']) == {'flux'} and set(spec['scheme']) == {'numerical_flux'},
         'unsupported spec shape')
    params = {k:rational(s) for k,s in spec['params'].items()}
    need(all(re.fullmatch('[A-Za-z][A-Za-z0-9_]*', k) for k in params)
         and not params.keys() & ({'u','uL','uR','lam'} | functions.keys()),
         'bad or reserved parameter')
    flux = parse(spec['pde']['flux'], params)
    F = parse(spec['scheme']['numerical_flux'], params, True)
    f = substitute(flux, {'u': X}, True)
    claims = spec['claims']
    if set(claims) == {'positive_cfl'}:
        return positive(claims['positive_cfl'], params['a'], f, F)
    need(set(claims) == {'entropy_stability'}, 'unsupported claim')
    return entropy(claims['entropy_stability'], params, flux, f, F)


def record(row):
    try:
        return dict(id=row['id'], **decide(row['spec']))
    except (ValueError, SyntaxError, KeyError, TypeError, AttributeError,
            ArithmeticError, RecursionError) as exc:
        return dict(id=row.get('id') if isinstance(row, dict) else None,
                    status='open', reason=type(exc).__name__+' '+str(exc))


def self_test():
    pair = dict(eta='u^4/4', q='u^5/5', cfl='1')
    spec = dict(params={'q':'1/5'}, pde=dict(flux='u^2/2'), scheme={},
                claims=dict(entropy_stability=pair))

    def check(formula, expected, key='test'):
        spec['scheme']['numerical_flux'] = formula
        result = record(dict(id=key, spec=spec))
        need(result.pop('id') == key and result['status'] == expected, str(result))
        return result

    F = '(uL^2+uR^2)/4-q*(uR-uL)/(2*lam)'
    proof = check(F, 'holds')
    spec['params'] = {'weight':'1/5'}
    F = F.replace('q', 'weight')
    need(check(F, 'holds', 'renamed') == proof, 'renaming changed evidence')
    pair['cfl'] = '101/100'
    check(F, 'fails')
    del pair['cfl']
    split = '((uL+sqrt(uL^2))/2)^2/2+((uR-abs(uR))/2)^2/2'
    check(split, 'holds')
    check(split.replace('+((uR', '-((uR'), 'fails')
    check(F.replace('2*lam', '2') + '+1/(uL-uL)', 'open')
    pair['q'] = 'u^5/5+u'
    check(F, 'invalid_pair')
    pair.update(q='-u^5/5', eta='-u^4/4')
    check(F, 'invalid_pair')
    pair.update(q='u^5/5', eta='u^4/4')
    check('sqrt(uL)', 'open')
    check('uL/uL', 'open')
    check('abs(uL)+unknown', 'open')
    spec.update(params={'a':'2'}, pde=dict(flux='a*u'),
                claims=dict(positive_cfl=['0','0']))
    excluded = check('a*uL+0/lam', 'open')
    need('empty defined step domain' in excluded['reason'], 'lost zero exclusion')
    check('a*uL+lam/lam', 'open')
    spec['claims']['positive_cfl'][1] = '2'
    check('a*uL+lam/lam', 'fails')
    print('self-test passed')


if __name__ == '__main__':
    if sys.argv[1:] == ['--self-test']:
        self_test()
    else:
        with open(sys.argv[1], encoding='utf-8') as source:
            print(json.dumps([record(row) for row in json.load(source)],
                             default=str, indent=2))
