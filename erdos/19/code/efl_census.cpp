// efl_census.cpp -- exhaustive census of linear spaces on v points and exact
// edge-colouring checks (Erdos-Faber-Lovasz, problem 19).
//
// A linear space on the point set {0,...,v-1} is a family of lines (subsets of
// size >= 2) such that every pair of points lies on exactly one line.
//
// Generation (orderly, point by point): if H is a linear space on v+1 points
// and x is a point of H, then S = H - x (delete x from every line, drop empty
// lines) is a linear space on v points, and the traces of the lines through x
// form a partition of the points of S in which every block is either a
// singleton or exactly a line of S.  Equivalently: choose a matching M of
// pairwise disjoint lines of S; each L in M is replaced by L + {x}, and every
// point outside the union of M gets the pair {p,x}.  Conversely every such
// choice gives a linear space on v+1 points.  Levels up to --levels are
// deduplicated exactly up to isomorphism (hash-invariant buckets plus a
// backtracking isomorphism test).
//
// For later levels a sound canonical filter is used instead of exact dedup:
// a child is kept only when the new point lies in the minimum class of a
// Weisfeiler-Leman colour of H.  Every isomorphism class is still generated at
// least once (for any x in its minimum class), so an exhaustive 13-colouring
// check over the kept children covers every linear space.
//
// Colour check: colour the lines with v colours so that lines meeting in a
// point get different colours (edge colouring of the hypergraph).  Lines
// through one point form a clique.  The b new lines form a clique and, by
// colour symmetry, are fixed to colours 0..b-1; the old lines then need a
// list colouring where line M cannot use colour c < b if M meets block c.
// Decided exactly by backtracking.
//
// Build:  g++ -O2 -march=native -pthread -o efl_census efl_census.cpp
// Usage:  ./efl_census --levels 11 --sweep 13
//         ./efl_census --levels 8 --dump 8 spaces8.txt
//         ./efl_census --check 9 spaces9.txt

#include <algorithm>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

typedef __uint128_t u128;

static const int MAXL = 80;  // max lines: C(13,2) = 78

static inline int popcnt128(u128 x) {
    return __builtin_popcountll((uint64_t)x) + __builtin_popcountll((uint64_t)(x >> 64));
}
static inline int ctz128(u128 x) {
    uint64_t lo = (uint64_t)x;
    if (lo) return __builtin_ctzll(lo);
    return 64 + __builtin_ctzll((uint64_t)(x >> 64));
}

struct Space {
    uint8_t m = 0;
    uint16_t L[MAXL];
};

// ---------------------------------------------------------------------------
// Compact storage of one level
// ---------------------------------------------------------------------------
struct Level {
    std::vector<uint16_t> data;
    std::vector<uint32_t> off;

    Level() { off.push_back(0); }
    size_t size() const { return off.size() - 1; }
    void add(const Space& s) {
        for (int i = 0; i < s.m; i++) data.push_back(s.L[i]);
        off.push_back((uint32_t)data.size());
    }
    void get(size_t i, Space& s) const {
        s.m = (uint8_t)(off[i + 1] - off[i]);
        std::copy(data.begin() + off[i], data.begin() + off[i + 1], s.L);
    }
};

// ---------------------------------------------------------------------------
// Precomputed context for a space on v points
// ---------------------------------------------------------------------------
struct Ctx {
    int v = 0;
    int m = 0;
    u128 thru[16];
    u128 meetLine[MAXL];
    u128 adj[MAXL];
    int deg[MAXL];
    int order[MAXL];

    void init(const Space& s, int v_) {
        v = v_;
        m = s.m;
        for (int p = 0; p < v; p++) thru[p] = 0;
        for (int i = 0; i < m; i++) {
            uint16_t L = s.L[i];
            for (int p = 0; p < v; p++)
                if ((L >> p) & 1) thru[p] |= ((u128)1) << i;
        }
        for (int i = 0; i < m; i++) {
            u128 mm = 0;
            uint16_t L = s.L[i];
            for (int p = 0; p < v; p++)
                if ((L >> p) & 1) mm |= thru[p];
            meetLine[i] = mm;
            adj[i] = mm & ~(((u128)1) << i);
            deg[i] = popcnt128(adj[i]);
        }
        for (int i = 0; i < m; i++) order[i] = i;
        std::sort(order, order + m, [&](int a, int b) { return deg[a] > deg[b]; });
    }
};

// ---------------------------------------------------------------------------
// Extension DFS
// ---------------------------------------------------------------------------
struct Block {
    uint16_t pts;
    int16_t line;
    u128 meet;
};

template <class F>
static void extendDfs(const Ctx& C, const Space& S, int p, uint16_t covered,
                      int b, Block* blk, F& f) {
    while (p < C.v && ((covered >> p) & 1)) p++;
    if (p == C.v) {
        f(b, blk);
        return;
    }
    blk[b] = {(uint16_t)(1u << p), -1, C.thru[p]};
    extendDfs(C, S, p + 1, covered | (1u << p), b + 1, blk, f);

    u128 cand = C.thru[p];
    while (cand) {
        int i = ctz128(cand);
        cand &= cand - 1;
        if (S.L[i] & covered) continue;
        blk[b] = {S.L[i], (int16_t)i, C.meetLine[i]};
        extendDfs(C, S, p + 1, covered | S.L[i], b + 1, blk, f);
    }
}

template <class F>
static void extendAll(const Ctx& C, const Space& S, F f) {
    Block blk[16];
    extendDfs(C, S, 0, 0, 0, blk, f);
}

// ---------------------------------------------------------------------------
// Exact v-colourability
// ---------------------------------------------------------------------------
struct ColorState {
    const Ctx* C;
    const Block* blk;
    int b;
    int colors;
    uint32_t used[MAXL];
    int col[MAXL];
    int maxUsed = 0;
    uint64_t nodes = 0;
    uint64_t nodeLimit = 0;  // 0 = unlimited
    bool aborted = false;
};

// dynamic DSATUR choice among uncoloured lines
static int pickLine(const ColorState& st) {
    const Ctx& C = *st.C;
    int best = -1, bestSat = -1, bestDeg = -1;
    for (int i = 0; i < C.m; i++) {
        if (st.col[i] >= 0) continue;
        int sat = __builtin_popcount(st.used[i]);
        if (sat > bestSat || (sat == bestSat && C.deg[i] > bestDeg)) {
            best = i;
            bestSat = sat;
            bestDeg = C.deg[i];
        }
    }
    return best;
}

static bool colorBt(ColorState& st) {
    const Ctx& C = *st.C;
    if (st.nodeLimit && ++st.nodes > st.nodeLimit) {
        st.aborted = true;
        return false;
    }
    int M = pickLine(st);
    if (M < 0) return true;
    uint32_t full = (1u << st.colors) - 1;
    uint32_t avail = full & ~st.used[M];
    while (avail) {
        int c = __builtin_ctz(avail);
        avail &= avail - 1;
        if (c < st.b && ((st.blk[c].meet >> M) & 1)) continue;
        // colour-class symmetry: a colour may only be introduced in order
        if (c > st.maxUsed + 1) break;
        int oldMax = st.maxUsed;
        if (c == st.maxUsed + 1) st.maxUsed = c;
        st.col[M] = c;
        u128 nb = C.adj[M];
        bool dead = false;
        while (nb && !dead) {
            int N = ctz128(nb);
            nb &= nb - 1;
            st.used[N] |= (1u << c);
        }
        // forward check: no uncoloured neighbour may lose all colours
        nb = C.adj[M];
        while (nb && !dead) {
            int N = ctz128(nb);
            nb &= nb - 1;
            if (st.col[N] < 0 && (full & ~st.used[N]) == 0) dead = true;
        }
        if (!dead && colorBt(st)) return true;
        if (st.aborted) return false;
        st.col[M] = -1;
        st.maxUsed = oldMax;
        nb = C.adj[M];
        while (nb) {
            int N = ctz128(nb);
            nb &= nb - 1;
            u128 n2 = C.adj[N];
            bool other = false;
            while (n2) {
                int N2 = ctz128(n2);
                n2 &= n2 - 1;
                if (N2 != M && st.col[N2] == c) { other = true; break; }
            }
            if (!other) st.used[N] &= ~(1u << c);
        }
    }
    return false;
}

// Greedy attempt in a fixed order (fast path), then exact backtracking.
static bool colorable(const Ctx& C, const Block* blk, int b, int colors,
                      uint64_t nodeLimit = 0, bool* aborted = nullptr) {
    ColorState st;
    st.C = &C;
    st.blk = blk;
    st.b = b;
    st.colors = colors;
    st.maxUsed = b - 1;
    st.nodeLimit = nodeLimit;
    memset(st.used, 0, sizeof(uint32_t) * C.m);
    for (int i = 0; i < C.m; i++) st.col[i] = -1;
    // greedy fast path in the static order
    bool ok = true;
    for (int k = 0; k < C.m && ok; k++) {
        int M = C.order[k];
        uint32_t avail = ((1u << colors) - 1) & ~st.used[M];
        int chosen = -1;
        while (avail) {
            int c = __builtin_ctz(avail);
            avail &= avail - 1;
            if (c < b && ((blk[c].meet >> M) & 1)) continue;
            chosen = c;
            break;
        }
        if (chosen < 0) { ok = false; break; }
        st.col[M] = chosen;
        u128 nb = C.adj[M];
        while (nb) {
            int N = ctz128(nb);
            nb &= nb - 1;
            st.used[N] |= (1u << chosen);
        }
    }
    if (ok) return true;
    for (int i = 0; i < C.m; i++) st.col[i] = -1;
    memset(st.used, 0, sizeof(uint32_t) * C.m);
    bool res = colorBt(st);
    if (aborted) *aborted = st.aborted;
    return res && !st.aborted;
}

// ---------------------------------------------------------------------------
// Hashing helpers
// ---------------------------------------------------------------------------
static inline uint64_t mix(uint64_t x) {
    x += 0x9e3779b97f4a7c15ULL;
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
    return x ^ (x >> 31);
}

// WL point colours of a space (rounds of refinement), deterministic.
static void wlInit(const Space& s, int v, uint64_t* pc, uint64_t* lc) {
    int deg[16] = {0};
    for (int i = 0; i < s.m; i++)
        for (int p = 0; p < v; p++)
            if ((s.L[i] >> p) & 1) deg[p]++;
    for (int i = 0; i < s.m; i++) lc[i] = mix(0x100 + __builtin_popcount(s.L[i]));
    for (int p = 0; p < v; p++) {
        uint64_t a = mix(deg[p]);
        for (int i = 0; i < s.m; i++)
            if ((s.L[i] >> p) & 1) a += mix(lc[i] * 3 + 1);
        pc[p] = mix(a);
    }
}

static void wlRefine(const Space& s, int v, uint64_t* pc, uint64_t* lc, int rounds) {
    for (int round = 0; round < rounds; round++) {
        uint64_t nlc[MAXL], npc[16];
        for (int i = 0; i < s.m; i++) {
            uint64_t a = lc[i];
            for (int p = 0; p < v; p++)
                if ((s.L[i] >> p) & 1) a += mix(pc[p] * 7 + 3);
            nlc[i] = mix(a);
        }
        for (int p = 0; p < v; p++) {
            uint64_t a = pc[p];
            for (int i = 0; i < s.m; i++)
                if ((s.L[i] >> p) & 1) a += mix(nlc[i] * 11 + 5);
            npc[p] = mix(a);
        }
        memcpy(pc, npc, sizeof(uint64_t) * v);
        memcpy(lc, nlc, sizeof(uint64_t) * s.m);
    }
}

static void wlColors(const Space& s, int v, int rounds, uint64_t* pc) {
    uint64_t lc[MAXL];
    wlInit(s, v, pc, lc);
    wlRefine(s, v, pc, lc, rounds);
}

// Sound canonical filter: is the last point in a minimum WL colour class?
// Fast path: a cheap round-0 profile decides most cases; full refinement only
// on ties.
static bool lexLess(const uint64_t* k0, const uint64_t* k1, const uint64_t* k2, int x, int y) {
    if (k0[x] != k0[y]) return k0[x] < k0[y];
    if (k1[x] != k1[y]) return k1[x] < k1[y];
    return k2[x] < k2[y];
}

static bool newPointMinimal(const Space& s, int v) {
    uint64_t pc[16], lc[MAXL], k0[16], k1[16], k2[16];
    wlInit(s, v, pc, lc);
    memcpy(k0, pc, sizeof(uint64_t) * v);
    bool need = false;
    for (int q = 0; q < v - 1; q++)
        if (k0[q] < k0[v - 1]) return false;
        else if (k0[q] == k0[v - 1]) need = true;
    wlRefine(s, v, pc, lc, 1);
    memcpy(k1, pc, sizeof(uint64_t) * v);
    bool need2 = false;
    for (int q = 0; q < v - 1; q++) {
        if (k0[q] == k0[v - 1] && k1[q] < k1[v - 1]) return false;
        if (k0[q] == k0[v - 1] && k1[q] == k1[v - 1]) need2 = true;
    }
    if (!need && !need2) return true;
    wlRefine(s, v, pc, lc, 1);
    memcpy(k2, pc, sizeof(uint64_t) * v);
    for (int q = 0; q < v - 1; q++)
        if (lexLess(k0, k1, k2, q, v - 1)) return false;
    return true;
}

uint64_t invariant(const Space& s, int v) {
    uint64_t pc[16];
    wlColors(s, v, 3, pc);
    uint64_t h = mix(s.m * 131 + 7);
    uint64_t tmp[MAXL];
    for (int i = 0; i < s.m; i++) tmp[i] = mix(__builtin_popcount(s.L[i]) * 17);
    std::sort(tmp, tmp + s.m);
    for (int i = 0; i < s.m; i++) h = mix(h ^ tmp[i]);
    for (int p = 0; p < v; p++) tmp[p] = pc[p];
    std::sort(tmp, tmp + v);
    for (int p = 0; p < v; p++) h = mix(h ^ tmp[p]);
    return h;
}

// ---------------------------------------------------------------------------
// Exact isomorphism test
// ---------------------------------------------------------------------------
struct IsoState {
    const Space* a;
    const Space* b;
    int v;
    int pairA[16][16];
    int pairB[16][16];
    int map[16];
    int lineMap[MAXL];
    uint64_t colA[16], colB[16];
};

static bool isoBt(IsoState& st, int k, const int* order) {
    if (k == st.v) return true;
    int p = order[k];
    for (int q = 0; q < st.v; q++) {
        if (st.colA[p] != st.colB[q]) continue;
        bool used = false;
        for (int j = 0; j < k; j++)
            if (st.map[order[j]] == q) { used = true; break; }
        if (used) continue;
        int undo[16];
        int cnt = 0;
        bool ok = true;
        for (int j = 0; j < k && ok; j++) {
            int p2 = order[j], q2 = st.map[p2];
            int la = st.pairA[p][p2], lb = st.pairB[q][q2];
            if (la < 0 || lb < 0 ||
                __builtin_popcount(st.a->L[la]) != __builtin_popcount(st.b->L[lb])) {
                ok = false;
                break;
            }
            if (st.lineMap[la] == -1) {
                st.lineMap[la] = lb;
                undo[cnt++] = la;
            } else if (st.lineMap[la] != lb) {
                ok = false;
            }
        }
        if (ok) {
            st.map[p] = q;
            if (isoBt(st, k + 1, order)) return true;
            st.map[p] = -1;
        }
        for (int j = 0; j < cnt; j++) st.lineMap[undo[j]] = -1;
    }
    return false;
}

bool isomorphic(const Space& a, const Space& b, int v) {
    if (a.m != b.m) return false;
    IsoState st;
    st.a = &a;
    st.b = &b;
    st.v = v;
    memset(st.pairA, -1, sizeof(st.pairA));
    memset(st.pairB, -1, sizeof(st.pairB));
    for (int i = 0; i < a.m; i++) {
        for (int p = 0; p < v; p++) {
            if (!((a.L[i] >> p) & 1)) continue;
            for (int q = p + 1; q < v; q++)
                if ((a.L[i] >> q) & 1) st.pairA[p][q] = st.pairA[q][p] = i;
        }
        for (int p = 0; p < v; p++) {
            if (!((b.L[i] >> p) & 1)) continue;
            for (int q = p + 1; q < v; q++)
                if ((b.L[i] >> q) & 1) st.pairB[p][q] = st.pairB[q][p] = i;
        }
    }
    for (int i = 0; i < a.m; i++) st.lineMap[i] = -1;
    for (int p = 0; p < v; p++) st.map[p] = -1;
    wlColors(a, v, 3, st.colA);
    wlColors(b, v, 3, st.colB);
    int order[16];
    int cnt[16] = {0};
    for (int p = 0; p < v; p++) order[p] = p;
    for (int p = 0; p < v; p++)
        for (int q = 0; q < v; q++)
            if (st.colA[p] == st.colA[q]) cnt[p]++;
    std::sort(order, order + v, [&](int x, int y) { return cnt[x] < cnt[y]; });
    return isoBt(st, 0, order);
}

// ---------------------------------------------------------------------------
// Dedup table with growth
// ---------------------------------------------------------------------------
struct Dedup {
    std::vector<uint32_t> head;
    std::vector<uint32_t> next;
    std::vector<uint64_t> repKey;
    uint64_t mask = 0;
    size_t reps = 0;

    void init(size_t expected) {
        size_t cap = 16;
        while (cap < expected * 2) cap <<= 1;
        head.assign(cap, 0);
        mask = cap - 1;
    }
    void rehash() {
        size_t cap = head.size() * 2;
        head.assign(cap, 0);
        mask = cap - 1;
        for (size_t r = 0; r < reps; r++) {
            uint64_t s = mix(repKey[r]) & mask;
            next[r] = head[s];
            head[s] = (uint32_t)r + 1;
        }
    }
    template <class Iso>
    bool insert(uint64_t h, uint32_t idx, Iso iso) {
        if ((reps + 1) * 2 > head.size()) rehash();
        uint64_t s = mix(h) & mask;
        for (uint32_t cur = head[s]; cur; cur = next[cur - 1]) {
            uint32_t r = cur - 1;
            if (repKey[r] == h && iso(r)) return false;
        }
        repKey.push_back(h);
        next.push_back(head[s]);
        head[s] = idx + 1;
        reps++;
        return true;
    }
};

// ---------------------------------------------------------------------------
// Level extension: exact dedup (levels) or canonical filter (filterMode)

static void saveLevel(const Level& L, int v, const char* path) {
    FILE* f = fopen(path, "wb");
    uint64_t n = L.size();
    fwrite(&v, sizeof v, 1, f);
    fwrite(&n, sizeof n, 1, f);
    fwrite(L.off.data(), sizeof(uint32_t), L.off.size(), f);
    fwrite(L.data.data(), sizeof(uint16_t), L.data.size(), f);
    fclose(f);
}

static bool loadLevel(Level& L, int& v, const char* path) {
    FILE* f = fopen(path, "rb");
    if (!f) return false;
    if (fread(&v, sizeof v, 1, f) != 1) { fclose(f); return false; }
    uint64_t n = 0;
    if (fread(&n, sizeof n, 1, f) != 1) { fclose(f); return false; }
    L = Level();
    L.off.resize(n + 1);
    if (fread(L.off.data(), sizeof(uint32_t), n + 1, f) != n + 1) { fclose(f); return false; }
    L.data.resize(L.off.back());
    if (fread(L.data.data(), sizeof(uint16_t), L.data.size(), f) != L.data.size()) { fclose(f); return false; }
    fclose(f);
    return true;
}

// ---------------------------------------------------------------------------
static Level extendLevel(const Level& cur, int v, int mode, bool verbose) {
    // mode 0: exact dedup; 1: canonical filter only; 2: filter then exact dedup
    Level filt, next;
    Dedup dd;
    Space s, child;
    Ctx C;
    uint64_t children = 0, isoCalls = 0;
    clock_t t0 = clock();
    if (mode == 0 || mode == 3) dd.init(std::max<size_t>(16, cur.size() * 2));
    for (size_t idx = 0; idx < cur.size(); idx++) {
        cur.get(idx, s);
        C.init(s, v - 1);
        extendAll(C, s, [&](int b, const Block* blk) {
            bool isMatched[MAXL] = {false};
            for (int j = 0; j < b; j++)
                if (blk[j].line >= 0) isMatched[blk[j].line] = true;
            int nm = 0;
            for (int i = 0; i < s.m; i++)
                if (!isMatched[i]) child.L[nm++] = s.L[i];
            for (int j = 0; j < b; j++)
                child.L[nm++] = blk[j].pts | (uint16_t)(1u << (v - 1));
            child.m = (uint8_t)nm;
            children++;
            if (mode == 1) {
                if (!newPointMinimal(child, v)) return;
                filt.add(child);
                return;
            }
            if (mode == 3 && !newPointMinimal(child, v)) return;
            uint64_t h = invariant(child, v);
            uint32_t newIdx = (uint32_t)next.size();
            bool ins = dd.insert(h, newIdx, [&](uint32_t r) {
                Space rep;
                next.get(r, rep);
                isoCalls++;
                return isomorphic(child, rep, v);
            });
            if (ins) next.add(child);
        });
    }
    if (mode == 1) {
        if (verbose)
            fprintf(stderr, "level %d: %zu filtered (%llu children, %.1fs)\n", v, filt.size(),
                    (unsigned long long)children, (double)(clock() - t0) / CLOCKS_PER_SEC);
        return filt;
    }
    if (mode == 2) {
        dd.init(std::max<size_t>(16, filt.size() * 2));
        for (size_t i = 0; i < filt.size(); i++) {
            filt.get(i, s);
            uint64_t h = invariant(s, v);
            uint32_t newIdx = (uint32_t)next.size();
            bool ins = dd.insert(h, newIdx, [&](uint32_t r) {
                Space rep;
                next.get(r, rep);
                isoCalls++;
                return isomorphic(s, rep, v);
            });
            if (ins) next.add(s);
        }
    }
    if (verbose)
        fprintf(stderr,
                "level %d: %zu classes (%llu children, %llu iso tests, %.1fs)\n", v,
                next.size(), (unsigned long long)children, (unsigned long long)isoCalls,
                (double)(clock() - t0) / CLOCKS_PER_SEC);
    return next;
}

// ---------------------------------------------------------------------------
// Sweep
// ---------------------------------------------------------------------------
struct SweepResult {
    std::vector<uint64_t> inst;   // children per m
    std::vector<uint64_t> acc;    // accepted by the canonical filter per m
    std::vector<uint64_t> noncol; // non-colourable per m
    std::vector<uint64_t> sum;    // checksum of accepted children per m
    uint64_t total = 0;
    uint64_t noncolTotal = 0;
    uint64_t hardCount = 0;
    std::vector<Space> hardSpaces;
    Space witness;
    bool hasWitness = false;
};

static uint64_t spaceHash(const Space& s) {
    uint64_t h = mix(s.m);
    for (int i = 0; i < s.m; i++) h = mix(h ^ (s.L[i] * 2ULL + __builtin_popcount(s.L[i])));
    return h;
}

static SweepResult sweep(const Level& cur, int v, int mmin, int mmax, int threads,
                         uint64_t nodeLimit = 20000000ULL,
                         size_t skip = 0, size_t limit = SIZE_MAX,
                         Level* acceptedOut = nullptr, bool dedupAccepted = false) {
    SweepResult res;
    res.inst.assign(MAXL + 2, 0);
    res.acc.assign(MAXL + 2, 0);
    res.noncol.assign(MAXL + 2, 0);
    res.sum.assign(MAXL + 2, 0);
    int T = std::max(1, threads);
    std::vector<SweepResult> loc(T);
    for (auto& r : loc) {
        r.inst.assign(MAXL + 2, 0);
        r.acc.assign(MAXL + 2, 0);
        r.noncol.assign(MAXL + 2, 0);
        r.sum.assign(MAXL + 2, 0);
    }
    size_t end = std::min(cur.size(), skip + limit);
    std::vector<Level> accDump(threads);
    std::atomic<size_t> cursor(skip);
    std::mutex hardMutex;
    std::vector<Space> hard;
    static const size_t HARD_KEEP = 4000000;
    auto work = [&](int t) {
        SweepResult& R = loc[t];
        Space s, child;
        Ctx C;
        while (true) {
            size_t idx = cursor.fetch_add(1);
            if (idx >= end) break;
            cur.get(idx, s);
            C.init(s, v - 1);
            extendAll(C, s, [&](int b, const Block* blk) {
                bool isMatched[MAXL] = {false};
                for (int j = 0; j < b; j++)
                    if (blk[j].line >= 0) isMatched[blk[j].line] = true;
                int nm = 0;
                for (int i = 0; i < s.m; i++)
                    if (!isMatched[i]) child.L[nm++] = s.L[i];
                for (int j = 0; j < b; j++)
                    child.L[nm++] = blk[j].pts | (uint16_t)(1u << (v - 1));
                child.m = (uint8_t)nm;
                int mH = child.m;
                R.inst[mH]++;
                R.total++;
                if (!newPointMinimal(child, v)) return;
                R.acc[mH]++;
                R.sum[mH] += spaceHash(child);
                if (acceptedOut) accDump[t].add(child);
                if (mH < mmin || mH > mmax) return;
                bool aborted = false;
                if (!colorable(C, blk, b, v, nodeLimit, &aborted)) {
                    if (aborted) {
                        std::lock_guard<std::mutex> lk(hardMutex);
                        if (hard.size() < HARD_KEEP) hard.push_back(child);
                        R.hardCount++;
                        return;
                    }
                    R.noncol[mH]++;
                    R.noncolTotal++;
                    if (!R.hasWitness) {
                        R.hasWitness = true;
                        R.witness = child;
                    }
                }
            });
        }
    };
    std::vector<std::thread> th;
    for (int t = 0; t < T; t++) th.emplace_back(work, t);
    for (auto& x : th) x.join();
    for (auto& r : loc) {
        for (int m = 0; m <= MAXL + 1; m++) {
            res.inst[m] += r.inst[m];
            res.acc[m] += r.acc[m];
            res.noncol[m] += r.noncol[m];
            res.sum[m] += r.sum[m];
        }
        res.total += r.total;
        res.noncolTotal += r.noncolTotal;
        res.hardCount += r.hardCount;
        if (!res.hasWitness && r.hasWitness) {
            res.hasWitness = true;
            res.witness = r.witness;
        }
    }
    res.hardSpaces = hard;
    if (acceptedOut) {
        // concatenate per-thread dumps
        for (auto& A : accDump)
            for (size_t i = 0; i < A.size(); i++) {
                Space sp;
                A.get(i, sp);
                acceptedOut->add(sp);
            }
        if (dedupAccepted) {
            Level dedup;
            Dedup dd;
            dd.init(std::max<size_t>(16, acceptedOut->size() * 2));
            Space sp;
            for (size_t i = 0; i < acceptedOut->size(); i++) {
                acceptedOut->get(i, sp);
                uint64_t h = invariant(sp, v);
                uint32_t newIdx = (uint32_t)dedup.size();
                bool ins = dd.insert(h, newIdx, [&](uint32_t r) {
                    Space rep;
                    dedup.get(r, rep);
                    return isomorphic(sp, rep, v);
                });
                if (ins) dedup.add(sp);
            }
            *acceptedOut = std::move(dedup);
        }
    }
    return res;
}

// ---------------------------------------------------------------------------
static void printSpace(const Space& s) {
    for (int i = 0; i < s.m; i++) {
        printf("{");
        for (int p = 0; p < 16; p++)
            if ((s.L[i] >> p) & 1) printf("%d ", p);
        printf("} ");
    }
    printf("\n");
}

static bool spaceColorable(const Space& s, int v, int colors) {
    Ctx C;
    C.init(s, v);
    Block blk[1];
    blk[0] = {0, -1, 0};
    return colorable(C, blk, 0, colors);
}

int main(int argc, char** argv) {
    int levels = 10;
    int sweepV = 0;
    int mmin = 0, mmax = MAXL;
    int threads = (int)std::thread::hardware_concurrency();
    int dumpV = -1;
    const char* dumpPath = nullptr;
    const char* checkPath = nullptr;
    int checkV = 0;
    int checkColors = -1;
    const char* outPath = nullptr;
    const char* acceptedPath = nullptr;
    const char* saveLevelPath = nullptr;
    const char* loadLevelPath = nullptr;
    int startV = 0;
    int lastMode = 0;
    int levelsMode = 0;
    size_t skip = 0, limit = SIZE_MAX;
    int chunkIndex = -1, chunks = 0;
    uint64_t nodeLimit = 20000000ULL;
    int pminM = -1, pmaxM = -1;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--levels") && i + 1 < argc) levels = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--sweep") && i + 1 < argc) sweepV = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--mmin") && i + 1 < argc) mmin = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--mmax") && i + 1 < argc) mmax = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--threads") && i + 1 < argc) threads = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--dump") && i + 2 < argc) { dumpV = atoi(argv[++i]); dumpPath = argv[++i]; }
        else if (!strcmp(argv[i], "--check") && i + 2 < argc) { checkV = atoi(argv[++i]); checkPath = argv[++i]; }
        else if (!strcmp(argv[i], "--colors") && i + 1 < argc) checkColors = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--out") && i + 1 < argc) outPath = argv[++i];
        else if (!strcmp(argv[i], "--filter-levels")) levelsMode = 1;
        else if (!strcmp(argv[i], "--dump-accepted") && i + 1 < argc) acceptedPath = argv[++i];
        else if (!strcmp(argv[i], "--save-level") && i + 1 < argc) saveLevelPath = argv[++i];
        else if (!strcmp(argv[i], "--load-level") && i + 1 < argc) loadLevelPath = argv[++i];
        else if (!strcmp(argv[i], "--start-v") && i + 1 < argc) startV = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--last-mode") && i + 1 < argc) lastMode = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--chunks") && i + 1 < argc) chunks = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--chunk-index") && i + 1 < argc) chunkIndex = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--node-limit") && i + 1 < argc) nodeLimit = strtoull(argv[++i], nullptr, 10);
        else if (!strcmp(argv[i], "--pmin-m") && i + 1 < argc) pminM = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--pmax-m") && i + 1 < argc) pmaxM = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--skip") && i + 1 < argc) skip = (size_t)atoll(argv[++i]);
        else if (!strcmp(argv[i], "--limit") && i + 1 < argc) limit = (size_t)atoll(argv[++i]);
        else { fprintf(stderr, "unknown option %s\n", argv[i]); return 1; }
    }
    if (checkPath) {
        FILE* f = fopen(checkPath, "r");
        if (!f) { fprintf(stderr, "cannot open %s\n", checkPath); return 1; }
        int colors = checkColors < 0 ? checkV : checkColors;
        char buf[8192];
        long count = 0, bad = 0, noncol = 0;
        while (fgets(buf, sizeof buf, f)) {
            Space s;
            s.m = 0;
            char* p = buf;
            while (*p) {
                while (*p == ' ') p++;
                if (*p == '\n' || !*p) break;
                s.L[s.m++] = (uint16_t)strtol(p, &p, 10);
            }
            bool ok = true;
            int pair[16][16] = {{0}};
            for (int i = 0; i < s.m; i++) {
                for (int a = 0; a < checkV; a++)
                    if ((s.L[i] >> a) & 1)
                        for (int b = a + 1; b < checkV; b++)
                            if ((s.L[i] >> b) & 1) {
                                if (pair[a][b]) ok = false;
                                pair[a][b] = 1;
                            }
            }
            for (int a = 0; a < checkV; a++)
                for (int b = a + 1; b < checkV; b++)
                    if (!pair[a][b]) ok = false;
            count++;
            if (!ok) {
                bad++;
                printf("NOT A LINEAR SPACE: %s", buf);
            } else if (!spaceColorable(s, checkV, colors)) {
                noncol++;
                printf("NONCOLORABLE with %d colours: %s", colors, buf);
            }
        }
        fclose(f);
        printf("checked=%ld invalid=%ld noncolorable=%ld colours=%d\n", count, bad, noncol, colors);
        return (bad || noncol) ? 1 : 0;
    }
    Level cur;
    int curV = 1;
    if (loadLevelPath) {
        if (!loadLevel(cur, curV, loadLevelPath)) { fprintf(stderr, "cannot load %s\n", loadLevelPath); return 1; }
        if (startV) curV = startV;
        printf("loaded level v=%d classes=%zu\n", curV, cur.size());
    } else {
        Space s;
        s.m = 0;
        cur.add(s);
        printf("v=1 classes=%zu\n", cur.size());
    }
    for (int v = curV + 1; v <= levels; v++) {
        int mode = (v == levels && lastMode) ? lastMode : levelsMode;
        cur = extendLevel(cur, v, mode, true);
        printf("v=%d classes=%zu\n", v, cur.size());
        fflush(stdout);
        if (v == dumpV && dumpPath) {
            FILE* f = fopen(dumpPath, "w");
            Space s;
            for (size_t i = 0; i < cur.size(); i++) {
                cur.get(i, s);
                for (int j = 0; j < s.m; j++) fprintf(f, "%d ", s.L[j]);
                fprintf(f, "\n");
            }
            fclose(f);
        }
    }
    int haveV = std::max(levels, curV);
    if (saveLevelPath) {
        saveLevel(cur, haveV, saveLevelPath);
        printf("saved level v=%d classes=%zu to %s\n", haveV, cur.size(), saveLevelPath);
    }
    if (sweepV > haveV) {
        // canonical filter for the levels between `haveV` and sweepV-1
        for (int v = haveV + 1; v < sweepV; v++) {
            cur = extendLevel(cur, v, 1, true);
            printf("v=%d canonical-filtered=%zu\n", v, cur.size());
            fflush(stdout);
        }
        if (pminM >= 0 || pmaxM >= 0) {
            Level pc;
            Space sp;
            int lo = pminM < 0 ? 0 : pminM, hi = pmaxM < 0 ? MAXL : pmaxM;
            for (size_t i = 0; i < cur.size(); i++) {
                cur.get(i, sp);
                if (sp.m >= lo && sp.m <= hi) pc.add(sp);
            }
            printf("parent m-filter [%d,%d]: %zu of %zu parents kept\n", lo, hi, pc.size(), cur.size());
            cur = std::move(pc);
        }
        if (chunks > 0 && chunkIndex >= 0) {
            size_t n = cur.size();
            skip = (size_t)chunkIndex * n / (size_t)chunks;
            limit = (size_t)(chunkIndex + 1) * n / (size_t)chunks - skip;
        }
        printf("sweeping v=%d over %zu parents, chunk %d/%d [%zu,+%zu) (m in [%d,%d], threads=%d)\n",
               sweepV, cur.size(), chunkIndex, chunks, skip, limit, mmin, mmax, threads);
        fflush(stdout);
        clock_t t0 = clock();
        Level accepted;
        SweepResult r = sweep(cur, sweepV, mmin, mmax, threads, nodeLimit, skip, limit,
                              acceptedPath ? &accepted : nullptr, true);
        if (acceptedPath) {
            FILE* f = fopen(acceptedPath, "w");
            Space sp;
            for (size_t i = 0; i < accepted.size(); i++) {
                accepted.get(i, sp);
                for (int j = 0; j < sp.m; j++) fprintf(f, "%d ", sp.L[j]);
                fprintf(f, "\n");
            }
            fclose(f);
            printf("accepted classes written: %zu\n", accepted.size());
        }
        printf("SWEEP v=%d total_children=%llu noncolourable=%llu hard=%llu (%.1fs)\n", sweepV,
               (unsigned long long)r.total, (unsigned long long)r.noncolTotal,
               (unsigned long long)r.hardCount, (double)(clock() - t0) / CLOCKS_PER_SEC);
        if (!r.hardSpaces.empty() && outPath) {
            std::string hp = std::string(outPath) + ".hard";
            FILE* hf = fopen(hp.c_str(), "w");
            for (auto& h : r.hardSpaces) {
                for (int j = 0; j < h.m; j++) fprintf(hf, "%d ", h.L[j]);
                fprintf(hf, "\n");
            }
            fclose(hf);
            printf("hard instances written to %s (%zu)\n", hp.c_str(), r.hardSpaces.size());
        }
        printf("m instances accepted noncol checksum\n");
        uint64_t totAcc = 0, totChecked = 0;
        for (int m = 0; m <= MAXL + 1; m++) {
            if (!r.inst[m]) continue;
            uint64_t checked = (m >= mmin && m <= mmax) ? r.acc[m] : 0;
            totAcc += r.acc[m];
            totChecked += checked;
            printf("%d %llu %llu %llu %llu\n", m, (unsigned long long)r.inst[m],
                   (unsigned long long)r.acc[m], (unsigned long long)checked,
                   (unsigned long long)r.sum[m]);
        }
        printf("TOTAL accepted=%llu checked=%llu\n", (unsigned long long)totAcc,
               (unsigned long long)totChecked);
        if (r.hasWitness) {
            printf("NONCOLORABLE WITNESS:\n");
            printSpace(r.witness);
        }
        if (outPath) {
            FILE* f = fopen(outPath, "w");
            fprintf(f, "# sweep v=%d mmin=%d mmax=%d threads=%d\n", sweepV, mmin, mmax, threads);
            fprintf(f, "# m instances accepted noncol checksum\n");
            for (int m = 0; m <= MAXL + 1; m++)
                if (r.inst[m])
                    fprintf(f, "%d %llu %llu %llu %llu\n", m,
                            (unsigned long long)r.inst[m],
                            (unsigned long long)r.acc[m],
                            (unsigned long long)r.noncol[m],
                            (unsigned long long)r.sum[m]);
            fprintf(f, "# total_children %llu\n", (unsigned long long)r.total);
            fprintf(f, "# noncolourable %llu\n", (unsigned long long)r.noncolTotal);
            fclose(f);
        }
    }
    return 0;
}
