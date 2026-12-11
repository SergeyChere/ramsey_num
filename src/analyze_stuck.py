import glob, itertools, collections
import pynauty
def load(f):
    M=[l.strip() for l in open(f)]; n=len(M)
    return n,[[M[i][j]=='R' for j in range(n)] for i in range(n)]
def mono5(n,red):
    out=[]
    for c in (True,False):
        nb=[{j for j in range(n) if j!=i and red[i][j]==c} for i in range(n)]
        def rec(cl,cand):
            if len(cl)==5: out.append((c,tuple(cl))); return
            for v in sorted(cand):
                if not cl or v>cl[-1]: rec(cl+[v],cand&nb[v])
        rec([],set(range(n)))
    return out
if __name__ == "__main__":
    certs=collections.Counter(); rows=[]
    if __name__ == "__main__":
      pass
    for f in sorted(glob.glob('data/stuck43/*.txt')):
        n,red=load(f)
        K=mono5(n,red)
        g=pynauty.Graph(n,adjacency_dict={i:[j for j in range(n) if j!=i and red[i][j]] for i in range(n)})
        gens,grpsize1,grpsize2,orbits,norb=pynauty.autgrp(g)
        size=grpsize1*10**grpsize2
        cert=pynauty.certificate(g); certs[cert]+=1
        # does some automorphism map one K5 onto the other?
        mapped=None
        if len(K)==2 and gens:
            A=set(K[0][1]); B=set(K[1][1]); seen={tuple(range(n))}; frontier=[tuple(range(n))]
            while frontier and len(seen)<200000 and mapped is None:
                nxt=[]
                for p in frontier:
                    for gg in gens:
                        q=tuple(gg[p[i]] for i in range(n))
                        if q not in seen:
                            seen.add(q); nxt.append(q)
                            if {q[a] for a in A}==B: mapped=True; break
                    if mapped: break
                frontier=nxt
            if mapped is None: mapped=False
        cols=''.join('R' if c else 'B' for c,_ in K)
        inter=len(set(K[0][1])&set(K[1][1])) if len(K)==2 else None
        deg=[sum(red[v][w] for w in range(n) if w!=v) for v in range(n)]
        kdeg=[[deg[v] for v in k] for _,k in K]
        rows.append((f.split('/')[-1],len(K),cols,inter,int(size),mapped,kdeg))
    for r in rows: print(r)
    print('distinct stuck colorings (up to relabeling):',len(certs),' sizes:',sorted(certs.values(),reverse=True))
    c=collections.Counter((r[2],r[3]) for r in rows); print('color pattern / shared points:',dict(c))
    print('automorphism sizes:',collections.Counter(r[4] for r in rows)); print('K5 pair swapped by a symmetry:',collections.Counter(r[5] for r in rows))
