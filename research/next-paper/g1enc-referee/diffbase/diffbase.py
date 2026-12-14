"""Compare PhysVerify v2 certificate statements with the selected JSON claims.

Checks the layout, dimensions, all occurrences of the certificate arguments,
named definitions, decoded formulas and the six library theorem patterns.
Uses sparse exact rational functions, treating elementary functions as formal
atoms. Composes simultaneous steps and compares ordered kernel instructions.
Checks isPoly and variable scope for R, without deriving the drift or checking
proofs, nonemptiness, differentiability or physical admissibility.

This is a parser for the printed dialect, not a Lean elaborator. The meaning
checks assume the supplied library and its binder names. Equivalent reformulations
of theorems, transcendental identities and general logical implications between
domains are outside its scope. Domain comparison is by individual normalized
atoms. Rational identities assume nonzero denominators, with a conservative
check for changed potential singularities. Dimensions use L M T I Θ N J.
The example bundle yielded four matches and one mismatch in the Ld denominator.
"""
import argparse
import json
import re
import sys
from fractions import Fraction as Q
from pathlib import Path
from difflib import SequenceMatcher

sys.setrecursionlimit(12000)
WRONG, WEAK, STRONG, COS = ('wrong claim', 'weaker than claimed',
                            'stronger than claimed', 'cosmetic')
DEL, MOM = 'del_equations', 'discrete_momentum_conserved'
UPD, ORD = 'update_conserves', 'update_conserves_order_p'
BINARY = {'add': '+', 'sub': '-', 'mul': '*', 'div': '/'}
FUN = ('sqrt', 'sin', 'cos', 'exp', 'log')
REL = {'≤': '<=', '≥': '>=', '≠': '!=', '==': '=', '<': '<', '>': '>',
       '=': '=', '!=': '!=', '<=': '<=', '>=': '>='}
FLIP = dict(zip(('<','<=','>','>=','=','!='), ('>','>=','<','<=','=','!=')))
TOKEN = re.compile(r'⟦[^⟧]*⟧|(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?|'
                   r'\.?[A-Za-z_]\w*(?:\.\w+)*|:=|=>|<=|>=|!=|==|\*\*|\S')

def require(test, msg):
    if not test:
        raise ValueError(msg)

def lit(q):
    return ('lit', Q(q))

def show(e):
    op, *a = e
    if op in ('var', 'lit'):
        return str(a[0])
    if op == 'pi':
        return op
    x = show(a[0])
    if op in BINARY:
        return f'({x} {BINARY[op]} {show(a[1])})'
    if op in ('powi', 'rpow'):
        exponent = str(a[1]) if op=='powi' else f'({a[1]})'
        return f'({x}^{exponent})'
    return f'{op}({x})'

def piece(fn, a, b=None):
    if fn == 'abs':
        require(b is None, 'abs arity')
        return ('sqrt', ('powi', a, 2))
    require(b is not None, fn+' arity')
    if fn == 'minmod':
        return ('add', piece('max',lit(0),piece('min',a,b)),
                piece('min',lit(0),piece('max',a,b)))
    return ('div', ('add' if fn=='max' else 'sub', ('add',a,b),
                    piece('abs',('sub',a,b))), lit(2))

class Reader:
    def __init__(self, s, names=()):
        self.s, self.names = s, names
        self.t = list(TOKEN.finditer(s))
        self.i = 0
        self.items = {}

    def pos(self):
        return self.t[self.i].start() if self.i<len(self.t) else len(self.s)

    def peek(self):
        return self.t[self.i][0] if self.i<len(self.t) else ''

    def eat(self, t):
        if self.peek()==t:
            self.i += 1
            return True
        return False

    def take(self, want=None):
        t = self.peek()
        require(t and (want is None or t==want),
                f'expected {want or "token"}, got {t[:70]!r} at offset {self.pos()}')
        self.i += 1
        return t

    def need(self, s):
        for t in TOKEN.findall(s):
            self.take(t)

    def end(self):
        require(not self.peek(), 'unparsed text '+self.s[self.pos():self.pos()+80])

    def number(self, ratio=False):
        if self.eat('('):
            q = self.number(True)
            self.take(')')
        else:
            sign = -1 if self.eat('-') else 1
            q = sign*Q(self.take())
        if ratio and self.eat(':'):
            require(self.take() in ('ℚ','ℤ','ℕ','ℝ'), 'numeric type')
        if ratio and self.eat('/'):
            q /= self.number()
        return q

    def natural(self):
        t = self.take()
        require(t.isdigit(), 'expected natural number, got '+t[:60])
        return int(t)

    def infix(self, env, prec=0):
        t = self.take()
        if t in ('+','-'):
            e = self.infix(env, 3)
            if t=='-':
                e = ('neg', e)
        elif t=='(':
            e = self.infix(env)
            self.take(')')
        elif re.match(r'[\d.]',t):
            e = lit(t)
        elif t=='pi':
            e = ('pi',)
        elif self.eat('('):
            a = self.infix(env)
            b = self.infix(env) if self.eat(',') else None
            self.take(')')
            if t in ('min','max','abs','minmod'):
                e = piece(t,a,b)
            else:
                require(t in FUN and b is None, 'unknown function or arity '+t)
                e = (t,a)
        else:
            require(t in env, 'unknown symbol '+t)
            e = env[t]
        if self.eat('^') or self.eat('**'):
            q = self.number()
            e = ('powi',e,int(q)) if q.denominator==1 else ('rpow',e,q)
        for_op = {'+':(1,'add'), '-':(1,'sub'), '*':(2,'mul'), '/':(2,'div')}
        while self.peek() in for_op:
            level, op = for_op[self.peek()]
            if level<prec:
                break
            self.take()
            e = (op, e, self.infix(env, level+1))
        return e

    def expr(self):
        if self.peek().startswith('⟦'):
            return formula(self.take()[1:-1], variables(self.names))
        if self.eat('('):
            e = self.expr()
            self.take(')')
            return e
        t = self.take()
        require(t.startswith(('.', 'Expr.')), 'expected Expr, got '+t)
        op = t.split('.')[-1]
        if op=='var':
            i = self.natural()
            return ('var',self.names[i] if i<len(self.names) else f'index[{i}]')
        if op=='lit':
            return lit(self.number())
        if op=='pi':
            return (op,)
        if op in BINARY:
            return (op,self.expr(),self.expr())
        if op in ('powi','rpow'):
            a,q = self.expr(), self.number()
            if op=='powi':
                require(q.denominator==1, 'noninteger powi')
                q = int(q)
            return (op,a,q)
        if op=='app':
            op = self.take().split('.')[-1]
            require(op in FUN[1:], 'unknown Fn '+op)
        require(op in ('neg',)+FUN, 'unknown Expr '+op)
        return (op,self.expr())

    def seq(self, item, record=True):
        self.take('[')
        result = []
        if not self.eat(']'):
            while True:
                if record:
                    self.items[len(result)] = self.pos()
                result.append(item())
                if self.eat(']'):
                    break
                self.take(',')
        return tuple(result)

    def pair(self, law):
        self.need('( ⟨' if law else '(')
        a = self.expr() if law else self.natural()
        self.take(',')
        b = self.expr()
        self.need('⟩ : Law )' if law else ')')
        return (a,b)

    def domain(self):
        self.take('fun')
        v = self.take()
        self.need(': ℕ → ℝ =>')
        def side():
            if self.eat('Expr.eval'):
                self.take(v)
                return self.expr()
            return lit(self.number())
        def conj():
            result = []
            while True:
                if self.eat('('):
                    result.extend(conj())
                    self.take(')')
                elif self.eat('True'):
                    pass
                elif self.eat('False'):
                    result.append((lit(0),'!=',lit(0)))
                else:
                    pos = self.pos()
                    a = side()
                    op = REL[self.take()]
                    result.append((a,op,side()))
                    self.items[result[-1]] = pos
                if not self.eat('∧'):
                    return tuple(result)
        return conj()

    def value(self, key):
        if key in ('J','R','Ld'):
            return self.expr()
        if key in ('n','hi','p'):
            return self.natural()
        if self.eat('('):
            a = self.value(key)
            if self.eat(':'):
                self.need(TYPES[key])
            self.take(')')
            return a
        if key=='D':
            return self.domain()
        if key=='ctx':
            def vector():
                self.take('!')
                return self.seq(self.number,False)
            return self.seq(vector)
        if key=='Phi':
            return self.seq(self.expr)
        require(key in ('P','cs'), 'unknown piece '+key)
        return self.seq(lambda:self.pair(key=='cs'))

TYPES = dict(J='Expr', Ld='Expr', R='Expr', n='ℕ', hi='ℕ', p='ℕ',
             D='(ℕ → ℝ) → Prop', ctx='List Dim', P='Prog', Phi='List Expr', cs='List Law')

def variables(names):
    return {x:('var',x) for x in names}

def formula(s, env):
    r = Reader(str(s))
    e = r.infix(env)
    r.end()
    return e

def walk(e):
    yield e
    for x in e[1:]:
        if isinstance(x,tuple):
            yield from walk(x)

# A monomial is a sorted tuple of indeterminates, repeated by multiplicity.
ONE = {():Q(1)}

def add(a,b,sign=1):
    c = a.copy()
    for m,v in b.items():
        c[m] = c.get(m,0)+sign*v
        if not c[m]:
            del c[m]
    return c

def mul(a,b):
    require(len(a)*len(b)<2000000, 'polynomial product too large')
    c = {}
    for m,u in a.items():
        for n,v in b.items():
            k = tuple(sorted(m+n))
            c[k] = c.get(k,0)+u*v
    return {m:v for m,v in c.items() if v}

def power(a,n):
    require(n<=4096,'exponent too large')
    p = ONE
    while n:
        if n%2:
            p = mul(p,a)
        n //= 2
        if n:
            a = mul(a,a)
    return p

def scale_key(a, v):
    return tuple((m,q/v) for m,q in sorted(a.items()))

def fraction(e, holes):
    op = e[0]
    if op=='lit':
        return ({():e[1]} if e[1] else {}), ONE
    if op in ('var','pi'):
        return {(show(e),):Q(1)}, ONE
    a,b = fraction(e[1],holes)
    if op=='neg':
        return add({},a,-1), b
    if op in ('add','sub','mul','div'):
        c,d = fraction(e[2],holes)
        if op in ('add','sub'):
            s = 1 if op=='add' else -1
            if b==d:
                return add(a,c,s), b
            return add(mul(a,d),mul(c,b),s), mul(b,d)
        if op=='div':
            guard(c,holes)
            c,d = d,c
        return mul(a,c),mul(b,d)
    if op=='powi':
        n = e[2]
        if n<0:
            guard(a,holes)
            a,b,n = b,a,-n
        return power(a,n),power(b,n)
    v = b[min(b)]
    atom = repr((op,scale_key(a,v),scale_key(b,v),e[2:]))
    return {(atom,):Q(1)},ONE

def guard(a,holes):
    require(a, 'identically zero divisor')
    if len(a)==1:
        holes.update(next(iter(a)))
    else:
        holes.add(scale_key(a,a[min(a)]))

def describe_diff(a,b):
    if a[0]==b[0]:
        changes = [(x,y) for x,y in zip(a[1:],b[1:]) if x!=y]
        if len(changes)==1 and isinstance(changes[0][0],tuple):
            x,y = changes[0]
            if x[0]==y[0] and x[0] not in ('lit','var'):
                return describe_diff(x,y)
    return f'expected {show(a)[:240]}, found {show(b)[:240]}'

def atom_text(atom):
    a,op,b = atom
    return f'{show(a)} {op} {show(b)}'

def atom_key(atom):
    """Normalize to f relation threshold with first nonconstant coefficient 1."""
    x,op,y = atom
    holes = set()
    a,b = fraction(('sub',x,y),holes)
    if b.keys()!={()}:
        # Keep orientation for ordered comparisons with unknown denominator sign.
        v = b[min(b)]
        k = (scale_key(a,v),scale_key(b,v))
        if op in ('>','>='):
            k = (scale_key(a,-v),k[1])
            op = FLIP[op]
        return ('ratio',k,frozenset(holes)),op,Q(0)
    a = a.copy()
    c = a.pop((),Q(0))
    v = a[min(a)] if a else b[()]
    if v*b[()]<0:
        op = FLIP[op]
    return ('poly',scale_key(a,v),frozenset(holes)),op,-c/v

def bound_change(old,new):
    # Test the two one-dimensional predicates on all cells of their breakpoints.
    _,o,x = old
    _,p,y = new
    def accepted(op,t):
        return {z for z in (min(x,y)-1,x,(x+y)/2,y,max(x,y)+1)
                if {'>':z>t,'>=':z>=t,'<':z<t,'<=':z<=t,'=':z==t,'!=':z!=t}[op]}
    a,b = accepted(o,x),accepted(p,y)
    return WEAK if b<a else STRONG if a<b else WRONG

def dimension(s):
    vec = [0]*7
    for t in s.split():
        if t=='1':
            continue
        base,_,exp = t.partition('^')
        vec['L M T I Θ N J'.split().index(base)] += int(exp or 1)
    return tuple(vec)

def derived(e,dims):
    op = e[0]
    if op=='var':
        return dims[e[1]]
    if op in ('lit','pi','rpow')+FUN[1:]:
        return (0,)*7
    a = derived(e[1],dims)
    if op in ('mul','div'):
        return tuple(x+(1 if op=='mul' else -1)*y for x,y in zip(a,derived(e[2],dims)))
    if op in ('sqrt','powi'):
        return tuple(x*(Q(1,2) if op=='sqrt' else e[2]) for x in a)
    return a

def expected(spec,claim):
    layer,kind = spec['kind'],claim['claim']
    discrete = layer=='variational'
    kernel = layer=='kernel'
    require((discrete and kind in (DEL,MOM)) or
            (layer in ('update_map','kernel') and kind in (UPD,ORD)),
            f'unsupported layer or claim {layer} / {kind}')
    state = spec['coordinates' if discrete else 'state']
    symbols = spec['symbols']
    params = sorted(set(symbols)-set(state))
    base = ([(f'{x}_{j}',x) for j in range(3) for x in state] if discrete
            else [(x,x) for x in state])
    dims = {x:dimension(symbols[y]['dim']) for x,y in base+[(p,p) for p in params]}
    names = list(dims)
    require(len(names)==len(base)+len(params) and 'h' in params,'invalid layout')
    env = variables(names)
    result = {'n':len(state)}
    atoms = []
    for s in list(spec.get('domain',[]))+['h > 0']:
        r = Reader(s)
        a = r.infix(env)
        op = REL[r.take()]
        atoms.append((a,op,r.infix(env)))
        r.end()
    result['D'] = tuple(atoms)
    if kind!=DEL:
        result['J'] = formula(claim['quantity'],env)
    if kind==ORD:
        result.update(hi=names.index('h'),p=claim['p'],R=None)
    if discrete:
        result['Ld'] = formula(spec['discrete_lagrangian'],env)
        if kind==DEL:
            result['cs'] = tuple(tuple(formula(law[k],env) for k in ('lhs','rhs'))
                                 for law in claim['update'])
    elif kernel:
        program = []
        for inst in spec['program']:
            x = inst['set']
            require(x not in params,'assignment to parameter '+x)
            e = formula(inst['to'],env)
            if x not in env:
                names.append(x)
                dims[x] = derived(e,dims)
                env[x] = ('var',x)
            program.append((names.index(x),e))
        result['P'] = tuple(program)
    else:
        steps = spec['update']
        for step in ([steps] if isinstance(steps,dict) else steps):
            require(set(step)<=set(state),'invalid update target')
            env.update({x:formula(s,env) for x,s in step.items()})
        result['Phi'] = tuple(env[x] for x in state)
    result['ctx'] = tuple(dims[x] for x in names)
    return names,result

# Argument order and theorem conclusions transcribed from Discrete, Kernel,
# Update and UpdateOrder. The order identity is a projection of OrderVerified.
ARGS = {'DELVerified':'n Ld D cs', 'DMomentumVerified':'n Ld D J',
        'KernelVerified':'P D J','UpdateVerified':'Phi D J',
        'KernelOrderVerified':'P D J R hi p','UpdateOrderVerified':'Phi D J R hi p'}

def meaning(kind,kernel):
    if kind==DEL:
        return 'DELVerified','del_verified_meaning','''∀ (q : ℕ → ℕ → ℝ) (p : ℕ → ℝ) (k : ℕ),
        D (stepEnv n q p k) → ((∀ i < n, realDEL n i Ld q p k = 0) ↔ Claims cs (stepEnv n q p k))'''
    if kind==MOM:
        return 'DMomentumVerified','dmomentum_meaning','''∀ (q : ℕ → ℕ → ℝ) (p : ℕ → ℝ) (N : ℕ),
        (∀ k < N, D (stepEnv n q p k)) → (∀ k < N, ∀ i < n, realDEL n i Ld q p k = 0) →
        J.eval (stepEnv n q p N) = J.eval (stepEnv n q p 0)'''
    name = 'Kernel' if kernel else 'Update'
    f = 'exec P' if kernel else 'updateStep Phi'
    if kind==UPD:
        return name+'Verified',name.lower()+'_conserves_meaning',f'''∀ z : ℕ → ℕ → ℝ,
        (∀ k, z (k + 1) = {f} (z k)) → ∀ N : ℕ, (∀ k < N, D (z k)) → J.eval (z N) = J.eval (z 0)'''
    return name+'OrderVerified',name.lower()+'_order_meaning',f'''
    (∀ (S : Set (ℕ → ℝ)) (M : ℝ), (∀ env ∈ S, D env → |R.eval env| ≤ M) →
      ∀ env ∈ S, D env → |J.eval ({f} env) - J.eval env| ≤ M * |env hi| ^ (p + 1)) ∧
    (∀ K : Set (ℕ → ℝ), IsCompact K →
      ∃ M, ∀ env ∈ K, D env → |drift ({f}) J env| ≤ M * |env hi| ^ (p + 1))'''

def body(s):
    m = re.match(r'\s*def\s+\w+\s*:\s*Prop\s*:=\s*',s)
    require(m,'expected def ... : Prop :=')
    return s[m.end():],m.end()

def uncomment(s):
    return re.sub(r'--[^\n]*',lambda m:' '*len(m[0]),s)

def short(s):
    return s if len(s)<=450 else s[:225]+' … '+s[-215:]

class Review:
    def __init__(self,path,root):
        self.path,self.root = path,root
        self.unit = dict(tag=path.stem,spec='',claim_index=0,kind='',
                         encoding='match',meaning='match',verdict='match',issues=[],notes='')
        self.source = ''
        self.quotes = {}
        self.at = 0
        self.stage = 'header'
        self.seen = set()
        self.actual = {}
        self.named = {}
        self.locations = {}
        self.items = {}

    def issue(self,key,msg,severity=WRONG,part='encoding',unclear=False,pos=None):
        status = 'unclear' if unclear else 'mismatch'
        if self.unit[part]!='mismatch':
            self.unit[part] = status
        if self.unit['verdict']!='mismatch':
            self.unit['verdict'] = status
        if pos is None:
            pos = self.at
        line = self.source.count('\n',0,pos)+1
        start = self.source.rfind('\n',0,pos)+1
        end = self.source.find('\n',pos)
        text = self.source[start:end if end>=0 else None]
        if len(text)>450:
            text = text[max(0,pos-start-55):pos-start+380]
        quote = self.quotes.get(key,self.quotes.get('claim','claims'))
        self.unit['issues'].append(dict(part=part,severity=severity,what=self.stage+' '+msg,
            spec_quote=self.unit['spec']+' '+quote,
            lean_quote=f'{self.path.relative_to(self.root)}:{line} {text.strip()}'))

    def failure(self,exc,part='encoding'):
        self.issue('claim',f'parse failure ({type(exc).__name__}) {str(exc)[:200]}',
                   part=part,unclear=True)

    def setup(self):
        self.source = self.path.read_text(encoding='utf8')
        m = re.search(r'spec:\s*(specs/(?:variational|kernels)/[\w.-]+\.json),\s*claims\[(\d+)\],\s*claim kind\s*\x60(\w+)\x60',self.source)
        require(m,'missing spec or claim header')
        path,num,header_kind = m.groups()
        i = int(num)
        self.unit.update(spec=path,claim_index=i,kind=header_kind)
        self.at = m.start()
        spec = json.loads((self.root/'common'/path).read_text(encoding='utf8'))
        claim = spec['claims'][i]
        self.kind = kind = claim['claim']
        self.unit['kind'] = kind
        self.kernel = spec['kind']=='kernel'
        def quoted(key,val):
            return key+' '+json.dumps(val,ensure_ascii=False)
        self.quotes['claim'] = quoted(f'claims[{i}]',claim)
        for key,field in [('Ld','discrete_lagrangian'),('Phi','update'),('P','program'),
                          ('ctx','symbols'),('n','coordinates' if 'coordinates' in spec else 'state')]:
            if field in spec:
                self.quotes[key] = quoted(field,spec[field])
        self.quotes['hi'] = self.quotes['ctx']
        if 'p' in claim:
            self.quotes['p'] = quoted(f'claims[{i}].p',claim['p'])
        self.quotes['D'] = quoted('domain',spec.get('domain',[]))+' plus implicit h > 0'
        if kind!=header_kind:
            self.issue('claim',f'claim kind {header_kind} disagrees with {kind}')
        self.names,self.want = expected(spec,claim)
        self.pred,self.theorem,self.conclusion = meaning(kind,self.kernel)
        self.temps = {self.names[i] for i,_ in self.want.get('P',()) if i>=self.want['n']}
        self.nonzero = set()
        for atom in self.want['D']:
            k,op,t = atom_key(atom)
            if op in ('>','<','!=') and not t and k[0]=='poly' and len(k[1])==1:
                self.nonzero.update(k[1][0][0])
        markers = list(re.finditer(r'(?m)^(?:--\s*([123])\.|/-!\s*(4)\.).*$',self.source))
        require([a[1] or a[2] for a in markers]==list('1234'),'missing or unordered part markers')
        self.sections = [(self.source[a.end():b],a.end(),a[0]) for a,b in
                         zip(markers,[m.start() for m in markers[1:]]+[len(self.source)])]
        header = self.source[:markers[0].start()]
        rows = list(re.finditer(r'(?m)^[ \t]*(\d+)\s*↦\s*(\w+)\s*:[ \t]*(.*)$',header))
        if len(rows)!=len(self.names):
            self.issue('ctx',f'layout has {len(rows)} rows, expected {len(self.names)}',COS)
        for j,row in enumerate(rows):
            self.at = row.start()
            if j>=len(self.names):
                break
            if int(row[1])!=j or row[2]!=self.names[j]:
                self.issue('ctx',f'layout index {j} should name {self.names[j]}',COS)
            try:
                if dimension(row[3])!=self.want['ctx'][j]:
                    self.issue('ctx',f'layout dimension for {self.names[j]} disagrees with symbols',COS)
            except Exception as exc:
                self.failure(exc)

    def domain(self,got):
        old = {atom_key(a):a for a in self.want['D']}
        new = {atom_key(a):a for a in got}
        missing = [k for k in old if k not in new]
        extra = [k for k in new if k not in old]
        for k in missing:
            candidates = [v for v in extra if v[0]==k[0]]
            if candidates:
                v = min(candidates,key=lambda z:(z[1]!=k[1],abs(z[2]-k[2])))
                extra.remove(v)
                self.issue('D',f'D changed {atom_text(old[k])} to {atom_text(new[v])}',bound_change(k,v),
                           pos=self.items.get(new[v]))
            else:
                self.issue('D','D dropped '+atom_text(old[k]),STRONG)
        for k in extra:
            self.issue('D','D added '+atom_text(new[k]),WEAK,pos=self.items.get(new[k]))

    def expression(self,key,label,want,got,allowed):
        bad = sorted({e[1] for e in walk(got) if e[0]=='var' and e[1] not in allowed})
        if bad:
            self.issue(key,label+' uses out-of-scope '+', '.join(bad))
        if want==got:
            return
        h1,h2 = set(),set()
        a,b = fraction(want,h1)
        c,d = fraction(got,h2)
        if mul(a,d)!=mul(c,b):
            self.issue(key,label+' differs, '+describe_diff(want,got))
        elif (h1^h2)-self.nonzero:
            self.issue(key,label+' has different divisor conditions, '+describe_diff(want,got),
                       unclear=True)

    def read_check(self,r,key,offset):
        self.at = offset+r.pos()
        r.items.clear()
        got = r.value(key)
        self.items = {i:offset+pos for i,pos in r.items.items()}
        if key in self.want:
            self.check(key,got)
        return got

    def check(self,key,got):
        # Report repeated copies of the same discrepancy once, preferring part 1.
        if (key,got) in self.seen:
            return
        self.seen.add((key,got))
        want = self.want[key]
        allowed = set(self.names)-self.temps
        if key in ('n','hi','p'):
            if got!=want:
                severity = (WEAK if got<want else STRONG) if key=='p' else WRONG
                label = 'hi (index of h)' if key=='hi' else key
                self.issue(key,f'{label} expected {want}, found {got}',severity)
        elif key=='D':
            self.domain(got)
        elif key=='R':
            # The infix decoder uses division even for a single rational literal.
            if self.stage!='part 4':
                for e in walk(got):
                    if e[0] not in ('lit','var','neg','add','sub','mul','powi') or (e[0]=='powi' and e[2]<0):
                        self.issue(key,'R fails Expr.isPoly at '+show(e)[:120])
                        break
            if 'R' in self.actual:
                self.expression(key,'R against certificate',self.actual['R'],got,allowed)
            else:
                self.expression(key,'R',got,got,allowed)
        elif key in ('J','Ld'):
            if self.kind in (DEL,MOM):
                n = self.want['n']
                allowed -= set(self.names[2*n:3*n])
            self.expression(key,key,want,got,allowed)
        else:
            if len(want)!=len(got):
                self.issue(key,f'{key} length expected {len(want)}, found {len(got)}')
            for i,(x,y) in enumerate(zip(want,got)):
                self.at = self.items.get(i,self.at)
                label = f'{key}[{i}]'
                if key=='ctx':
                    if x!=y:
                        self.issue(key,f'{label} dimension of {self.names[i]} expected {x}, found {tuple(map(str,y))}',COS)
                elif key=='P':
                    target = self.names[x[0]]
                    if x[0]!=y[0]:
                        name = self.names[y[0]] if y[0]<len(self.names) else 'outside layout'
                        self.issue(key,f'{label} target expected {target} ({x[0]}), found {name} ({y[0]})')
                    self.expression(key,label+' rhs for '+target,x[1],y[1],allowed)
                    allowed.add(target)
                elif key=='cs':
                    for side,u,v in zip(('lhs','rhs'),x,y):
                        self.expression(key,label+'.'+side,u,v,allowed)
                else:
                    self.expression(key,label+' for '+self.names[i],x,y,allowed)

    def certificate(self,s,offset,marker):
        s,delta = body(uncomment(s))
        offset += delta
        m = re.search(r'\b(\w+(?:Verified|Refuted))\b',s)
        require(m,'certificate predicate missing')
        pred = m[1]
        self.at = offset+m.start()
        if pred!=self.pred:
            self.issue('claim',f'expected {self.pred}, found {pred}')
            self.issue('claim',f'{pred} does not supply the premise of {self.theorem}',part='meaning')
        require(pred in ARGS,'unsupported predicate '+pred)
        r = Reader(s[m.end():],self.names)
        for key in ARGS[pred].split():
            self.actual[key] = self.read_check(r,key,offset+m.end())
        if pred=='DMomentumVerified':
            r.take('mus')
        r.end()
        # Check auxiliary premises separately from the main predicate.
        r = Reader(s[:m.start()],self.names)
        needed = []
        for key in ('Ld','J'):
            if key in self.want:
                needed.append('dim '+key)
        if self.kind in (DEL,MOM):
            needed.append('NoAccel Ld')
            if self.kind==MOM:
                needed += ['NoAccel J','mus.length']
        elif self.kernel:
            needed.append('ProgDims')
        else:
            needed += ['List.length','UpdDims']
        if self.kind==ORD:
            needed.append('Expr.isPoly')
        def read(key):
            return self.read_check(r,key,offset)
        def role():
            choices = [k for k in ('Ld','J') if op+' '+k in needed]
            require(choices,'unexpected '+op)
            return choices[0]
        while r.peek():
            self.at = offset+r.pos()
            op = r.take()
            if op=='(':
                r.take('Expr.dimOf')
                read('ctx')
                op = 'dim'
                key = role()
                read(key)
                op += ' '+key
                r.need(') .isSome = true')
            elif op=='NoAccel':
                read('n')
                key = role()
                read(key)
                op += ' '+key
            elif op=='∃':
                r.need('mus : List Expr , mus.length =')
                read('n')
                op = 'mus.length'
            elif op in ('ProgDims','UpdDims'):
                read('ctx')
                read('P' if op=='ProgDims' else 'Phi')
                if op=='UpdDims':
                    if r.natural()!=0:
                        self.issue('Phi','UpdDims must start at index 0')
                r.need('= true')
            elif op=='List.length':
                read('Phi')
                r.take('=')
                read('n')
            elif op=='Expr.isPoly':
                read('R')
                r.need('= true')
            else:
                raise ValueError('unsupported certificate conjunct '+op)
            r.take('∧')
            if op in needed:
                needed.remove(op)
            else:
                self.issue('claim','unexpected certificate conjunct '+op)
        for op in needed:
            part = 'meaning' if op.startswith(('NoAccel','mus','Expr.isPoly')) else 'encoding'
            self.issue('claim','missing premise '+op,part=part,pos=offset)

    def pieces(self,s,offset,marker):
        decoded = self.stage=='part 4'
        if decoded:
            require(s.rstrip().endswith('-/'),'unterminated decoding')
            s = s.rstrip()[:-2]
            pattern = r'(?m)^(\w+)[ \t]*=[ \t]*'
        else:
            s = uncomment(s)
            pattern = r'(?m)^def\s+(\w+)\s*:\s*(.*?)\s*:=\s*'
        matches = list(re.finditer(pattern,s))
        require(matches and not s[:matches[0].start()].strip(),'expected named pieces')
        keys = set()
        for m,end in zip(matches,[a.start() for a in matches[1:]]+[len(s)]):
            key = m[1]
            self.at = offset+m.start()
            if key not in self.want or key in keys:
                self.issue('claim','unexpected or duplicate definition '+key)
                continue
            keys.add(key)
            if not decoded and TOKEN.findall(m[2])!=TOKEN.findall(TYPES[key]):
                self.issue(key,key+' type should be '+TYPES[key])
            r = Reader(s[m.end():end],self.names)
            location = offset+m.end()+r.pos()
            try:
                got = self.read_check(r,key,offset+m.end())
                r.end()
                if not decoded:
                    self.named[key] = got
                    self.locations[key] = location
            except Exception as exc:
                self.at = offset+m.end()+r.pos()
                self.failure(exc)
                if not decoded and self.unit['meaning']=='match':
                    self.unit['meaning'] = 'unclear'
        for key in sorted(set(self.want)-keys):
            self.issue(key,'missing definition '+key,pos=offset)
            if not decoded and key!='ctx':
                self.issue(key,'cannot instantiate the meaning theorem without '+key,part='meaning',pos=offset)

    def conclusion_check(self,s,offset,marker):
        if not re.search(r'\b'+self.theorem+r'\b',marker) or (
                self.kind==ORD and 'order_drift_compact' not in marker):
            self.issue('claim','expected meaning theorem '+self.theorem,part='meaning',pos=offset-len(marker))
        # The theorem must be applied to the same arguments that part 1 certifies.
        for key,val in self.actual.items():
            if key in self.named and val!=self.named[key]:
                self.issue(key,f'{key} in part 2 differs from the {self.pred} argument, so direct theorem application needs an equality',
                           part='meaning',unclear=True,pos=self.locations[key])
        raw,delta = body(uncomment(s))
        self.at = offset+delta
        a = TOKEN.findall(self.conclusion)
        b = TOKEN.findall(raw)
        require(b,'empty claim')
        depth = 0
        for token in b:
            depth += (token=='(')-(token==')')
            require(depth>=0,'unbalanced conclusion')
        require(depth==0 and b[-1] not in ('→','↔','∧','=','≤','<','∀','∃',','),
                'incomplete conclusion')
        require(any(t in b for t in ('∀','∃','True','False','=','↔','→')),
                'unrecognized proposition '+raw[:80])
        for op,i,j,k,l in SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
            if op=='equal':
                continue
            severity = WRONG
            if op=='insert' and '→' in b[k:l]:
                severity = WEAK
            if op=='delete' and '→' in a[i:j]:
                severity = STRONG
            if a[i:j]==['↔'] and b[k:l] in (['→'],['←']):
                severity = WEAK
            if a[i:j]==['<'] and b[k:l] in (['≤'],['<=']):
                # More k in a trajectory hypothesis restricts the trajectories.
                # More i in the DEL equivalence changes the system instead.
                if a[i-1]=='k' and a[j]=='N':
                    severity = WEAK
                elif a[i-1]=='i' and self.kind==MOM:
                    severity = WEAK
            if a[i:j]==['≤'] and b[k:l]==['<']:
                severity = WEAK if a[i-1]=='|' and a[i-2]=='env' and 'R.eval' in a[i-4:i] else STRONG
            expect = ' '.join(a[max(0,i-4):j+4])
            got = ' '.join(b[max(0,k-4):l+4])
            pos = list(TOKEN.finditer(raw))[min(k,len(b)-1)].start()
            self.issue('claim',f'{self.theorem} expects “{short(expect)}”, found “{short(got)}”',
                       severity,'meaning',pos=self.at+pos)
        if self.kind==ORD:
            m = re.search(r'from the certificate itself:\s*(.*)',s)
            if m:
                f = 'exec P' if self.kernel else 'updateStep Phi'
                identity = f'∀ env, D env → drift ({f}) J env = env hi ^ (p + 1) * R.eval env'
                if TOKEN.findall(m[1])!=TOKEN.findall(identity):
                    self.issue('claim','order identity should read '+identity,part='meaning',pos=offset+m.start())

    def run(self):
        try:
            self.setup()
        except Exception as exc:
            self.failure(exc)
            self.unit['meaning'] = 'unclear'
            return self.unit
        for j,fn in enumerate((self.certificate,self.pieces,self.conclusion_check,self.pieces)):
            self.stage = 'part '+str(j+1)
            self.at = self.sections[j][1]
            try:
                fn(*self.sections[j])
            except Exception as exc:
                self.failure(exc,'meaning' if j==2 else 'encoding')
                if j<2 and self.unit['meaning']=='match':
                    self.unit['meaning'] = 'unclear'
        return self.unit

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--bundle',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    args = p.parse_args()
    paths = sorted(args.bundle.glob('bundles/*/statements/*.lean'),key=lambda x:(x.stem,str(x)))
    units = [Review(path,args.bundle).run() for path in paths]
    args.out.write_text(json.dumps(dict(units=units,overall_notes=[]),ensure_ascii=False,indent=2)+'\n',
                        encoding='utf8')

if __name__=='__main__':
    main()
