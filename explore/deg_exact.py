"""Exact: can a fixed good circulant 41-coloring be extended by a point with exactly d red lines?"""
import itertools
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
SETS=[[1,2,3,5,7,10,13,15,16,17],[1,2,3,5,8,12,13,16,17,19],[1,2,3,5,8,13,15,16,17,19],[1,2,3,5,10,13,15,16,17,19],
[1,3,5,8,12,13,16,17,18,19],[1,5,8,12,13,14,16,17,18,19],[1,4,6,8,11,12,14,18,19,20],[1,4,8,11,12,13,14,18,19,20],
[1,5,8,11,12,13,14,18,19,20],[1,5,8,12,13,14,17,18,19,20]]
n=41
print("coloring | degrees d that work for the new point (17..24)")
for k,S in enumerate(SETS):
    red=lambda a,b: min(abs(a-b),n-abs(a-b)) in S
    r4=[T for T in itertools.combinations(range(n),4) if all(red(a,b) for a,b in itertools.combinations(T,2))]
    b4=[T for T in itertools.combinations(range(n),4) if all(not red(a,b) for a,b in itertools.combinations(T,2))]
    ok=[]
    for d in range(17,25):
        pool=IDPool(start_from=n+1); s=Cadical153()
        for T in r4: s.add_clause([-(w+1) for w in T])
        for T in b4: s.add_clause([w+1 for w in T])
        for cl in CardEnc.equals(list(range(1,n+1)),bound=d,vpool=pool,encoding=EncType.seqcounter).clauses: s.add_clause(cl)
        if s.solve(): ok.append(d)
    print(f"#{k+1:2d} ({len(r4)} red 4-groups, {len(b4)} blue) | {ok if ok else 'none'}", flush=True)
