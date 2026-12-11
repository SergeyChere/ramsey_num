"""Is McKay's list of 656 good 42-point colorings closed under recoloring one line?
For every coloring and every line: recolor it; the result is good iff no mono K5 passes
through that line in its new color. Every good result must already be in the list
(up to relabeling), otherwise it is a coloring missing from the list."""
import sys, pynauty
sys.path.insert(0, 'src')
from deg24b import parse_g6
n = 42
def G(a): return pynauty.Graph(n, adjacency_dict={i: [j for j in range(n) if j != i and a[i][j]] for i in range(n)})
graphs = []
for l in open('data/external/r55_42some.g6'):
    if l.strip():
        a = parse_g6(l)[1]; graphs.append(a)
        graphs.append([[i != j and not a[i][j] for j in range(n)] for i in range(n)])
known = {pynauty.certificate(G(a)) for a in graphs}
def has_triangle(mask, nbm):
    m = mask
    while m:
        a = (m & -m).bit_length() - 1; m &= m - 1
        m2 = m & nbm[a]
        while m2:
            b = (m2 & -m2).bit_length() - 1; m2 &= m2 - 1
            if m2 & nbm[b] & mask: return True
    return False
good_flips = in_list = 0; new = []
for gi, a in enumerate(graphs):
    nb = [[0] * n, [0] * n]            # nb[1]=red masks, nb[0]=blue masks
    for i in range(n):
        for j in range(n):
            if i != j: nb[1 if a[i][j] else 0][i] |= 1 << j
    for u in range(n):
        for v in range(u + 1, n):
            c = 0 if a[u][v] else 1    # the new color after the recoloring
            common = nb[c][u] & nb[c][v]
            if not has_triangle(common, nb[c]):
                good_flips += 1
                a[u][v] = a[v][u] = not a[u][v]
                if pynauty.certificate(G(a)) in known: in_list += 1
                else: new.append((gi, u, v))
                a[u][v] = a[v][u] = not a[u][v]
print(f"colorings: {len(graphs)}, single-line recolorings checked: {len(graphs) * 861}")
print(f"recolorings that stay good: {good_flips}; of them in the list: {in_list}; NOT in the list: {len(new)} {new[:5]}")
