// Compare two backtracking strategies for "is there a 2-coloring of K_n
// with no red K_s and no blue K_t?"
//   A ("red first"): only red is checked while searching; blue is checked at the end.
//   B ("both colors"): after each line, check the color it got.
// Usage: ./strategies s t n strategy(A|B) node_limit
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

static int n, s, t, E, eu[600], ev[600];
static uint64_t nb[2][64], nodes, limit;
static char strat;

static int clique(int c, uint64_t cand, int need) {
    if (need <= 0) return 1;
    if (__builtin_popcountll(cand) < need) return 0;
    while (cand) {
        int v = __builtin_ctzll(cand); cand &= cand - 1;
        if (clique(c, cand & nb[c][v], need - 1)) return 1;
    }
    return 0;
}
// does line (u,v) of color c complete a clique of size k in color c?
static int closes(int c, int u, int v, int k) { return clique(c, nb[c][u] & nb[c][v], k - 2); }

static int full_blue_ok(void) {  // used by A at the leaf
    for (int i = 0; i < E; i++) if ((nb[1][eu[i]] >> ev[i]) & 1)
        if (closes(1, eu[i], ev[i], t)) return 0;
    return 1;
}

static int rec(int i) {
    if (++nodes > limit) return -1;
    if (i == E) return strat == 'A' ? full_blue_ok() : 1;
    int u = eu[i], v = ev[i];
    for (int c = 0; c < 2; c++) {
        nb[c][u] |= 1ULL << v; nb[c][v] |= 1ULL << u;
        int ok;
        if (c == 0) ok = !closes(0, u, v, s);
        else ok = (strat == 'A') ? 1 : !closes(1, u, v, t);
        if (ok) { int r = rec(i + 1); if (r) { return r; } }
        nb[c][u] &= ~(1ULL << v); nb[c][v] &= ~(1ULL << u);
    }
    return 0;
}

int main(int argc, char **argv) {
    s = atoi(argv[1]); t = atoi(argv[2]); n = atoi(argv[3]); strat = argv[4][0];
    limit = strtoull(argv[5], 0, 10);
    for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) { eu[E] = i; ev[E] = j; E++; }
    int r = rec(0);
    printf("R(%d,%d) n=%-2d strategy %c: %-14s nodes=%llu\n", s, t, n, strat,
           r == 1 ? "coloring found" : r == 0 ? "NO coloring" : "gave up", (unsigned long long)nodes);
    return 0;
}
