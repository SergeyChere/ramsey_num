// Built from explore/ls43.c (same search); only main() differs.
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
static int keep_best = 0; static int bestcolor[64][64];  // snapshot of the best state (no effect on the random sequence)
// Search parameters, read from the environment; the defaults are exactly the baseline algorithm.
static int P_TMIN = 3, P_TRANGE = 22, P_NOISE = 3, P_KICK = 0, P_KICKN = 8, P_GTRIES = 1;
static long P_STALL = 0; static int restart_mode = 0; static long restarts_done = 0;
static long envl(const char *k, long d) { const char *v = getenv(k); return v ? atol(v) : d; }
static long start42(int which);
static void kick(void) {  // recolor P_KICKN random lines that sit in some mono K5
    static int ku[4000], kv[4000]; int m = 0;
    for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) if (k5_through(color[u][v], u, v)) { ku[m] = u; kv[m] = v; m++; }
    for (int t = 0; t < P_KICKN && m > 0; t++) { int r = rand() % m; set_color(ku[r], kv[r], 1 - color[ku[r]][kv[r]]); }
}
static long search(long maxsteps, long cur, long *beststep) {
    static int cu[4000], cv[4000]; long step = 0, best = cur, last = 0, local = cur; *beststep = 0;
    while (cur > 0 && step < maxsteps) {
        step++;
        if (P_STALL > 0 && step - last > P_STALL && P_KICK > 0) {   // stuck: restart or kick
            if (P_KICK == 1 && restart_mode == 1) cur = start42(rand() % 10);
            else { kick(); cur = total_mono(); }
            restarts_done++; last = step; local = cur;
        }
        int bu = -1, bv = -1, bd = 1 << 30, nc = 0, ties = 0;
        for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) {
            int c = color[u][v]; int lose = k5_through(c, u, v);
            if (!lose) continue;
            cu[nc] = u; cv[nc] = v; nc++;
            if (tabu[u][v] > step) continue;
            int d = k5_through(1 - c, u, v) - lose;
            if (d < bd) { bd = d; bu = u; bv = v; ties = 1; }
            else if (d == bd && rand() % (++ties) == 0) { bu = u; bv = v; }
        }
        if (nc == 0) break;
        if (bu < 0 || rand() % 100 < P_NOISE) { int r = rand() % nc; bu = cu[r]; bv = cv[r];
            bd = k5_through(1 - color[bu][bv], bu, bv) - k5_through(color[bu][bv], bu, bv); }
        set_color(bu, bv, 1 - color[bu][bv]); tabu[bu][bv] = step + P_TMIN + rand() % P_TRANGE; cur += bd;
        if (cur < local) { local = cur; last = step; }
        if (cur < best) { best = cur; *beststep = step; if (keep_best) memcpy(bestcolor, color, sizeof color); }
    }
    return best;
}


// ---------- weighted search: every monochromatic K5 carries a weight (starts at 1) ----------
// Objective = sum of the weights of the current mono K5. At a local minimum of that sum the
// weights of all current mono K5 grow by 1 ("breakout"); every P_WSMOOTH bumps, all raised
// weights drop by 1 (smoothing). The true count of mono K5 is tracked separately.
static int P_WEIGHTED = 0, P_WSMOOTH = 0;
static long binom[65][6];
static uint32_t *W[2];
static uint32_t *raised; static long nraised = 0, raised_cap = 0;   // entries with weight > 1, packed (color << 20) | rank
static long bumps = 0, wflips = 0;
static void winit(void) {
    for (int i = 0; i <= 64; i++) { binom[i][0] = 1; for (int k = 1; k <= 5; k++) binom[i][k] = i == 0 ? 0 : binom[i - 1][k - 1] + binom[i - 1][k]; }
    long N = binom[n][5];
    for (int c = 0; c < 2; c++) { W[c] = malloc(N * sizeof(uint32_t)); for (long i = 0; i < N; i++) W[c][i] = 1; }
    raised_cap = 1 << 16; raised = malloc(raised_cap * sizeof(uint32_t));
}
static inline uint32_t rank5(int a, int b, int c, int d, int e) {   // any order in, colex rank of the sorted set out
    int x[5] = {a, b, c, d, e};
    for (int i = 1; i < 5; i++) { int t = x[i], j = i - 1; while (j >= 0 && x[j] > t) { x[j + 1] = x[j]; j--; } x[j + 1] = t; }
    return (uint32_t)(binom[x[0]][1] + binom[x[1]][2] + binom[x[2]][3] + binom[x[3]][4] + binom[x[4]][5]);
}
static long wsum_through(int col, int u, int v) {   // sum of weights of the col-colored K5 through u and v
    uint64_t m = nb[col][u] & nb[col][v]; long s = 0;
    while (m) {
        int a = __builtin_ctzll(m); m &= m - 1;
        uint64_t mb = m & nb[col][a];
        while (mb) {
            int b = __builtin_ctzll(mb); mb &= mb - 1;
            uint64_t mc = mb & nb[col][b];
            while (mc) { int c = __builtin_ctzll(mc); mc &= mc - 1; s += W[col][rank5(u, v, a, b, c)]; }
        }
    }
    return s;
}
static void bump_all(void) {   // weight +1 for every current mono K5
    for (int col = 0; col < 2; col++)
        for (int a = 0; a < n; a++) {
            uint64_t ma = nb[col][a] & ~((2ULL << a) - 1);
            while (ma) { int b = __builtin_ctzll(ma); ma &= ma - 1;
                uint64_t mb = ma & nb[col][b];
                while (mb) { int c = __builtin_ctzll(mb); mb &= mb - 1;
                    uint64_t mc = mb & nb[col][c];
                    while (mc) { int d = __builtin_ctzll(mc); mc &= mc - 1;
                        uint64_t md = mc & nb[col][d];
                        while (md) { int e = __builtin_ctzll(md); md &= md - 1;
                            uint32_t r = rank5(a, b, c, d, e);
                            if (W[col][r] == 1) {
                                if (nraised == raised_cap) { raised_cap *= 2; raised = realloc(raised, raised_cap * sizeof(uint32_t)); }
                                raised[nraised++] = ((uint32_t)col << 20) | r;
                            }
                            W[col][r]++;
                        } } } }
        }
    bumps++;
    if (P_WSMOOTH > 0 && bumps % P_WSMOOTH == 0) {   // smoothing: every raised weight drops by 1
        long k = 0;
        for (long i = 0; i < nraised; i++) { uint32_t e = raised[i]; int col = e >> 20; uint32_t r = e & 0xFFFFF;
            if (--W[col][r] > 1) raised[k++] = e; }
        nraised = k;
    }
}
static long search_weighted(long maxsteps, long cur, long *beststep) {
    static int cu[4000], cv[4000]; long step = 0, best = cur; *beststep = 0;
    while (cur > 0 && step < maxsteps) {
        step++;
        int bu = -1, bv = -1, nc = 0, ties = 0; long bdw = 1L << 60, bdc = 0;
        for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) {
            int c = color[u][v]; int lose = k5_through(c, u, v);
            if (!lose) continue;
            cu[nc] = u; cv[nc] = v; nc++;
            if (tabu[u][v] > step) continue;
            long dw = wsum_through(1 - c, u, v) - wsum_through(c, u, v);
            if (dw < bdw) { bdw = dw; bu = u; bv = v; ties = 1; bdc = k5_through(1 - c, u, v) - lose; }
            else if (dw == bdw && rand() % (++ties) == 0) { bu = u; bv = v; bdc = k5_through(1 - c, u, v) - lose; }
        }
        if (nc == 0) break;
        if (rand() % 100 < P_NOISE) {   // random walk move
            int r = rand() % nc; bu = cu[r]; bv = cv[r];
            bdc = k5_through(1 - color[bu][bv], bu, bv) - k5_through(color[bu][bv], bu, bv);
        } else if (bu < 0 || bdw >= 0) {  // local minimum of the weighted objective: raise weights, no flip
            bump_all(); continue;
        }
        set_color(bu, bv, 1 - color[bu][bv]); tabu[bu][bv] = step + P_TMIN + rand() % P_TRANGE; cur += bdc; wflips++;
        if (cur < best) { best = cur; *beststep = step; if (keep_best) memcpy(bestcolor, color, sizeof color); }
    }
    return best;
}
// self-test: with all weights 1, weighted sums must equal the plain counts; ranks must be distinct
static int selftest(void) {
    n = 42; srand(5); memset(nb, 0, sizeof nb); memset(color, -1, sizeof color);
    for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) set_color(u, v, rand() & 1);
    winit(); int bad = 0;
    for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) for (int c = 0; c < 2; c++)
        if (wsum_through(c, u, v) != k5_through(c, u, v)) bad++;
    long N = binom[n][5]; char *seen = calloc(N, 1); long dup = 0, out = 0;
    for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) for (int c = b + 1; c < n; c++) for (int d = c + 1; d < n; d++) for (int e = d + 1; e < n; e++) {
        uint32_t r = rank5(e, c, a, d, b); if (r >= N) out++; else if (seen[r]++) dup++; }
    long tm = total_mono(); bump_all(); long after = 0;
    for (int c = 0; c < 2; c++) for (long i = 0; i < N; i++) after += W[c][i] - 1;
    printf("selftest: sum/count mismatches %d, rank duplicates %ld, out of range %ld, bump raised %ld weights for %ld mono K5\n", bad, dup, out, after, tm);
    return (bad || dup || out || after != tm) ? 1 : 0;
}


// ---------- incremental bookkeeping (BS_FAST=1): same trajectory, cheaper steps ----------
// lose[u][v] = number of mono K5 that contain line (u,v) in its current color. Recomputing it for
// all 861 lines every step is what the plain search does; here it is updated only for the lines
// of the K5 destroyed or created by a flip. Iteration order and random calls are unchanged.
static int P_FAST = 0, P_CHECK = 0; static int lose[64][64];
static void lose_init(void) {
    for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) lose[u][v] = lose[v][u] = k5_through(color[u][v], u, v);
}
static void k5_update(int col, int u, int v, int delta) {   // every col-colored K5 through (u,v): its 10 lines += delta
    uint64_t m = nb[col][u] & nb[col][v];
    while (m) { int a = __builtin_ctzll(m); m &= m - 1;
        uint64_t mb = m & nb[col][a];
        while (mb) { int b = __builtin_ctzll(mb); mb &= mb - 1;
            uint64_t mc = mb & nb[col][b];
            while (mc) { int c = __builtin_ctzll(mc); mc &= mc - 1;
                int p[5] = {u, v, a, b, c};
                for (int i = 0; i < 5; i++) for (int j = i + 1; j < 5; j++) { lose[p[i]][p[j]] += delta; lose[p[j]][p[i]] += delta; }
            } } }
}
static void flip_fast(int u, int v) { int c = color[u][v]; k5_update(c, u, v, -1); set_color(u, v, 1 - c); k5_update(1 - c, u, v, +1); }
static long lose_check(void) { long bad = 0;
    for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) if (lose[u][v] != k5_through(color[u][v], u, v)) bad++;
    return bad; }
static long check_fail = 0;
// P1 (BS_CPEN > 0, fast mode only): soft constraint on the red degree of one point (BS_CENTER) instead
// of frozen lines. Cost = mono K5 + CPEN * |red degree of the center - BS_CTARGET|; lines at the center
// may move even when they sit in no mono K5. best_on_target = fewest mono K5 seen with the degree on target.
static int P_CENTER = -1, P_CTARGET = 21, P_CPEN = 0; static long best_on_target = -1; static int cdeg = 0;
static int pen(int dg) { return P_CPEN * (dg > P_CTARGET ? dg - P_CTARGET : P_CTARGET - dg); }
static long search_fast(long maxsteps, long cur, long *beststep) {
    static int cu[4000], cv[4000]; long step = 0, best = cur, last = 0, local = cur; *beststep = 0;
    lose_init();
    long mono = cur;
    if (P_CPEN) { cdeg = __builtin_popcountll(nb[0][P_CENTER]); cur = mono + pen(cdeg); best = cur;
                  if (cdeg == P_CTARGET) best_on_target = mono; }
    while (cur > 0 && step < maxsteps) {
        step++;
        if (P_STALL > 0 && step - last > P_STALL && P_KICK > 0) {
            if (P_KICK == 1 && restart_mode == 1) cur = start42(rand() % 10);
            else { kick(); cur = total_mono(); }
            lose_init(); restarts_done++; last = step; local = cur;
        }
        int bu = -1, bv = -1, bd = 1 << 30, nc = 0, ties = 0;
        for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) {
            int ls = lose[u][v]; int atc = P_CPEN && (u == P_CENTER || v == P_CENTER);
            if (!ls && !atc) continue;
            cu[nc] = u; cv[nc] = v; nc++;
            if (tabu[u][v] > step) continue;
            int d = k5_through(1 - color[u][v], u, v) - ls;
            if (atc) d += pen(cdeg + (color[u][v] == 0 ? -1 : 1)) - pen(cdeg);
            if (d < bd) { bd = d; bu = u; bv = v; ties = 1; }
            else if (d == bd && rand() % (++ties) == 0) { bu = u; bv = v; }
        }
        if (nc == 0) break;
        if (bu < 0 || rand() % 100 < P_NOISE) { int r = rand() % nc; bu = cu[r]; bv = cv[r];
            bd = k5_through(1 - color[bu][bv], bu, bv) - lose[bu][bv];
            if (P_CPEN && (bu == P_CENTER || bv == P_CENTER)) bd += pen(cdeg + (color[bu][bv] == 0 ? -1 : 1)) - pen(cdeg); }
        if (P_CPEN) {
            int dm = k5_through(1 - color[bu][bv], bu, bv) - lose[bu][bv];
            if (bu == P_CENTER || bv == P_CENTER) cdeg += color[bu][bv] == 0 ? -1 : 1;
            mono += dm;
        }
        flip_fast(bu, bv); tabu[bu][bv] = step + P_TMIN + rand() % P_TRANGE; cur += bd;
        if (P_CPEN && cdeg == P_CTARGET && (best_on_target < 0 || mono < best_on_target)) best_on_target = mono;
        if (P_CHECK && step % P_CHECK == 0) check_fail += lose_check();
        if (cur < local) { local = cur; last = step; }
        if (cur < best) { best = cur; *beststep = step; if (keep_best) memcpy(bestcolor, color, sizeof color); }
    }
    return best;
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

// circulant K43 coloring from a step set S (bit d-1 set = step d red)
static void build_circ43(uint32_t S) {
    memset(nb, 0, sizeof nb); memset(color, -1, sizeof color); memset(tabu, 0, sizeof tabu);
    for (int u = 0; u < 43; u++) for (int v = u + 1; v < 43; v++) { int d = v - u; if (d > 21) d = 43 - d; set_color(u, v, ((S >> (d - 1)) & 1) ? 0 : 1); }
}
static void save(const char *path) {
    FILE *f = fopen(path, "w"); if (!f) return;
    for (int u = 0; u < n; u++) { for (int v = 0; v < n; v++) fputc(u == v ? '-' : (color[u][v] == 0 ? 'R' : 'B'), f); fputc('\n', f); }
    fclose(f);
}
// Benchmark harness: ONE run per call, fully determined by the seed.
//   bench_search rank43                       -> the 30 best circulant K43 step sets, one per line
//   bench_search p1 SEED BUDGET [OUT]         -> 42 points, start: good circulant K41 + greedy point
//   bench_search p2 SEED BUDGET [OUT]         -> 42 points, uniformly random start
//   bench_search p4 SEED BUDGET TOPFILE [OUT] -> 43 points, start: one of the 30 best circulant K43
// Prints one JSON line; writes the coloring to OUT if it reaches 0 mono K5.
int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: see source\n"); return 2; }
    const char *mode = argv[1];
    if (!strcmp(mode, "selftest")) return selftest();
    if (!strcmp(mode, "rank43")) { n = 43; rank_circ43(30); for (int i = 0; i < ntop; i++) printf("%u\n", top[i]); return 0; }
    int seed = atoi(argv[2]); long budget = atol(argv[3]); const char *out = NULL;
    P_TMIN = envl("BS_TMIN", 3); P_TRANGE = envl("BS_TRANGE", 22); P_NOISE = envl("BS_NOISE", 3);
    P_STALL = envl("BS_STALL", 0); P_KICK = envl("BS_KICK", 0); P_KICKN = envl("BS_KICKN", 8); P_GTRIES = envl("BS_GTRIES", 1);
    P_WEIGHTED = envl("BS_WEIGHTED", 0); P_WSMOOTH = envl("BS_WSMOOTH", 0); P_FAST = envl("BS_FAST", 0); P_CHECK = envl("BS_CHECK", 0);
    P_CENTER = envl("BS_CENTER", -1); P_CTARGET = envl("BS_CTARGET", 21); P_CPEN = envl("BS_CPEN", 0);
    if (P_CPEN && (!P_FAST || P_CENTER < 0)) { fprintf(stderr, "BS_CPEN needs BS_FAST=1 and BS_CENTER\n"); return 2; }
    srand(seed);
    long start = 0, bs = 0, best; int which = -1; clock_t t0 = clock();
    if (!strcmp(mode, "p1")) {
        n = 42; which = rand() % 10; start = start42(which); restart_mode = 1;
        if (P_GTRIES > 1) {  // several greedy attachments of the new point, keep the best
            static int sc[64][64]; static uint64_t snb[2][64]; long sb = start;
            memcpy(sc, color, sizeof color); memcpy(snb, nb, sizeof nb);
            for (int t = 1; t < P_GTRIES; t++) { long x = start42(which); if (x < sb) { sb = x; memcpy(sc, color, sizeof color); memcpy(snb, nb, sizeof nb); } }
            memcpy(color, sc, sizeof color); memcpy(nb, snb, sizeof nb); memset(tabu, 0, sizeof tabu); start = sb;
        }
        if (argc > 4) out = argv[4];
    } else if (!strcmp(mode, "p2")) {
        n = 42; memset(nb, 0, sizeof nb); memset(color, -1, sizeof color); memset(tabu, 0, sizeof tabu);
        for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) set_color(u, v, rand() & 1);
        start = total_mono(); if (argc > 4) out = argv[4];
    } else if (!strcmp(mode, "p4")) {
        FILE *f = fopen(argv[4], "r"); unsigned s; while (f && ntop < 64 && fscanf(f, "%u", &s) == 1) top[ntop++] = s; if (f) fclose(f);
        if (ntop == 0) { fprintf(stderr, "no step sets in %s\n", argv[4]); return 2; }
        n = 43; which = rand() % ntop; build_circ43(top[which]); start = total_mono();
        if (argc > 5) out = argv[5];
    } else { fprintf(stderr, "unknown mode %s\n", mode); return 2; }
    const char *dump = getenv("BENCH_DUMP_BEST"); keep_best = dump != NULL;
    if (keep_best) memcpy(bestcolor, color, sizeof color);
    if (P_WEIGHTED) winit();
    best = P_WEIGHTED ? search_weighted(budget, start, &bs) : P_FAST ? search_fast(budget, start, &bs) : search(budget, start, &bs);
    if (dump) { FILE *f = fopen(dump, "w"); if (f) { for (int u = 0; u < n; u++) { for (int v = 0; v < n; v++) fputc(u == v ? '-' : (bestcolor[u][v] == 0 ? 'R' : 'B'), f); fputc('\n', f); } fclose(f); } }
    double secs = (double)(clock() - t0) / CLOCKS_PER_SEC;
    printf("{\"mode\":\"%s\",\"seed\":%d,\"n\":%d,\"start_choice\":%d,\"start\":%ld,\"best\":%ld,\"steps_to_best\":%ld,\"budget\":%ld,\"cpu_secs\":%.2f,\"params\":\"tmin=%d trange=%d noise=%d stall=%ld kick=%d kickn=%d gtries=%d weighted=%d wsmooth=%d fast=%d\",\"check_fail\":%ld,\"restarts\":%ld,\"bumps\":%ld,\"flips\":%ld,\"center\":%d,\"ctarget\":%d,\"cpen\":%d,\"center_deg\":%d,\"best_on_target\":%ld}\n",
           mode, seed, n, which, start, best, bs, budget, secs, P_TMIN, P_TRANGE, P_NOISE, P_STALL, P_KICK, P_KICKN, P_GTRIES, P_WEIGHTED, P_WSMOOTH, P_FAST, check_fail, restarts_done, bumps, wflips,
           P_CENTER, P_CTARGET, P_CPEN, P_CENTER >= 0 ? __builtin_popcountll(nb[0][P_CENTER]) : -1, best_on_target);
    if (best == 0 && out) save(out);   // with BS_CPEN, best == 0 means no mono K5 and the center degree on target
    return 0;
}
