/* PREPRUNE hook for nauty's geng: the baseline for engine/r3k.c.
   geng adds vertices one at a time; when it calls PREPRUNE(g, n, maxn) the new vertex is n-1 and the
   graph on vertices 0..n-2 has already passed. With geng -t (no triangles) the graph has an
   independent K-set iff vertex n-1 has K-1 pairwise non-adjacent non-neighbours, so rejecting those
   graphs makes geng -t produce exactly the Ramsey (3,K)-graphs. K comes from the environment
   variable R3K_K. Build: see build.sh. */
#include "gtools.h"

static int K = -1;
static graph *G;

static int has_indep(setword cand, int need) {
    if (need <= 0) return 1;
    while (cand) {
        if (POPCOUNT(cand) < need) return 0;
        int v = FIRSTBITNZ(cand);
        cand &= ~bit[v];
        if (has_indep(cand & ~G[v], need - 1)) return 1;
    }
    return 0;
}

int r3k_preprune(graph *g, int n, int maxn) {
    (void)maxn;
    if (K < 0) {
        const char *s = getenv("R3K_K");
        K = s ? atoi(s) : 0;
        if (K < 3) { fprintf(stderr, "geng_r3k: set R3K_K (>= 3)\n"); exit(2); }
    }
    G = g;
    int v = n - 1;
    setword cand = ALLMASK(n) & ~g[v] & ~bit[v];
    return has_indep(cand, K - 1);
}
