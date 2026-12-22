/* verify.c -- independent verification of n10_table.txt (Erdos #23, n=2).
 *
 * For every listed graph: rebuild it from its edge list, check that it is
 * simple and triangle-free, recompute the maximum cut by enumerating ALL
 * 2^n vertex subsets (tfg fixed vertex 0 and used popcounts), check m,
 * maxcut and bipartization, and check the bound bipartization <= 4.
 * Keys must be pairwise distinct, and the S/H/E summary lines must agree
 * with the recomputation.
 * The unique extremal graph is checked edge by edge: every deletion of at
 * most 3 edges still leaves an odd cycle, and some deletion of 4 edges is
 * bipartite.
 * Controls: C5 (bipartization exactly 1) and C5 blown up twice (exactly 4);
 * the latter is also identified with the extremal graph by an independent
 * backtracking isomorphism test.
 */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define MAXN 16
#define MAXE 64
#define MAXG 20000

/* brute force over ALL 2^n subsets, no symmetry reduction */
static int maxcut_full(const uint16_t *adj, int nn) {
    int best = 0;
    for (int S = 0; S < (1 << nn); S++) {
        int cut = 0;
        for (int i = 0; i < nn; i++)
            for (int j = i + 1; j < nn; j++)
                if ((adj[i] >> j & 1) && (((S >> i) & 1) ^ ((S >> j) & 1))) cut++;
        if (cut > best) best = cut;
    }
    return best;
}

static int bipartite(const uint16_t *adj, int nn) {
    int col[MAXN];
    for (int i = 0; i < nn; i++) col[i] = -1;
    for (int s = 0; s < nn; s++) if (col[s] < 0) {
        int q[MAXN], h = 0, t = 0;
        col[s] = 0; q[t++] = s;
        while (h < t) {
            int u = q[h++];
            for (int v = 0; v < nn; v++) if (adj[u] >> v & 1) {
                if (col[v] < 0) { col[v] = col[u] ^ 1; q[t++] = v; }
                else if (col[v] == col[u]) return 0;
            }
        }
    }
    return 1;
}

static int bipartite_after(const uint16_t *adj, int nn, const int *eu, const int *ev, uint32_t del) {
    uint16_t a[MAXN];
    for (int i = 0; i < nn; i++) a[i] = adj[i];
    for (int e = 0; e < 32; e++) if (del >> e & 1) {
        a[eu[e]] &= (uint16_t)~(1u << ev[e]);
        a[ev[e]] &= (uint16_t)~(1u << eu[e]);
    }
    return bipartite(a, nn);
}

static int try_del(const uint16_t *adj, int nn, const int *eu, const int *ev, int m,
                   int start, int left, uint32_t del) {
    if (left == 0) return bipartite_after(adj, nn, eu, ev, del);
    for (int e = start; e <= m - left; e++)
        if (try_del(adj, nn, eu, ev, m, e + 1, left - 1, del | (1u << e))) return 1;
    return 0;
}

/* backtracking isomorphism test */
static int ia[MAXN], ib[MAXN], mapA[MAXN], mapB[MAXN], na, nb;

static int iso_rec(int k) {
    if (k == na) return 1;
    int u = -1;
    for (int i = 0; i < na; i++) if (mapA[i] < 0) { u = i; break; }
    for (int v = 0; v < nb; v++) {
        if (mapB[v] >= 0) continue;
        if (__builtin_popcount(ia[u]) != __builtin_popcount(ib[v])) continue;
        int ok = 1;
        for (int i = 0; i < na && ok; i++) if (mapA[i] >= 0) {
            int j = mapA[i];
            if (((ia[u] >> i) & 1) != ((ib[v] >> j) & 1)) ok = 0;
        }
        if (!ok) continue;
        mapA[u] = v; mapB[v] = u;
        if (iso_rec(k + 1)) return 1;
        mapA[u] = -1; mapB[v] = -1;
    }
    return 0;
}

static int isomorphic(const uint16_t *a, int nn, const uint16_t *b, int mm) {
    if (nn != mm) return 0;
    na = nb = nn;
    for (int i = 0; i < nn; i++) { ia[i] = a[i]; ib[i] = b[i]; mapA[i] = mapB[i] = -1; }
    return iso_rec(0);
}

/* C5 blown up twice: parts {2i, 2i+1}, edges between consecutive parts */
static void build_c5x2(uint16_t *adj) {
    for (int i = 0; i < 10; i++) adj[i] = 0;
    for (int i = 0; i < 5; i++)
        for (int a = 0; a < 2; a++)
            for (int b = 0; b < 2; b++) {
                int u = 2 * i + a, v = 2 * ((i + 1) % 5) + b;
                adj[u] |= (uint16_t)(1u << v);
                adj[v] |= (uint16_t)(1u << u);
            }
}

static int cmp_u64(const void *a, const void *b) {
    uint64_t x = *(const uint64_t *)a, y = *(const uint64_t *)b;
    return (x > y) - (x < y);
}

int main(int argc, char **argv) {
    const char *path = argc > 1 ? argv[1] : "n10_table.txt";
    FILE *f = fopen(path, "r");
    if (!f) { perror(path); return 1; }
    char buf[8192];
    uint64_t keys[MAXG];
    int nkeys = 0, ng = 0, maxb = -1;
    int hist[64] = {0}, h2[64] = {0};
    int sumgraphs = -1, summaxb = -1;
    int elist[MAXG], ne = 0;
    uint16_t extadj[MAXN];
    int extn = 0;
    while (fgets(buf, sizeof buf, f)) {
        if (buf[0] == 'C') continue;
        if (buf[0] == 'S') { sscanf(buf, "S level %*d graphs %d maxbip %d", &sumgraphs, &summaxb); continue; }
        if (buf[0] == 'H') {
            char *p = buf + 1;
            int b, c, adv;
            while (sscanf(p, " %d:%d%n", &b, &c, &adv) == 2) { hist[b] = c; p += adv; }
            continue;
        }
        if (buf[0] == 'E') {
            char *p = buf + 1, *end;
            while (*p) {
                long v = strtol(p, &end, 10);
                if (end == p) break;
                elist[ne++] = (int)v;
                p = end;
            }
            continue;
        }
        if (buf[0] != 'G') continue;
        char *tok = strtok(buf, " \t\n");
        (void)tok;
        int idx = atoi(strtok(NULL, " \t\n"));
        int nn = atoi(strtok(NULL, " \t\n"));
        int m = atoi(strtok(NULL, " \t\n"));
        int mc = atoi(strtok(NULL, " \t\n"));
        int bip = atoi(strtok(NULL, " \t\n"));
        uint64_t key = strtoull(strtok(NULL, " \t\n"), NULL, 16);
        strtok(NULL, " \t\n"); /* ":" */
        uint16_t adj[MAXN];
        for (int i = 0; i < nn; i++) adj[i] = 0;
        int eu[MAXE], ev[MAXE], mm = 0;
        while ((tok = strtok(NULL, " \t\n"))) {
            int u, v;
            if (sscanf(tok, "%d-%d", &u, &v) != 2) { printf("BAD EDGE TOKEN %s\n", tok); return 1; }
            if (u < 0 || v < 0 || u >= nn || v >= nn || u == v) { printf("BAD EDGE %d-%d\n", u, v); return 1; }
            if (adj[u] >> v & 1) { printf("DUPLICATE EDGE %d-%d\n", u, v); return 1; }
            adj[u] |= (uint16_t)(1u << v);
            adj[v] |= (uint16_t)(1u << u);
            eu[mm] = u; ev[mm] = v; mm++;
        }
        if (nn != 10) { printf("BAD n %d\n", nn); return 1; }
        if (mm != m) { printf("MISMATCH m idx %d: %d vs %d\n", idx, m, mm); return 1; }
        for (int i = 0; i < nn; i++)
            for (int j = i + 1; j < nn; j++)
                if ((adj[i] >> j & 1) && (adj[i] & adj[j])) { printf("TRIANGLE idx %d\n", idx); return 1; }
        int mc2 = maxcut_full(adj, nn);
        if (mc2 != mc) { printf("MISMATCH maxcut idx %d: %d vs %d\n", idx, mc, mc2); return 1; }
        if (m - mc != bip) { printf("MISMATCH bip idx %d\n", idx); return 1; }
        if (bip > 4) { printf("BOUND VIOLATED idx %d bip %d\n", idx, bip); return 1; }
        if (bip > maxb) maxb = bip;
        if (bip < 64) h2[bip]++;
        keys[nkeys++] = key;
        ng++;
        if (bip == 4) {
            extn = nn;
            memcpy(extadj, adj, sizeof(uint16_t) * (size_t)nn);
            for (int k = 0; k <= 3; k++)
                if (try_del(adj, nn, eu, ev, mm, 0, k, 0)) { printf("EXTREMAL: %d-edge deletion is bipartite!\n", k); return 1; }
            if (!try_del(adj, nn, eu, ev, mm, 0, 4, 0)) { printf("EXTREMAL: no 4-edge deletion works!\n"); return 1; }
            printf("EXTREMAL idx %d m %d maxcut %d bip %d: no <=3-edge deletion is bipartite, some 4-edge deletion is\n",
                   idx, m, mc, bip);
        }
    }
    fclose(f);
    if (ng != 12172) { printf("BAD graph count %d\n", ng); return 1; }
    if (sumgraphs != ng || summaxb != maxb) { printf("BAD summary %d/%d vs %d/%d\n", sumgraphs, summaxb, ng, maxb); return 1; }
    qsort(keys, (size_t)nkeys, sizeof(uint64_t), cmp_u64);
    for (int i = 1; i < nkeys; i++) if (keys[i] == keys[i - 1]) { printf("DUPLICATE KEY\n"); return 1; }
    for (int b = 0; b < 64; b++) if (hist[b] != h2[b]) { printf("HISTOGRAM MISMATCH at %d: %d vs %d\n", b, hist[b], h2[b]); return 1; }
    if (maxb != 4) { printf("BAD maxb %d\n", maxb); return 1; }
    if (ne != 1 || elist[0] != 12170) { printf("BAD extremal list\n"); return 1; }
    {
        uint16_t c5[MAXN];
        for (int i = 0; i < 5; i++) c5[i] = 0;
        for (int i = 0; i < 5; i++) { c5[i] |= (uint16_t)(1u << ((i + 1) % 5)); c5[(i + 1) % 5] |= (uint16_t)(1u << i); }
        int m5 = 5, mc5 = maxcut_full(c5, 5);
        int e5u[5] = {0, 1, 2, 3, 0}, e5v[5] = {1, 2, 3, 4, 4};
        if (mc5 != 4 || m5 - mc5 != 1) { printf("C5 CONTROL FAILED mc=%d\n", mc5); return 1; }
        if (try_del(c5, 5, e5u, e5v, m5, 0, 0, 0)) { printf("C5: 0 deletions bipartite?\n"); return 1; }
        if (!try_del(c5, 5, e5u, e5v, m5, 0, 1, 0)) { printf("C5: 1 deletion not enough?\n"); return 1; }
        printf("CONTROL C5: maxcut %d, bipartization %d (exact)\n", mc5, m5 - mc5);
    }
    {
        uint16_t b2[MAXN];
        build_c5x2(b2);
        int m2 = 0, eu[MAXE], ev[MAXE], k = 0;
        for (int i = 0; i < 10; i++) m2 += __builtin_popcount(b2[i]);
        m2 /= 2;
        for (int i = 0; i < 10; i++) for (int j = i + 1; j < 10; j++) if (b2[i] >> j & 1) { eu[k] = i; ev[k] = j; k++; }
        if (k != m2) { printf("C5x2 build error\n"); return 1; }
        int mc2 = maxcut_full(b2, 10);
        if (mc2 != 16 || m2 - mc2 != 4) { printf("C5x2 CONTROL FAILED mc=%d m=%d\n", mc2, m2); return 1; }
        for (int d = 0; d <= 3; d++) if (try_del(b2, 10, eu, ev, m2, 0, d, 0)) { printf("C5x2: %d deletions bipartite?\n", d); return 1; }
        if (!try_del(b2, 10, eu, ev, m2, 0, 4, 0)) { printf("C5x2: 4 deletions not enough?\n"); return 1; }
        if (!extn || !isomorphic(extadj, extn, b2, 10)) { printf("EXTREMAL IS NOT C5x2\n"); return 1; }
        printf("CONTROL C5x2: maxcut %d, bipartization %d (exact), isomorphic to extremal graph: yes\n", mc2, m2 - mc2);
    }
    printf("VERIFIED: %d graphs, all triangle-free, all maxcuts recomputed over all 2^10 subsets, max bipartization %d, keys distinct\n", ng, maxb);
    return 0;
}
