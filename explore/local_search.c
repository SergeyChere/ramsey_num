// Local search for a 2-coloring of K_n with no monochromatic K_5.
// Each step: among lines that sit in some monochromatic K_5, recolor the one whose
// flip lowers the number of mono K_5 the most (tabu list stops it undoing recent flips).
// Usage: ./local_search n seconds seed start   (start: random | circ)
//   circ = start from the circulant coloring of K_n with the fewest mono K_5.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

static int n;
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
static int k5_through(int c, int u, int v) { return tri_count(c, nb[c][u] & nb[c][v]); }

static void set_color(int u, int v, int c) {
    int old = color[u][v];
    if (old >= 0) { nb[old][u] &= ~(1ULL << v); nb[old][v] &= ~(1ULL << u); }
    color[u][v] = color[v][u] = c;
    nb[c][u] |= 1ULL << v; nb[c][v] |= 1ULL << u;
}

static long total_mono(void) {
    long s = 0;
    for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) s += k5_through(color[u][v], u, v);
    return s / 10;
}

int main(int argc, char **argv) {
    n = atoi(argv[1]); double secs = atof(argv[2]); srand(atoi(argv[3]));
    int circ = argc > 4 && strcmp(argv[4], "circ") == 0;
    memset(color, -1, sizeof color);
    if (circ) {  // best circulant start (n odd): try all step sets, keep fewest mono K5
        int H = (n - 1) / 2; long best = -1; uint32_t bestS = 0;
        for (uint32_t S = 1; S < (1u << H); S += 2) {
            memset(nb, 0, sizeof nb); memset(color, -1, sizeof color);
            for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) {
                int d = v - u; if (d > H) d = n - d;
                set_color(u, v, ((S >> (d - 1)) & 1) ? 0 : 1);
            }
            long m = 0;  // mono K5 through vertex 0, times n/5
            for (int v = 1; v < n; v++) m += k5_through(color[0][v], 0, v);
            if (best < 0 || m < best) { best = m; bestS = S; }
        }
        memset(nb, 0, sizeof nb); memset(color, -1, sizeof color);
        for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) {
            int d = v - u; if (d > H) d = n - d;
            set_color(u, v, ((bestS >> (d - 1)) & 1) ? 0 : 1);
        }
    } else {
        for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) set_color(u, v, rand() & 1);
    }
    long cur = total_mono(), best = cur;
    printf("n=%d start(%s): %ld mono K5\n", n, circ ? "circulant" : "random", cur); fflush(stdout);
    clock_t t0 = clock(); long step = 0;
    int cu[2000], cv[2000];
    while ((double)(clock() - t0) / CLOCKS_PER_SEC < secs) {
        if (cur == 0) break;
        step++;
        int bu = -1, bv = -1, bd = 1 << 30, nc = 0, ties = 0;
        for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) {
            int c = color[u][v];
            int lose = k5_through(c, u, v);
            if (!lose) continue;
            cu[nc] = u; cv[nc] = v; nc++;
            if (tabu[u][v] > step) continue;
            int gain = k5_through(1 - c, u, v);
            int d = gain - lose;
            if (d < bd) { bd = d; bu = u; bv = v; ties = 1; }
            else if (d == bd && rand() % (++ties) == 0) { bu = u; bv = v; }
        }
        if (bu < 0 || rand() % 100 < 3) { int r = rand() % nc; bu = cu[r]; bv = cv[r]; bd = k5_through(1 - color[bu][bv], bu, bv) - k5_through(color[bu][bv], bu, bv); }
        set_color(bu, bv, 1 - color[bu][bv]);
        tabu[bu][bv] = step + 8 + rand() % 10;
        cur += bd;
        if (cur < best) { best = cur; }
    }
    double el = (double)(clock() - t0) / CLOCKS_PER_SEC;
    if (cur == 0) printf("n=%d: GOOD coloring found after %ld steps, %.1fs\n", n, step, el);
    else printf("n=%d: not found in %.0fs (%ld steps); best = %ld mono K5\n", n, el, step, best);
    return 0;
}
