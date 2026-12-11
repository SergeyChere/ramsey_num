import sys, itertools
from pysat.solvers import Cadical153
M=[l.strip() for l in open(sys.argv[1])]; n=len(M)
red=[[M[i][j]=='R' for j in range(n)] for i in range(n)]
s=Cadical153(); r4=b4=0
for S in itertools.combinations(range(n),4):
    c={red[a][b] for a,b in itertools.combinations(S,2)}
    if c=={True}: s.add_clause([-(w+1) for w in S]); r4+=1
    elif c=={False}: s.add_clause([w+1 for w in S]); b4+=1
deg=sorted(sum(red[i][j] for j in range(n) if j!=i) for i in range(n))
print(f"{sys.argv[1]}: red4={r4} blue4={b4} degrees {deg[0]}..{deg[-1]} -> extension to {n+1}:", "EXISTS" if s.solve() else "impossible", flush=True)
