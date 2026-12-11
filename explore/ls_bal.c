// Local search for a 2-coloring of K_n with no monochromatic K_5.
// Each step: among lines that sit in some monochromatic K_5, recolor the one whose
// flip lowers the number of mono K_5 the most (tabu list stops it undoing recent flips).
// Usage: ./ls_bal n maxsteps seconds seed      (one run per seed when seconds is tiny)
// LS_BAL=1 (default): balanced random start, moves keep the red/blue balance when they can;
// LS_BAL=2: balanced start, any move; LS_BAL=0: plain random start, any move (control for P5).
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

static int n, K=5;
static uint64_t nb[2][64];
static int color[64][64];
static long tabu[64][64];

static int tri_count(int c, uint64_t m) {  // number of triangles of color c inside set m
    int cnt = 0;
    uint64_t a_set = m;
    while (a_set) {
        int a = __builtin_ctzll(a_set); a_set &= a_set - 1;
        uint64_t b_set = m & nb[c][a] & ~((2ULL << a) - 1);
        while (b_set) {
            int b = __builtin_ctzll(b_set); b_set &= b_set - 1;
            cnt += __builtin_popcountll(m & nb[c][a] & nb[c][b] & ~((2ULL << b) - 1));
        }
    }
    return cnt;
}
// number of mono K5 that contain line (u,v) in color c
static int cl_count(int c, uint64_t m, int need) {
    if (need == 0) return 1;
    int cnt = 0;
    while (m) { int a = __builtin_ctzll(m); m &= m - 1; cnt += cl_count(c, m & nb[c][a], need - 1); }
    return cnt;
}
static int k5_through(int c, int u, int v) { return cl_count(c, nb[c][u] & nb[c][v], K - 2); }

static void set_color(int u, int v, int c) {
    int old = color[u][v];
    if (old >= 0) { nb[old][u] &= ~(1ULL << v); nb[old][v] &= ~(1ULL << u); }
    color[u][v] = color[v][u] = c;
    nb[c][u] |= 1ULL << v; nb[c][v] |= 1ULL << u;
}

static long total_mono(void) {
    long s = 0;
    for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) s += k5_through(color[u][v], u, v);
    return s / (K*(K-1)/2);
}


static long BEST; static long MAXSTEPS = 0;
static int BAL = 1, MODE = 1; static long nred;
static void plain_start(void) {
    for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) set_color(u, v, rand() & 1);
    nred = 0; for (int u = 0; u < n; u++) nred += __builtin_popcountll(nb[0][u]); nred /= 2;
}
static void balanced_start(void) {
    // random coloring, then swap colors along random pairs of lines at one vertex
    // until every red degree is within 1 of (n-1)/2 and total red is within 1 of half
    for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) set_color(u, v, rand() & 1);
    int target = (n - 1) / 2;
    for (long it = 0; it < 2000000; it++) {
        int u = rand() % n, v = rand() % n; if (u == v) continue;
        int du = __builtin_popcountll(nb[0][u]), dv = __builtin_popcountll(nb[0][v]);
        if (color[u][v] == 0 && du > target && dv > target) set_color(u, v, 1);
        else if (color[u][v] == 1 && du < target && dv < target) set_color(u, v, 0);
    }
    nred = 0; for (int u = 0; u < n; u++) nred += __builtin_popcountll(nb[0][u]); nred /= 2;
}
static long run(double secs, int allred, int *ok) {
    memset(nb, 0, sizeof nb); memset(color, -1, sizeof color); memset(tabu, 0, sizeof tabu);
    if (MODE == 0) plain_start(); else balanced_start();
    long half = (long)n * (n - 1) / 4;
    long cur = total_mono(); long step = 0; clock_t t0 = clock(); BEST = cur;
    static int cu[4000], cv[4000];
    while (cur > 0 && (MAXSTEPS ? step < MAXSTEPS : (double)(clock() - t0) / CLOCKS_PER_SEC < secs)) {
        step++;
        int bu = -1, bv = -1, bd = 1 << 30, nc = 0, ties = 0;
        // pass 0 keeps the balance (only lines of the surplus color may flip);
        // if no such line sits in a mono K5, pass 1 allows any line instead of stopping the run
        for (int pass = 0; pass < 2 && nc == 0; pass++) {
            bu = -1; bv = -1; bd = 1 << 30; ties = 0;
            for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) {
                int c = color[u][v]; int lose = k5_through(c, u, v);
                if (!lose) continue;
                if (BAL && pass == 0 && ((nred > half && c != 0) || (nred < half && c != 1))) continue;
                cu[nc] = u; cv[nc] = v; nc++;
                if (tabu[u][v] > step) continue;
                int d = k5_through(1 - c, u, v) - lose;
                if (d < bd) { bd = d; bu = u; bv = v; ties = 1; }
                else if (d == bd && rand() % (++ties) == 0) { bu = u; bv = v; }
            }
        }
        if (nc == 0) break;  // only possible when cur == 0
        if (bu < 0 || rand() % 100 < 3) { int r = rand() % nc; bu = cu[r]; bv = cv[r];
            bd = k5_through(1 - color[bu][bv], bu, bv) - k5_through(color[bu][bv], bu, bv); }
        nred += color[bu][bv] == 0 ? -1 : 1; set_color(bu, bv, 1 - color[bu][bv]); tabu[bu][bv] = step + 3 + rand() % (n / 2 + 1); cur += bd; if (cur < BEST) BEST = cur;
    }
    *ok = (cur == 0); return step;
}
int main(int argc, char **argv) {
    n = atoi(argv[1]); K = 5; MAXSTEPS = atol(argv[2]); double total = atof(argv[3]); srand(atoi(argv[4]));
    if (getenv("LS_BAL")) MODE = atoi(getenv("LS_BAL"));
    BAL = (MODE == 1);
    clock_t t0 = clock(); int runs = 0, ok; long best = 1L << 40; long hist[8] = {0};
    while ((double)(clock() - t0) / CLOCKS_PER_SEC < total) {
        run(1e9, 0, &ok); runs++;
        if (BEST < best) best = BEST;
        int b = BEST == 0 ? 0 : BEST <= 2 ? 1 : BEST <= 5 ? 2 : BEST <= 10 ? 3 : BEST <= 20 ? 4 : BEST <= 50 ? 5 : 6;
        hist[b]++;
        if (ok) { printf("n=%d: GOOD coloring found in run %d!\n", n, runs); break; }
    }
    printf("n=%d mode=%d seed=%s: %d random runs x %ld steps | best = %ld mono K5 | runs ending at 0:%ld 1-2:%ld 3-5:%ld 6-10:%ld 11-20:%ld 21-50:%ld >50:%ld\n",
           n, MODE, argv[4], runs, MAXSTEPS, best, hist[0], hist[1], hist[2], hist[3], hist[4], hist[5], hist[6]);
    return 0;
}
