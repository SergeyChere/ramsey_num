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

static int n, K=5; static int FREEZE = -1;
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
static long run(double secs, int allred, int *ok) {
    memset(nb, 0, sizeof nb); memset(color, -1, sizeof color); memset(tabu, 0, sizeof tabu);
    for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) set_color(u, v, allred ? 0 : (rand() & 1));
    long cur = total_mono(); long step = 0; clock_t t0 = clock(); BEST = cur;
    static int cu[4000], cv[4000];
    while (cur > 0 && (MAXSTEPS ? step < MAXSTEPS : (double)(clock() - t0) / CLOCKS_PER_SEC < secs)) {
        step++;
        int bu = -1, bv = -1, bd = 1 << 30, nc = 0, ties = 0;
        for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) {
            int c = color[u][v]; int lose = k5_through(c, u, v);
            if (!lose) continue;
            if (v == FREEZE || u == FREEZE) continue;
            cu[nc] = u; cv[nc] = v; nc++;
            if (tabu[u][v] > step) continue;
            int d = k5_through(1 - c, u, v) - lose;
            if (d < bd) { bd = d; bu = u; bv = v; ties = 1; }
            else if (d == bd && rand() % (++ties) == 0) { bu = u; bv = v; }
        }
        if (bu < 0 || rand() % 100 < 3) { int r = rand() % nc; bu = cu[r]; bv = cv[r];
            bd = k5_through(1 - color[bu][bv], bu, bv) - k5_through(color[bu][bv], bu, bv); }
        set_color(bu, bv, 1 - color[bu][bv]); tabu[bu][bv] = step + 3 + rand() % (n / 2 + 1); cur += bd; if (cur < BEST) BEST = cur;
    }
    *ok = (cur == 0); return step;
}

static const int SETS[10][10] = {
 {1,2,3,5,7,10,13,15,16,17},{1,2,3,5,8,12,13,16,17,19},{1,2,3,5,8,13,15,16,17,19},
 {1,2,3,5,10,13,15,16,17,19},{1,3,5,8,12,13,16,17,18,19},{1,5,8,12,13,14,16,17,18,19},
 {1,4,6,8,11,12,14,18,19,20},{1,4,8,11,12,13,14,18,19,20},{1,5,8,11,12,13,14,18,19,20},
 {1,5,8,12,13,14,17,18,19,20}};
// start: good circulant coloring of K41 + vertex 41, its 41 lines colored greedily
static long start42(int which) {
    memset(nb, 0, sizeof nb); memset(color, -1, sizeof color); memset(tabu, 0, sizeof tabu);
    int red[21] = {0}; for (int i = 0; i < 10; i++) red[SETS[which][i]] = 1;
    for (int u = 0; u < 41; u++) for (int v = u + 1; v < 41; v++) { int d = v - u; if (d > 20) d = 41 - d; set_color(u, v, red[d] ? 0 : 1); }
    int order[41]; for (int i = 0; i < 41; i++) order[i] = i;
    for (int i = 40; i > 0; i--) { int j = rand() % (i + 1); int t = order[i]; order[i] = order[j]; order[j] = t; }
    for (int i = 0; i < 41; i++) { int w = order[i];
        set_color(w, 41, 0); int a = k5_through(0, w, 41);
        set_color(w, 41, 1); int b = k5_through(1, w, 41);
        if (a < b || (a == b && (rand() & 1))) set_color(w, 41, 0); }
    return total_mono();
}
static long search(long maxsteps, long cur, long *beststep) {
    static int cu[4000], cv[4000]; long step = 0, best = cur; *beststep = 0;
    while (cur > 0 && step < maxsteps) {
        step++;
        int bu = -1, bv = -1, bd = 1 << 30, nc = 0, ties = 0;
        for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) {
            int c = color[u][v]; int lose = k5_through(c, u, v);
            if (!lose) continue;
            if (v == FREEZE || u == FREEZE) continue;
            cu[nc] = u; cv[nc] = v; nc++;
            if (tabu[u][v] > step) continue;
            int d = k5_through(1 - c, u, v) - lose;
            if (d < bd) { bd = d; bu = u; bv = v; ties = 1; }
            else if (d == bd && rand() % (++ties) == 0) { bu = u; bv = v; }
        }
        if (bu < 0 || rand() % 100 < 3) { int r = rand() % nc; bu = cu[r]; bv = cv[r];
            bd = k5_through(1 - color[bu][bv], bu, bv) - k5_through(color[bu][bv], bu, bv); }
        set_color(bu, bv, 1 - color[bu][bv]); tabu[bu][bv] = step + 3 + rand() % 22; cur += bd;
        if (cur < best) { best = cur; *beststep = step; }
    }
    return best;
}


static void add_vertex_bal(int w0, int nred_target) {  // exactly nred_target red lines at w0, then frozen
    int order[64]; for (int i = 0; i < w0; i++) order[i] = i;
    for (int i = w0 - 1; i > 0; i--) { int j = rand() % (i + 1); int t = order[i]; order[i] = order[j]; order[j] = t; }
    int r = 0, b = 0, nblue_target = w0 - nred_target;
    for (int i = 0; i < w0; i++) { int w = order[i];
        if (r == nred_target) { set_color(w, w0, 1); b++; continue; }
        if (b == nblue_target) { set_color(w, w0, 0); r++; continue; }
        set_color(w, w0, 0); int a = k5_through(0, w, w0);
        set_color(w, w0, 1); int bb = k5_through(1, w, w0);
        if (a < bb || (a == bb && (rand() & 1))) { set_color(w, w0, 0); r++; } else b++; }
    FREEZE = w0;
}
static void add_vertex(int w0) {  // new vertex w0, lines to 0..w0-1 colored greedily
    int order[64]; for (int i = 0; i < w0; i++) order[i] = i;
    for (int i = w0 - 1; i > 0; i--) { int j = rand() % (i + 1); int t = order[i]; order[i] = order[j]; order[j] = t; }
    for (int i = 0; i < w0; i++) { int w = order[i];
        set_color(w, w0, 0); int a = k5_through(0, w, w0);
        set_color(w, w0, 1); int b = k5_through(1, w, w0);
        if (a < b || (a == b && (rand() & 1))) set_color(w, w0, 0); }
}
// circulant K43 starts: step sets ranked by mono K5 count, pick from the best TOP
static uint32_t top[64]; static int ntop = 0;
static void rank_circ43(int TOP) {
    long sc[64]; int H = 21;
    for (uint32_t S = 1; S < (1u << H); S += 2) {
        memset(nb, 0, sizeof nb); memset(color, -1, sizeof color);
        for (int u = 0; u < 43; u++) for (int v = u + 1; v < 43; v++) { int d = v - u; if (d > H) d = 43 - d; set_color(u, v, ((S >> (d - 1)) & 1) ? 0 : 1); }
        long m = 0; for (int v = 1; v < 43; v++) m += k5_through(color[0][v], 0, v);
        if (ntop < TOP) { top[ntop] = S; sc[ntop++] = m; }
        else { int w = 0; for (int i = 1; i < TOP; i++) if (sc[i] > sc[w]) w = i; if (m < sc[w]) { top[w] = S; sc[w] = m; } }
    }
}
int main(int argc, char **argv) {
    int mode = atoi(argv[1]); long maxsteps = atol(argv[2]); double total = atof(argv[3]); srand(atoi(argv[4]));
    clock_t t0 = clock(); int run = 0; long overall = 1 << 30; int hist[4] = {0};
    if (mode == 2) rank_circ43(30);
    while ((double)(clock() - t0) / CLOCKS_PER_SEC < total) {
        run++; long cur, bs;
        if (mode == 1 || mode == 5) {  // build a good K42 first, then add vertex 43
            n = 42; long s0 = start42(rand() % 10); memset(tabu, 0, sizeof tabu);
            if (search(60000, s0, &bs) != 0) { run--; continue; }
            if (mode == 1) add_vertex(42); else add_vertex_bal(42, 21); n = 43; memset(tabu, 0, sizeof tabu); cur = total_mono();
        } else {
            n = 43; uint32_t S = top[rand() % ntop];
            memset(nb, 0, sizeof nb); memset(color, -1, sizeof color); memset(tabu, 0, sizeof tabu);
            for (int u = 0; u < 43; u++) for (int v = u + 1; v < 43; v++) { int d = v - u; if (d > 21) d = 43 - d; set_color(u, v, ((S >> (d - 1)) & 1) ? 0 : 1); }
            cur = total_mono();
        }
        long best = search(maxsteps, cur, &bs);
        if (best < overall) overall = best;
        hist[best == 0 ? 0 : best <= 2 ? 1 : best <= 5 ? 2 : 3]++;
        printf("mode %d run %2d: start %3ld -> best %ld\n", mode, run, cur, best); fflush(stdout);
        if (best == 0) { printf("!!! GOOD 43-point coloring\n"); FILE *f = fopen("good43.txt", "w");
            for (int u = 0; u < n; u++) { for (int v = 0; v < n; v++) fputc(u == v ? '-' : (color[u][v] == 0 ? 'R' : 'B'), f); fputc('\n', f); } fclose(f); break; }
    }
    printf("SUMMARY mode %d: %d runs, overall best %ld mono K5 (runs ending 0:%d 1-2:%d 3-5:%d >5:%d)\n", mode, run, overall, hist[0], hist[1], hist[2], hist[3]);
    return 0;
}
