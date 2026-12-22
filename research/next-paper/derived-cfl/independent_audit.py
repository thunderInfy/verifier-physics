from math import gcd,lcm,comb,isqrt
from functools import lru_cache
from collections import Counter
import json,itertools
from fractions import Fraction
L=json.load(open('certificate.json'))['lower']
assert Fraction(L['proved_for'])==Fraction(832563,1000000)
def make(d):return {k:v for k,v in d.items() if v}
class P(dict):
 def __add__(a,b):
  t=dict(a)
  for k,v in b.items():t[k]=t.get(k,0)+v
  return P(make(t))
 def __neg__(a):return P({k:-v for k,v in a.items()})
 def __sub__(a,b):return a+-b
 def __mul__(a,b):
  if type(b)==int:return P({k:v*b for k,v in a.items()}) if b else P()
  t={}
  for i,v in a.items():
   for j,w in b.items():t[i+j]=t.get(i+j,0)+v*w
  return P(make(t))
 __rmul__=__mul__
 def primitive(a):
  g=gcd(*a.values()) or 1
  return P({k:v//g for k,v in a.items()})
 def deg(a):
  d={sum((k>>(4*i))&15 for i in range(6)) for k in a}
  assert len(d)==1
  return d.pop()
 def tr(a,i,j,r,s,g,adj=False):
  # substitute from source exponents directly
  z={}
  for k,v in a.items():
   u,vv=(k//B[i])%16,(k//B[j])%16
   for t in range(u+1):
    key=k+t*(B[j]-B[i])
    z[key]=z.get(key,0)+v*comb(u,t)*(r**t)*(s**vv)
  z=make(z)
  f=lcm(*[g**(k//B[j]%16)//gcd(g**(k//B[j]%16),v) for k,v in z.items()]) if g>1 else 1
  assert f==1 or adj
  out=P({k:(v*f)//g**(k//B[j]%16) for k,v in z.items()})
  return out if f==1 else out.primitive()
B=[16**i for i in range(6)]
x,y,t,a,b,q=(P({k:1}) for k in B)
e=B[5]
one=P({0:1})
def lin(co):return P(make(dict(zip(B,co))))
@lru_cache(None)
def mon(d):
 assert 0<=d<=5
 return [sum(m) for m in itertools.combinations_with_replacement(B[:5],d)]
def split(V,tok,mo):
 i,j,r,s=tok
 assert 0<=i<mo and 0<=j<mo and i!=j and min(r,s)>0
 ray=[r*u+s*v for u,v in zip(V[i],V[j])]
 g=gcd(*ray)
 for z,w,c,d in [(i,j,r,s),(j,i,s,r)]:
  W=V.copy()
  W[w]=[n//g for n in ray]
  yield W,(z,w,c,d,g)
def prepare(side,sgn,sn,case):
 # normalized, signed velocities
 u,v=sgn*y,sn*b
 w=2*(x*u+a*v)
 H=(x+a)*q
 G,J=(H-sgn*w,H+sgn*w) if sgn==sn else (H-w,H+w)
 cons=[t-x-u,t-x+u,t-a-v,t-a+v,2*(x+a)+side*(u-v)]
 if sgn==sn:cons.append(G if case==0 else -G)
 else:cons.extend([G if case<2 else -G,J if case%2==0 else -J])
 if case in [0,3]:
  den=2*x*x*H
  num=(x*x*u+a*a*v)*H+(side if case==0 else -side)*((x+a)*(x*x*x*x-a*a*a*a)+a*x*w*(u-v))
 elif side==(sgn if sgn==sn else (1 if case==2 else -1)):
  den=one
  num=u
 else:
  den=x*x
  num=den*0+a*a*v
 return side,cons,num,den
def cases(sgn):
 return [prepare(side,sgn,sn,c) for side in [1,-1] for sn in [1,-1] for c in range(2 if sgn==sn else 4)]
def bounds(V):
 X,A=lin([z[0] for z in V]),lin([z[3] for z in V])
 R=2*(X*X+A*A)
 k=max(0,26-max(R.values()).bit_length()//2)
 d=2**k
 C=R*(d*d)
 base=P(make({i:isqrt(C.get(i+i,0)) for i in B[:5]}))
 sq=base*base
 assert C.keys()<=sq.keys()
 f=2**24
 floor=isqrt(min(C.get(i,0)*f*f//v for i,v in sq.items()))
 ceil=1+isqrt(max((C.get(i,0)*f*f+v-1)//v for i,v in sq.items()))
 low=P(make({i:v*floor//f for i,v in base.items()}))
 high=P(make({i:(v*ceil+f-1)//f for i,v in base.items()}))
 assert min((C-low*low).values(),default=0)>=0 and min((high*high-C).values(),default=0)>=0
 return R,d,low,high
def subq(p,d,z):
 return P({i:v*d for i,v in p.items() if i<e})+P({i-e:v for i,v in p.items() if i>=e})*z
def leaf(V,cons,F,token):
 R,d,low,high=bounds(V)
 def good(p,excl=False):
  assert all(i<2*e for i in p)
  for z in (low,high):
   tmp=subq(p,d,z)
   if excl:
    assert tmp and max(tmp.values())<=0
   else:
    assert min(tmp.values(),default=0)>=0
 if token=='p':
  count['p']+=1
  good(F)
 elif type(token)==int:
  count['excl']+=1
  good(cons[token],True)
 else:
  count['m']+=1
  _,den,items=token
  assert _=='m' and den>0
  rest=F*den
  for j,parts in items:
   M=P()
   for mask,terms in parts:
    assert mask in [0,1]
    tags=mon(F.deg()-cons[j].deg()-mask)
    for idx,coef in terms:M=M+P({tags[idx]+e*mask:coef})
   good(M)
   rest=rest-M*cons[j]
  red=P({i:v for i,v in rest.items() if i<2*e})+P({i-e*2:v for i,v in rest.items() if i>=2*e})*R
  good(red)
def inner(V,cons,F,it):
 tok=next(it)
 if type(tok)==list and tok[0]!='m':
  for W,tr in split(V,tok,5):
   inner(W,[p.tr(*tr) for p in cons], F.tr(*tr,adj=True),it)
 else:
  leaf(V,cons,F,tok)
def outer(V,cases,it):
 tok=next(it)
 if type(tok)==list:
  for W,tr in split(V,tok,3):
   outer(W,[(side,[p.tr(*tr) for p in cs],n.tr(*tr),d.tr(*tr)) for side,cs,n,d in cases],it)
 elif type(tok)==int:
  count['drop']+=1
  for side,cs,n,d in cases:
   assert tok in [0,1] and cs[tok] and max(cs[tok].values())<=0
 else:
  count['outer']+=1
  phi=lin(tok['phi'])
  den=tok['den']
  assert den>0 and len(tok['phi'])==3 and len(tok['trees'])==len(cases)
  for (side,cs,n,d),tree in zip(cases,tok['trees']):
   T=lin([z[2] for z in V])
   F=(phi*d-den*n if side==1 else 1000000*den*T*d+832563*(den*n-phi*d))
   run=iter(tree)
   inner(V,cs,F.primitive(),run)
   assert not list(run)
count=Counter()
assert len(L['outer'])==2
for sgn,it in zip([1,-1],L['outer']):
 run=iter(it)
 outer([[int(i==j) for j in range(5)] for i in range(5)],cases(sgn),run)
 assert not list(run)
 print(count)
