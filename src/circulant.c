// Check every circulant 2-coloring of K_n for a monochromatic K_k.
// The color of line (i,j) depends only on the step d = min(|i-j|, n-|i-j|) in 1..floor(n/2);
// for even n the step n/2 (the diameters) is a class of its own.
// Usage: ./circulant n k   -> prints every step set S (red steps) with no mono K_k.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

typedef unsigned __int128 u128;
static int n, k, H;
static u128 nb[2][128];  // nb[c][v]: neighbours of v in color c

static int has_clique(int c, u128 cand, int need) {
    // is there a clique of size `need` inside cand (all pairwise color c)?
    if (need == 0) return 1;
    while (cand) {
        uint64_t lo = (uint64_t)cand;
        int v = lo ? __builtin_ctzll(lo) : 64 + __builtin_ctzll((uint64_t)(cand >> 64));
        cand &= ~((u128)1 << v);
        if (has_clique(c, cand & nb[c][v], need - 1)) return 1;
    }
    return 0;
}

int main(int argc, char **argv) {
    n = atoi(argv[1]); k = atoi(argv[2]); H = n / 2;  // was (n-1)/2: the diameter class was missing for even n
    long found = 0;
    for (uint32_t S = 0; S < (1u << H); S++) {
        // swapping colors gives the same problem: require step 1 to be red
        if (!(S & 1)) continue;
        for (int v = 0; v < n; v++) {
            nb[0][v] = nb[1][v] = 0;
            for (int w = 0; w < n; w++) if (w != v) {
                int d = abs(v - w); if (d > H) d = n - d;
                int c = (S >> (d - 1)) & 1 ? 0 : 1;  // 0 = red, 1 = blue
                nb[c][v] |= (u128)1 << w;
            }
        }
        // by rotation symmetry, any mono K_k can be moved to contain vertex 0
        int bad = 0;
        for (int c = 0; c < 2 && !bad; c++)
            if (has_clique(c, nb[c][0], k - 1)) bad = 1;
        if (!bad) {
            found++;
            if (1) {
                printf("good: red steps =");
                for (int d = 1; d <= H; d++) if ((S >> (d - 1)) & 1) printf(" %d", d);
                printf("\n");
            }
        }
    }
    printf("n=%d k=%d: %ld good circulant colorings (step 1 fixed red)\n", n, k, found);
    return 0;
}
