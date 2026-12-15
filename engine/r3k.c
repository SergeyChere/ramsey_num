/* r3k.c - census of Ramsey (3,k)-graphs: triangle-free graphs with independence number below k.

   Method: one-point extension with canonical augmentation (McKay 1998), canonical forms by nauty.
   A graph G on n+1 vertices is built from a parent H on n vertices by adding a vertex v whose
   neighbourhood S is an independent set of H (no triangle) that meets every independent (k-1)-set
   of H (no independent k-set through v). G is accepted only if v lies in the orbit of the canonical
   vertex to delete: the last vertex of nauty's canonical labelling, with vertices ordered by degree,
   so that vertex always has maximum degree. Children of a parent with a nontrivial automorphism
   group are also deduplicated by canonical form. Each isomorphism class is then produced once.

   S is enumerated as a hitting set: take the unhit independent (k-1)-set with the fewest remaining
   candidates and branch on which candidate enters S (candidates tried earlier are excluded), so
   every S is produced exactly once. Once every (k-1)-set is hit, all independent supersets are valid.

   Edge limits: with -e E only graphs of the last order N with at most E edges are wanted. Deleting a
   vertex of maximum degree from a graph of order m with e edges leaves at most e - ceil(2e/m) edges,
   so level m-1 needs at most E_{m-1} = E_m - ceil(2 E_m / m) edges.

   Usage: r3k K N [-e EMAX] [-o FILE.g6] [-s LEVEL RES MOD] [-I 0|1] [-G] [-q]
     -I 1 (default): the vertex to delete has the largest (degree, sum of neighbour degrees); -I 0: degree only.
     -G: recompute each parent's automorphism group (the first version); by default it is taken from the
     nauty call that accepted the parent, or is trivial when the parent was accepted without nauty.
     counts R(3,K,n) for every n <= N (depth first from K1); -o writes the graphs of order N in graph6;
     -s keeps only the branches with index RES mod MOD at order LEVEL (split a run into MOD parts;
     only the counts above LEVEL add up over the parts).
   Build: see build.sh (needs third_party/nauty, made by tools/get_nauty.sh).
*/
#define WORDSIZE 64
#define MAXN WORDSIZE
#include "nauty.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <limits.h>
#include <time.h>

typedef uint64_t u64;
#define BIT(i) (1ULL << (i))
static inline int pc(u64 x) { return __builtin_popcountll(x); }
static inline int low(u64 x) { return __builtin_ctzll(x); }
static inline u64 all_of(int n) { return n >= 64 ? ~0ULL : BIT(n) - 1; }

typedef struct {
    int n, e;
    u64 adj[MAXN];
    int deg[MAXN];
} Gr;

typedef struct {
    u64 *F; size_t nF, capF;     /* independent (K-1)-sets of the parent at this depth */
    u64 *seen; size_t nseen, capseen; /* canonical forms of accepted children: hash + rows */
} Work;

static int K, NMAX;
static int emax_lvl[MAXN + 2];
static long long cnt[MAXN + 2];
static long long cnt_last_e[MAXN * MAXN / 2 + 2];
static long long n_leaves, n_nauty_child, n_nauty_parent, n_rej_maxdeg, n_rej_orbit, n_rej_dup, n_rej_inv;
static int inv_level = 1;      /* -I: 0 = degree only (v0), 1 = degree, then sum of neighbour degrees */
static int recompute_group;    /* -G: compute every parent's group again (v0) instead of reusing it */
static FILE *outf;
static int split_level = -1, split_res = 0, split_mod = 1;
static long long split_counter;
static Work W[MAXN + 2];

static DEFAULTOPTIONS_GRAPH(opt_canon);
static DEFAULTOPTIONS_GRAPH(opt_aut);
static statsblk stats;

static void *xrealloc(void *p, size_t sz) {
    void *q = realloc(p, sz);
    if (!q) { perror("realloc"); exit(1); }
    return q;
}

static void to_nauty(const u64 *adj, int n, graph *g) {
    for (int i = 0; i < n; i++) {
        setword r = 0;
        u64 a = adj[i];
        while (a) { int j = low(a); a &= a - 1; r |= bit[j]; }
        g[i] = r;
    }
}

static void write_g6(const Gr *G) {
    char buf[512];
    int p = 0, k = 0, x = 0, n = G->n;
    buf[p++] = (char)(63 + n);
    for (int j = 1; j < n; j++)
        for (int i = 0; i < j; i++) {
            x = (x << 1) | (int)((G->adj[i] >> j) & 1);
            if (++k == 6) { buf[p++] = (char)(63 + x); k = 0; x = 0; }
        }
    if (k) buf[p++] = (char)(63 + (x << (6 - k)));
    buf[p++] = '\n';
    fwrite(buf, 1, (size_t)p, outf);
}

/* ---- independent (K-1)-sets of the parent ---- */
static const Gr *cH;
static Work *cW;
static void push_F(u64 s) {
    if (cW->nF == cW->capF) {
        cW->capF = cW->capF ? 2 * cW->capF : 1024;
        cW->F = xrealloc(cW->F, cW->capF * sizeof(u64));
    }
    cW->F[cW->nF++] = s;
}
static void collect_indep(u64 cand, u64 cur, int need) {
    if (need == 0) { push_F(cur); return; }
    while (cand) {
        if (pc(cand) < need) return;
        int v = low(cand);
        cand &= cand - 1;
        collect_indep(cand & ~cH->adj[v], cur | BIT(v), need - 1);
    }
}

static int aut_trivial(const Gr *H) {
    graph g[MAXN];
    int lab[MAXN], ptn[MAXN], orb[MAXN];
    to_nauty(H->adj, H->n, g);
    densenauty(g, lab, ptn, orb, &opt_aut, &stats, 1, H->n, NULL);
    n_nauty_parent++;
    return stats.grpsize1 == 1.0 && stats.grpsize2 == 0;
}

/* returns 1 if the canonical form was new for this parent */
static int seen_insert(Work *w, const graph *cg, int n) {
    u64 h = 1469598103934665603ULL;
    for (int i = 0; i < n; i++) { h ^= (u64)cg[i]; h *= 1099511628211ULL; }
    size_t rec = (size_t)n + 1;
    for (size_t i = 0; i < w->nseen; i++) {
        const u64 *r = w->seen + i * rec;
        if (r[0] == h && memcmp(r + 1, cg, (size_t)n * sizeof(u64)) == 0) return 0;
    }
    if (w->nseen == w->capseen) {
        w->capseen = w->capseen ? 2 * w->capseen : 64;
        w->seen = xrealloc(w->seen, w->capseen * (size_t)(MAXN + 1) * sizeof(u64));
    }
    u64 *r = w->seen + w->nseen * rec;
    r[0] = h;
    memcpy(r + 1, cg, (size_t)n * sizeof(u64));
    w->nseen++;
    return 1;
}

static void extend(const Gr *H, int auttriv);

typedef struct { const Gr *H; Work *w; int minS, maxS, auttriv; } Ctx;

static void process_S(const Ctx *c, u64 S, int s) {
    const Gr *H = c->H;
    int n = H->n, n1 = n + 1, ties = 1;
    n_leaves++;
    for (int u = 0; u < n; u++) {             /* the new vertex must have maximum degree */
        int d = H->deg[u] + (int)((S >> u) & 1);
        if (d > s) { n_rej_maxdeg++; return; }
        if (d == s) ties++;
    }
    Gr G;
    G.n = n1;
    G.e = H->e + s;
    memcpy(G.adj, H->adj, (size_t)n * sizeof(u64));
    memcpy(G.deg, H->deg, (size_t)n * sizeof(int));
    for (u64 t = S; t; t &= t - 1) { int u = low(t); G.adj[u] |= BIT(n); G.deg[u]++; }
    G.adj[n] = S;
    G.deg[n] = s;
    /* invariant key: degree, then (with -I 1) the sum of the neighbours' degrees; the vertex to delete
       is taken from the cell with the largest key */
    int key[MAXN];
    for (int u = 0; u < n1; u++) {
        int z = 0;
        if (inv_level >= 1 && G.deg[u] == s)
            for (u64 t = G.adj[u]; t; t &= t - 1) z += G.deg[low(t)];
        key[u] = G.deg[u] * (MAXN * MAXN) + z;
    }
    if (ties > 1 && inv_level >= 1) {
        ties = 0;
        for (int u = 0; u < n1; u++) {
            if (key[u] > key[n]) { n_rej_inv++; return; }
            if (key[u] == key[n]) ties++;
        }
    }
    int child_auttriv = 1;      /* v alone in the top cell and Aut(H) trivial => Aut(G) trivial */
    if (!(ties == 1 && c->auttriv)) {
        graph g[MAXN], cg[MAXN];
        int lab[MAXN], ptn[MAXN], orb[MAXN];
        for (int i = 0; i < n1; i++) {               /* vertices by key, ascending (insertion sort) */
            int u = i, j = i;
            while (j > 0 && key[lab[j - 1]] > key[u]) { lab[j] = lab[j - 1]; j--; }
            lab[j] = u;
        }
        for (int i = 0; i < n1; i++) ptn[i] = (i + 1 < n1 && key[lab[i + 1]] == key[lab[i]]) ? 1 : 0;
        to_nauty(G.adj, n1, g);
        densenauty(g, lab, ptn, orb, &opt_canon, &stats, 1, n1, cg);
        n_nauty_child++;
        if (orb[n] != orb[lab[n1 - 1]]) { n_rej_orbit++; return; }
        child_auttriv = stats.grpsize1 == 1.0 && stats.grpsize2 == 0;
        if (!c->auttriv && !seen_insert(c->w, cg, n1)) { n_rej_dup++; return; }
    }
    cnt[n1]++;
    if (n1 == NMAX) {
        cnt_last_e[G.e]++;
        if (outf) write_g6(&G);
        return;
    }
    if (n1 == split_level && (split_counter++ % split_mod) != split_res) return;
    extend(&G, child_auttriv);
}

/* every unhit (K-1)-set is hit: any independent superset of inc inside avail is a valid S */
static void enum_free(const Ctx *c, u64 inc, int ninc, u64 avail) {
    if (ninc >= c->minS) process_S(c, inc, ninc);
    if (ninc == c->maxS) return;
    while (avail) {
        if (ninc + pc(avail) < c->minS) return;
        int b = low(avail);
        avail &= avail - 1;
        enum_free(c, inc | BIT(b), ninc + 1, avail & ~c->H->adj[b]);
    }
}

static void enum_hit(const Ctx *c, u64 inc, int ninc, u64 avail) {
    if (ninc + pc(avail) < c->minS) return;
    const Work *w = c->w;
    int best = INT_MAX;
    u64 bestc = 0;
    for (size_t i = 0; i < w->nF; i++) {
        u64 I = w->F[i];
        if (I & inc) continue;
        u64 cand = I & avail;
        int m = pc(cand);
        if (m < best) { best = m; bestc = cand; if (m == 0) return; }
    }
    if (best == INT_MAX) { enum_free(c, inc, ninc, avail); return; }
    if (ninc == c->maxS) return;
    while (bestc) {
        int b = low(bestc);
        bestc &= bestc - 1;
        enum_hit(c, inc | BIT(b), ninc + 1, avail & ~BIT(b) & ~c->H->adj[b]);
        avail &= ~BIT(b);
    }
}

static void extend(const Gr *H, int auttriv) {
    int n = H->n;
    if (n >= NMAX) return;
    Work *w = &W[n];
    int maxS = K - 1, minS = 0;
    if (emax_lvl[n + 1] - H->e < maxS) maxS = emax_lvl[n + 1] - H->e;
    for (int u = 0; u < n; u++) if (H->deg[u] > minS) minS = H->deg[u];
    if (minS > maxS) return;
    w->nF = 0;
    cH = H;
    cW = w;
    collect_indep(all_of(n), 0, K - 1);
    if (recompute_group) auttriv = aut_trivial(H);   /* v0 behaviour, for comparisons */
    Ctx c = { H, w, minS, maxS, auttriv };
    w->nseen = 0;
    enum_hit(&c, 0, 0, all_of(n));
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: r3k K N [-e EMAX] [-o FILE.g6] [-s LEVEL RES MOD] [-I 0|1] [-G] [-q]\n");
        return 2;
    }
    K = atoi(argv[1]);
    NMAX = atoi(argv[2]);
    int emax = -1, quiet = 0;
    const char *outname = NULL;
    for (int i = 3; i < argc; i++) {
        if (!strcmp(argv[i], "-e") && i + 1 < argc) emax = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-o") && i + 1 < argc) outname = argv[++i];
        else if (!strcmp(argv[i], "-s") && i + 3 < argc) {
            split_level = atoi(argv[++i]); split_res = atoi(argv[++i]); split_mod = atoi(argv[++i]);
        } else if (!strcmp(argv[i], "-q")) quiet = 1;
        else if (!strcmp(argv[i], "-I") && i + 1 < argc) inv_level = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-G")) recompute_group = 1;
        else { fprintf(stderr, "unknown option %s\n", argv[i]); return 2; }
    }
    if (K < 3 || K > 63 || NMAX < 1 || NMAX > 62) { fprintf(stderr, "need 3 <= K <= 63, 1 <= N <= 62\n"); return 2; }
    nauty_check(WORDSIZE, 1, NMAX, NAUTYVERSIONID);
    opt_canon.getcanon = TRUE;
    opt_canon.defaultptn = FALSE;
    opt_aut.getcanon = FALSE;
    opt_aut.defaultptn = TRUE;
    for (int m = 0; m <= NMAX + 1; m++) emax_lvl[m] = INT_MAX / 4;
    if (emax >= 0) {
        emax_lvl[NMAX] = emax;
        for (int m = NMAX; m > 1; m--) emax_lvl[m - 1] = emax_lvl[m] - (2 * emax_lvl[m] + m - 1) / m;
    }
    if (outname && !(outf = fopen(outname, "w"))) { perror(outname); return 1; }
    clock_t t0 = clock();
    Gr G1;
    memset(&G1, 0, sizeof(G1));
    G1.n = 1;
    cnt[1] = 1;
    if (NMAX == 1) { cnt_last_e[0] = 1; if (outf) write_g6(&G1); }
    else extend(&G1, 1);
    double secs = (double)(clock() - t0) / CLOCKS_PER_SEC;
    if (outf) fclose(outf);
    printf("r3k K=%d N=%d emax=%d I=%d G=%d", K, NMAX, emax, inv_level, recompute_group);
    if (split_level > 0) printf(" split=%d:%d/%d", split_level, split_res, split_mod);
    printf("\ncounts");
    for (int m = 1; m <= NMAX; m++) printf(" %d:%lld", m, cnt[m]);
    printf("\nlast_level_edges");
    for (int e = 0; e <= NMAX * (NMAX - 1) / 2; e++) if (cnt_last_e[e]) printf(" %d:%lld", e, cnt_last_e[e]);
    printf("\n");
    if (!quiet)
        printf("stats leaves=%lld nauty_child=%lld nauty_parent=%lld rej_maxdeg=%lld rej_inv=%lld rej_orbit=%lld "
               "rej_dup=%lld\n", n_leaves, n_nauty_child, n_nauty_parent, n_rej_maxdeg, n_rej_inv, n_rej_orbit, n_rej_dup);
    printf("cpu_seconds %.3f\n", secs);
    return 0;
}
