# Literature checks (M1/P7)

What the sources say on the points this project relies on. Checked on 2026-12-11.

| Question | What the sources say | Source |
| --- | --- | --- |
| Bounds on R(5,5) | 43 <= R(5,5) <= 46; 46 by Angeltveit and McKay (survey dates it 2023, arXiv 2024) | Radziszowski, Small Ramsey Numbers, DS1 revision 18 (24 Apr 2026), item 2.1(e); arXiv 2409.15709 |
| Bounds on R(6,6) | 102 <= R(6,6) <= 160; 160 by Angeltveit and McKay [AnM3], before that 165 | DS1 revision 18, Table Ib and item 2.1(k) |
| Are McKay's 656 colorings of K42 all of them? | Conjectured, with strong evidence; not proved. Unpublished (Lieby and McKay, 2014): any other good coloring of K42 shares no 37-point part with any of the 656 | DS1 item 2.1(e); arXiv 1703.08768, introduction |
| Exoo's coloring of K42 (1989) | A cyclic coloring of K43 defined by line lengths (43 red K5, no blue K5); one point removed and some lines recolored | Exoo, J. Graph Theory 13 (1989); arXiv 2212.12630, section 1 |
| Degrees in a good coloring of K_m for R(5,5) | every point has m - 25 <= degree <= 24 (from R(4,5) = 25); for m = 43: 18..24. No narrower published window found | arXiv 2409.15709, introduction |
| Fewest monochromatic K5 in a coloring of K43 | open question; Exoo mentioned an unpublished example with two; the survey does not cover multiplicities | arXiv 2212.12630, "Questions"; DS1 section 9.1 (exclusions) |
| Colorings of K43 with a nontrivial symmetry | nothing found | DS1 revision 18 (first 200 000 characters read); arXiv 2212.12630 |
| Ramsey multiplicity of K4 | 9 (minimum number of monochromatic K4 in a coloring of K18) | Piwakowski, Radziszowski, Ars Combinatoria 60 (2001) |

Consequences for the plan: the published degree window is the R(4,5) bound only, so M4 (a narrower window) is
still open work; statements about colorings of K43 with symmetry and about the fewest monochromatic K5
are not covered by the checked sources and must still be checked with the authors before being called new.

## C1: how R(3,10) <= 42 and R(3,10) <= 41 were proved (goal of 2026-12-14, see GOAL.md)

Checked on 2026-12-14 from the published descriptions. Sources: Goedgebeur, Radziszowski, EJC 20(1) #P30 (2013),
arXiv 1210.5826 ("G-R" below); Angeltveit, EJC 32(4) #P4.30 (2025), arXiv 2401.00392; McKay's Ramsey graph page.
Notation: R(3,k,n,e<=x) = triangle-free graphs on n vertices with independence number below k and at most x edges;
e(3,k,n) = their minimum number of edges.

### The common step: neighbourhood gluing

Take G in R(3,k,n) with e edges and a vertex v of degree d.
- N(v) is independent, so d <= k - 1.
- G_v = G - N[v] is in R(3,k-1,n-d-1) and has e - Z(v) edges, Z(v) = sum of the degrees of the neighbours of v.
  So n - d - 1 < R(3,k-1) bounds the degrees from below.
- Summing over v: sum_v e(G_v) = n e - sum_v d(v)^2. With e(G_v) >= e(3,k-1,n-d-1) this gives
  gamma(G) = n e - sum_i n_i (i^2 + e(3,k-1,n-i-1)) >= 0 (n_i = number of vertices of degree i). It rules out degree
  sequences and tells which G_v must be generated: only those a few edges above the minimum.
- Gluing rebuilds G from G_v: add v and neighbours u_1..u_d, u_i joined to an independent set S_i of G_v.
  G is triangle-free with alpha(G) <= k-1 iff every S_i is independent in G_v and, for every nonempty K in {1..d},
  alpha(G_v - union of S_i over K) <= k - 1 - |K|. Edges: e(G) = e(G_v) + d + sum |S_i|.

### Goedgebeur and Radziszowski (2013): R(3,10) <= 42

- Generators: maximal triangle-free graphs followed by edge deletion (used up to R(3,8,27), infeasible for k >= 9);
  extension from a minimum-degree vertex (McKay-Zhang; stopped by about 10.7 million (3,8,23,<=52)-graphs);
  neighbourhood gluing, the main tool.
- Gluing pruning: alpha checked after each added S_i with a precomputed table of alpha for all 2^m induced
  subgraphs (m <= 31); sets added in ascending size; an edge lower bound; vertices at the maximum degree forbidden;
  isomorphs removed with nauty.
- Chain for 42: the (3,9,35)-graph is unique and 8-regular with 140 edges, so a (3,10,42)-graph has degrees 7..9;
  the deficiency gives R(3,10) = 43 iff e(3,10,42) = 189, i.e. a critical graph is 9-regular; then every G_v is a
  (3,9,32,108)-graph: 2,104,151 of them, glued from (3,8,23..27) with edge limits, plus Lemma 5 (64,233,886
  (3,8,24,<=60)-graphs, nothing new); gluing 9 neighbours to each of them gives no (3,10,42,189)-graph.
- Cost (Xeon L5520, 2.27 GHz): about 5.5 CPU-years for the (3,9,32,108) graphs, 5.8 for Lemma 5, 0.25 for the
  final gluing, so about 11.5 for the chain; about 50 for the whole paper, which also generated (3,10,39)-graphs
  (4.8) and the e(3,k,n) tables.
- Checks: an independent alpha checker; two generators agree on (3,7,21,<=55), (3,7,22), (3,8,26,<=76) and
  (3,8,27,<=88); counts agree with earlier papers.
- Values used below: e(3,9,n) for n = 27..35 is 61, 68, 77, 86, 95, 104, 118, 129, 140; lower bounds on e(3,10,n)
  for n = 34..41 are 99 (exact), 107, 117, 128, 139, 151, 161, 172.

### Angeltveit (2025): R(3,10) <= 41

- Degrees in a (3,10,41)-graph are 5..9 (R(3,9) = 36); 41 is odd, so it is not 9-regular.
- A triangle-free auxiliary graph built on the missing degree (eps(v) = nb8 + 2 nb7 + 3 nb6 + 4 nb5, nbi = number
  of neighbours of degree i) gives a vertex whose G_v lies in R(3,9,32,e<=112) (degree 8), R(3,9,33,e<=121) (7) or
  R(3,9,34,e<=130) (6); R(3,9,35,e<=139) is empty (degree 5).
- Census, built bottom up: R(3,7) by a one-point extender, R(3,8) by gluing R(3,7)-graphs (which ones is decided by
  a small linear program), R(3,9) by gluing R(3,8)-graphs.

  | Set | Graphs |
  | --- | --- |
  | R(3,7,16,e<=24) | 46,514 |
  | R(3,7,17,e<=30) | 3,131,580 |
  | R(3,7,18,e<=36) | 23,149,358 |
  | R(3,7,19,e<=41) | 2,173,527 |
  | R(3,7,20,e<=46) | 10,613 |
  | R(3,8,23,e<=53) | 238,854,716 |
  | R(3,8,24,e<=62) | 14,645,288,701 (with e = 63 about 150 billion; not stored) |
  | R(3,8,25,e<=70) | 2,120,846,970 |
  | R(3,8,26,e<=77) | 1,767,543 |
  | R(3,8,27) | 477,142 |
  | R(3,9,32,e<=112) | 1,554,928,360 |
  | R(3,9,33,e<=121) | 14,395 |
  | R(3,9,34,e<=130) | 5 |

- Gluing, changed against G-R: only maximal independent sets (their subsets are recovered afterwards with edge
  pruning); no 2^m alpha table, but bit vectors for pairwise compatibility and a hash map; alpha computed only for a
  complete tuple; the sets contained in the most maximal sets come last. Speed: about 250 R(3,8,24)-graphs per second
  per core.
- Special case: 7-regular graphs in R(3,9,32,e=112) are two R(3,8,24,e=63)-graphs glued along an R(3,7,16)-graph,
  matched through a hash on degree sequences: 506 graphs, about 6 CPU-months.
- Cost: about 3 CPU-years on two desktop computers. Checks: delete a vertex and re-extend on the census, samples,
  runs with and without each optimisation, agreement with the G-R tables; McKay checked the R(3,9,32,e<=112) census.
- 40 vertices: no (3,10,40)-graph is known. More than 43 million (3,10,39)-graphs are known (the census is not
  complete; the paper versions give 43,146,537 and 43,225,483 as lower bounds). The R(3,10,38)-graphs produced do
  not extend to 40 vertices. The author expects R(3,10) = 40 but is not confident; for a 9-regular (3,10,40)-graph
  each G_v lies in R(3,9,30,e=99), "many orders of magnitude" larger than R(3,9,32,e<=112).
- Not described in the papers: the code of the one-point extender, the linear program that picks the R(3,7) sets,
  the canonical-form calls in detail.

### What it means for the milestones

- C2: the engine needs two operations: one-point extension with a canonical form (Angeltveit's R(3,7) step) and
  neighbourhood gluing (R(3,8), R(3,9)). Both papers use nauty for canonical forms; it is a building block here too.
- C3: counts to reproduce: the R(3,7) and R(3,8) rows above, the G-R counts ((3,8,23,<=52) = 10,691,100,
  (3,8,24,<=59) = 3,421,512, (3,8,25,<=68) = 12,581,543) and McKay's full lists (R(3,4), R(3,5), R(3,6) by n;
  R(3,7,22) = 191; R(3,8,27) = 477,142). Published times exist only for sets that take CPU-years, so in a chat
  session we compare with a nauty-based baseline on the same machine; comparisons with published costs need a
  real machine (rule 8).
- C5: the 9-regular case alone needs R(3,9,30,e=99), 13 edges above e(3,9,30) = 86. Estimate its size before C5.
- C6: R(5,5) <= 46 uses the dense parts of R(4,5,21..24) (e >= 127, 119, 113 and e = 107), not all of R(4,5,24).
  The 2016 completion of R(4,5,24) (gluing R(3,5,9) with R(4,4,14) and R(3,5,10) with R(4,4,13)) took about
  1.5 core-years plus 6 core-months of checks.
