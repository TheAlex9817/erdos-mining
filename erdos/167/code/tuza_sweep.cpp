// tuza_sweep.cpp -- exhaustive census for Tuza's conjecture  tau(G) <= 2 nu(G)
// (Erdos problem #167), for all graphs on at most 11 vertices read as graph6
// from stdin.
//
// Definitions (G finite simple graph):
//   nu(G) = maximum number of pairwise edge-disjoint triangles,
//   tau(G) = minimum number of edges meeting every triangle.
// Tuza's conjecture: tau(G) <= 2 nu(G) for every G.
//
// Modes:
//   sweep : for every input graph construct a packing P and a cover C with
//           |C| <= 2|P| (a certificate of tau <= 2 nu); if the greedy
//           construction fails, fall back to exact branch-and-bound and use
//           the optimal witnesses.  Any graph with tau > 2 nu would be
//           reported as COUNTEREXAMPLE.
//   exact : exact (nu, tau) by branch-and-bound, full distribution and every
//           graph with tau = 2 nu emitted.
//
// Design notes:
//   * n <= 11 so the edge set fits a 64-bit mask (55 edges).
//   * Triangles are 64-bit edge masks plus edge ids and vertex triple.
//   * Greedy packing tries several deterministic triangle orders and keeps
//     the largest packing.  Greedy cover repeatedly picks an edge in the
//     largest number of still-uncovered triangles.
//   * Exact nu: include/exclude on the first available triangle, pruned by a
//     greedy packing of the remaining triangles.
//   * Exact tau: branch on the three edges of a first uncovered triangle,
//     pruned by a greedy packing lower bound (tau >= nu on sub-hypergraphs)
//     and the best cover so far (greedy cover first).
//   * Parallel: stdin is split into blocks handed to worker threads; every
//     aggregate is order independent (counts, extrema, histograms) and
//     certificate lines carry a stream sequence number and are sorted before
//     writing, so output does not depend on the thread count.
//
// Build: g++ -O3 -march=native -std=c++17 -pthread -o tuza_sweep tuza_sweep.cpp
//
// Usage:
//   geng -q 11 | ./tuza_sweep sweep --max-n 11 --threads 16
//   geng -q 10 | ./tuza_sweep exact --max-n 10 --threads 16 --extremal-out extremal.txt

#include <algorithm>
#include <atomic>
#include <cinttypes>
#include <condition_variable>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <map>
#include <mutex>
#include <string>
#include <thread>
#include <utility>
#include <vector>

static constexpr int MAXN = 11;
static constexpr int MAXE = MAXN * (MAXN - 1) / 2;              // 55
static constexpr int MAXT = MAXN * (MAXN - 1) * (MAXN - 2) / 6; // 165

// ---------------------------------------------------------------------------
// Graph
// ---------------------------------------------------------------------------
struct Graph {
    int n = 0;
    int m = 0;
    uint16_t adj[MAXN]{};
    int eid[MAXN][MAXN]{};
};

static void graph_reset(Graph& g, int n) {
    g.n = n;
    g.m = 0;
    for (int i = 0; i < MAXN; ++i) g.adj[i] = 0;
    int k = 0;
    for (int u = 0; u < n; ++u)
        for (int v = u + 1; v < n; ++v) g.eid[u][v] = g.eid[v][u] = k++;
}

static bool parse_graph6(const char* s, int len, Graph& g) {
    if (len < 1) return false;
    int n = (unsigned char)s[0] - 63;
    if (n < 0 || n > MAXN) return false;
    int nbits = n * (n - 1) / 2;
    int nbytes = (nbits + 5) / 6;
    if (len < 1 + nbytes) return false;
    graph_reset(g, n);
    int k = 0;
    // graph6 bit order: upper triangle of the adjacency matrix, column by
    // column, i.e. for j = 1..n-1, for i = 0..j-1: bit (i,j).
    for (int j = 1; j < n; ++j) {
        for (int i = 0; i < j; ++i) {
            int val = ((unsigned char)s[1 + k / 6] - 63) >> (5 - (k % 6)) & 1;
            if (val) {
                g.adj[i] |= (uint16_t)(1u << j);
                g.adj[j] |= (uint16_t)(1u << i);
                g.m++;
            }
            ++k;
        }
    }
    return true;
}

// ---------------------------------------------------------------------------
// Triangles
// ---------------------------------------------------------------------------
struct Tri {
    uint64_t mask;
    uint8_t e[3];
    uint8_t v[3];
};

static int enum_triangles(const Graph& g, Tri* out) {
    int ntri = 0;
    for (int u = 0; u < g.n; ++u) {
        for (int v = u + 1; v < g.n; ++v) {
            if (!((g.adj[u] >> v) & 1)) continue;
            uint16_t common =
                (uint16_t)(g.adj[u] & g.adj[v] & ~(uint16_t)((1u << (v + 1)) - 1));
            while (common) {
                int w = __builtin_ctz(common);
                common &= (uint16_t)(common - 1);
                Tri& t = out[ntri++];
                t.e[0] = (uint8_t)g.eid[u][v];
                t.e[1] = (uint8_t)g.eid[u][w];
                t.e[2] = (uint8_t)g.eid[v][w];
                t.v[0] = (uint8_t)u;
                t.v[1] = (uint8_t)v;
                t.v[2] = (uint8_t)w;
                t.mask = (1ull << t.e[0]) | (1ull << t.e[1]) | (1ull << t.e[2]);
            }
        }
    }
    return ntri;
}

// ---------------------------------------------------------------------------
// Greedy heuristics
// ---------------------------------------------------------------------------
static int pack_greedy(const Tri* T, int ntri, const int* order, uint64_t used) {
    int p = 0;
    for (int k = 0; k < ntri; ++k) {
        int i = order[k];
        if (!(T[i].mask & used)) {
            used |= T[i].mask;
            ++p;
        }
    }
    return p;
}

static void shuffle_order(int* order, int ntri, uint64_t& seed) {
    for (int i = 0; i < ntri; ++i) order[i] = i;
    for (int i = ntri - 1; i > 0; --i) {
        seed ^= seed << 13;
        seed ^= seed >> 7;
        seed ^= seed << 17;
        int j = (int)(seed % (uint64_t)(i + 1));
        std::swap(order[i], order[j]);
    }
}

static constexpr int NSHUFFLE = 6;
static constexpr uint64_t SHUFFLE_SEED = 0x9e3779b97f4a7c15ull;

// Best greedy packing.  Returns its size; if tri_out is given it receives the
// triangle indices of the packing.
static int pack_best(const Tri* T, int ntri, std::vector<int>* tri_out) {
    int order[MAXT];
    int best_p = -1;
    int best_order = -1;
    for (int i = 0; i < ntri; ++i) order[i] = i;
    best_p = pack_greedy(T, ntri, order, 0);
    best_order = 0;
    for (int i = 0; i < ntri; ++i) order[i] = ntri - 1 - i;
    int p = pack_greedy(T, ntri, order, 0);
    if (p > best_p) {
        best_p = p;
        best_order = 1;
    }
    uint64_t seed = SHUFFLE_SEED;
    for (int t = 0; t < NSHUFFLE; ++t) {
        shuffle_order(order, ntri, seed);
        p = pack_greedy(T, ntri, order, 0);
        if (p > best_p) {
            best_p = p;
            best_order = 2 + t;
        }
    }
    if (tri_out) {
        tri_out->clear();
        if (best_order == 0) {
            for (int i = 0; i < ntri; ++i) order[i] = i;
        } else if (best_order == 1) {
            for (int i = 0; i < ntri; ++i) order[i] = ntri - 1 - i;
        } else {
            uint64_t s = SHUFFLE_SEED;
            for (int t = 0; t <= best_order - 2; ++t) shuffle_order(order, ntri, s);
        }
        uint64_t used = 0;
        for (int k = 0; k < ntri; ++k) {
            int i = order[k];
            if (!(T[i].mask & used)) {
                used |= T[i].mask;
                tri_out->push_back(i);
            }
        }
    }
    return best_p;
}

// Greedy edge cover of the triangles; chosen edges appended to cover.
static int cover_greedy(const Tri* T, int ntri, std::vector<int>* cover) {
    bool alive[MAXT];
    for (int i = 0; i < ntri; ++i) alive[i] = true;
    int cnt[MAXE];
    int left = ntri;
    int size = 0;
    while (left > 0) {
        for (int e = 0; e < MAXE; ++e) cnt[e] = 0;
        for (int i = 0; i < ntri; ++i) {
            if (!alive[i]) continue;
            ++cnt[T[i].e[0]];
            ++cnt[T[i].e[1]];
            ++cnt[T[i].e[2]];
        }
        int best = -1, bestc = -1;
        for (int e = 0; e < MAXE; ++e) {
            if (cnt[e] > bestc) {
                bestc = cnt[e];
                best = e;
            }
        }
        if (best < 0 || bestc <= 0) break;
        if (cover) cover->push_back(best);
        ++size;
        for (int i = 0; i < ntri; ++i) {
            if (alive[i] && ((T[i].mask >> best) & 1)) {
                alive[i] = false;
                --left;
            }
        }
    }
    return size;
}

// ---------------------------------------------------------------------------
// Exact branch and bound
// ---------------------------------------------------------------------------
struct Exact {
    const Tri* T = nullptr;
    int ntri = 0;
    int nu_best = 0, tau_best = 0;
    std::vector<int> nu_cur, nu_sol;
    std::vector<int> tau_cur, tau_sol;
    uint64_t edge_cover[MAXE][3]{};

    void nu_rec(int start, uint64_t used) {
        // Valid upper bound for the packing on the remaining triangles:
        //   * any edge cover C bounds nu by |C| (one distinct cover edge per
        //     packing triangle), and a greedy cover is such a C;
        //   * a packing uses 3 edges per triangle, so nu <= |available edges|/3.
        int ub = 0;
        {
            uint64_t avail = 0;
            for (int i = start; i < ntri; ++i)
                if (!(T[i].mask & used)) avail |= T[i].mask;
            ub = __builtin_popcountll(avail) / 3;
            // greedy cover of the remaining triangles
            bool alive[MAXT];
            int left = 0;
            for (int i = start; i < ntri; ++i) {
                alive[i] = !(T[i].mask & used);
                left += alive[i];
            }
            int cnt[MAXE];
            int cover = 0;
            while (left > 0) {
                for (int e = 0; e < MAXE; ++e) cnt[e] = 0;
                for (int i = start; i < ntri; ++i) {
                    if (!alive[i]) continue;
                    ++cnt[T[i].e[0]];
                    ++cnt[T[i].e[1]];
                    ++cnt[T[i].e[2]];
                }
                int best = -1, bestc = -1;
                for (int e = 0; e < MAXE; ++e)
                    if (cnt[e] > bestc) { bestc = cnt[e]; best = e; }
                if (bestc <= 0) break;
                ++cover;
                for (int i = start; i < ntri; ++i)
                    if (alive[i] && ((T[i].mask >> best) & 1)) { alive[i] = false; --left; }
            }
            ub = std::min(ub, cover);
        }
        if ((int)nu_cur.size() + ub <= nu_best) return;
        int i = start;
        while (i < ntri && (T[i].mask & used)) ++i;
        if (i == ntri) {
            nu_best = (int)nu_cur.size();
            nu_sol = nu_cur;
            return;
        }
        nu_cur.push_back(i);
        nu_rec(i + 1, used | T[i].mask);
        nu_cur.pop_back();
        nu_rec(i + 1, used);
    }

    void tau_rec(uint64_t u0, uint64_t u1, uint64_t u2) {
        int lb = 0;
        uint64_t used = 0;
        uint64_t w0 = u0, w1 = u1, w2 = u2;
        while (w0 | w1 | w2) {
            int i;
            if (w0) { i = __builtin_ctzll(w0); w0 &= w0 - 1; }
            else if (w1) { i = 64 + __builtin_ctzll(w1); w1 &= w1 - 1; }
            else { i = 128 + __builtin_ctzll(w2); w2 &= w2 - 1; }
            if (!(T[i].mask & used)) {
                used |= T[i].mask;
                ++lb;
            }
        }
        if ((int)tau_cur.size() + lb >= tau_best) return;
        if (!(u0 | u1 | u2)) {
            tau_best = (int)tau_cur.size();
            tau_sol = tau_cur;
            return;
        }
        int i;
        if (u0) i = __builtin_ctzll(u0);
        else if (u1) i = 64 + __builtin_ctzll(u1);
        else i = 128 + __builtin_ctzll(u2);
        int es[3] = {T[i].e[0], T[i].e[1], T[i].e[2]};
        int score[3];
        for (int k = 0; k < 3; ++k) {
            const uint64_t* em = edge_cover[es[k]];
            score[k] = __builtin_popcountll(em[0] & u0) +
                       __builtin_popcountll(em[1] & u1) +
                       __builtin_popcountll(em[2] & u2);
        }
        int ord[3] = {0, 1, 2};
        for (int a = 0; a < 3; ++a)
            for (int b = a + 1; b < 3; ++b)
                if (score[ord[b]] > score[ord[a]]) std::swap(ord[a], ord[b]);
        for (int k = 0; k < 3; ++k) {
            int e = es[ord[k]];
            const uint64_t* em = edge_cover[e];
            tau_cur.push_back(e);
            tau_rec(u0 & ~em[0], u1 & ~em[1], u2 & ~em[2]);
            tau_cur.pop_back();
        }
    }
};

static void exact_solve(const Tri* T, int ntri, Exact& ex) {
    ex.T = T;
    ex.ntri = ntri;
    ex.nu_cur.clear();
    ex.nu_best = pack_best(T, ntri, &ex.nu_sol);
    ex.nu_rec(0, 0);

    ex.tau_sol.clear();
    ex.tau_cur.clear();
    ex.tau_best = cover_greedy(T, ntri, &ex.tau_sol);
    for (int e = 0; e < MAXE; ++e)
        ex.edge_cover[e][0] = ex.edge_cover[e][1] = ex.edge_cover[e][2] = 0;
    for (int i = 0; i < ntri; ++i) {
        for (int k = 0; k < 3; ++k) {
            int e = T[i].e[k];
            if (i < 64) ex.edge_cover[e][0] |= 1ull << i;
            else if (i < 128) ex.edge_cover[e][1] |= 1ull << (i - 64);
            else ex.edge_cover[e][2] |= 1ull << (i - 128);
        }
    }
    uint64_t u0 = 0, u1 = 0, u2 = 0;
    for (int i = 0; i < ntri; ++i) {
        if (i < 64) u0 |= 1ull << i;
        else if (i < 128) u1 |= 1ull << (i - 64);
        else u2 |= 1ull << (i - 128);
    }
    ex.tau_rec(u0, u1, u2);
}

// ---------------------------------------------------------------------------
// Aggregation
// ---------------------------------------------------------------------------
struct SweepStats {
    uint64_t graphs = 0, triangle_free = 0, certified = 0, boundary = 0;
    uint64_t fallback = 0, counterexamples = 0, certs = 0;
    int64_t max_slack = INT64_MIN;

    void merge(const SweepStats& o) {
        graphs += o.graphs;
        triangle_free += o.triangle_free;
        certified += o.certified;
        boundary += o.boundary;
        fallback += o.fallback;
        counterexamples += o.counterexamples;
        certs += o.certs;
        max_slack = std::max(max_slack, o.max_slack);
    }
};

struct ExactStats {
    uint64_t graphs = 0, triangle_free = 0;
    int64_t max_d = INT64_MIN, min_d = INT64_MAX;
    int64_t max_nu = 0, max_tau = 0;
    uint64_t extremal = 0;
    uint64_t k4free = 0;
    int k4_best_tau = 0, k4_best_nu = 1;
    std::map<uint64_t, uint64_t> hist;

    void merge(const ExactStats& o) {
        graphs += o.graphs;
        triangle_free += o.triangle_free;
        max_d = std::max(max_d, o.max_d);
        min_d = std::min(min_d, o.min_d);
        max_nu = std::max(max_nu, o.max_nu);
        max_tau = std::max(max_tau, o.max_tau);
        extremal += o.extremal;
        k4free += o.k4free;
        if ((int64_t)o.k4_best_tau * k4_best_nu > (int64_t)k4_best_tau * o.k4_best_nu) {
            k4_best_tau = o.k4_best_tau;
            k4_best_nu = o.k4_best_nu;
        }
        for (auto& kv : o.hist) hist[kv.first] += kv.second;
    }
};

static std::string edge_pair(const Graph& g, int e) {
    for (int a = 0; a < g.n; ++a)
        for (int b = a + 1; b < g.n; ++b)
            if (g.eid[a][b] == e) return std::to_string(a) + " " + std::to_string(b);
    return "? ?";
}

static std::string packing_str(const Tri* T, const std::vector<int>& packing) {
    std::string s;
    for (int i : packing) {
        if (!s.empty()) s += ';';
        s += std::to_string(T[i].v[0]) + " " + std::to_string(T[i].v[1]) + " " +
             std::to_string(T[i].v[2]);
    }
    return s;
}

static std::string cover_str(const Graph& g, const std::vector<int>& cover) {
    std::string s;
    for (int e : cover) {
        if (!s.empty()) s += ';';
        s += edge_pair(g, e);
    }
    return s;
}

static bool has_k4(const Graph& g) {
    for (int u = 0; u < g.n; ++u) {
        for (int v = u + 1; v < g.n; ++v) {
            if (!((g.adj[u] >> v) & 1)) continue;
            uint16_t c = (uint16_t)(g.adj[u] & g.adj[v]);
            while (c) {
                int w = __builtin_ctz(c);
                c &= (uint16_t)(c - 1);
                if (g.adj[w] & c) return true;
            }
        }
    }
    return false;
}

// ---------------------------------------------------------------------------
// Options and per-thread context
// ---------------------------------------------------------------------------
struct Options {
    bool exact = false;
    bool emit_extremal = false;
    int max_n = MAXN;
    int cert_every = 0;
};

struct Fnv {
    uint64_t h = 1469598103934665603ull;
    void add(const char* s, int len) {
        for (int i = 0; i < len; ++i) {
            h ^= (unsigned char)s[i];
            h *= 1099511628211ull;
        }
    }
};

struct Ctx {
    std::vector<SweepStats> ss;
    std::vector<ExactStats> es;
    std::vector<std::pair<uint64_t, std::string>> certs;
    Exact ex;
    Tri T[MAXT];

    Ctx() : ss(MAXN + 1), es(MAXN + 1) {}
};

static void process_line(const char* line, int len, uint64_t seq, Ctx& ctx,
                         const Options& opt) {
    Graph g;
    if (!parse_graph6(line, len, g)) {
        fprintf(stderr, "bad graph6: %s\n", line);
        return;
    }
    if (g.n > opt.max_n) return;
    int ntri = enum_triangles(g, ctx.T);
    const Tri* T = ctx.T;

    if (!opt.exact) {
        SweepStats& st = ctx.ss[g.n];
        st.graphs++;
        if (ntri == 0) {
            st.triangle_free++;
            st.certified++;
            if (st.max_slack < 0) st.max_slack = 0;
            return;
        }
        std::vector<int> packing;
        int p = pack_best(T, ntri, &packing);
        std::vector<int> cover;
        int c = cover_greedy(T, ntri, &cover);
        if (c > 2 * p) {
            st.fallback++;
            exact_solve(T, ntri, ctx.ex);
            if (ctx.ex.tau_best > 2 * ctx.ex.nu_best) {
                st.counterexamples++;
                fprintf(stderr, "COUNTEREXAMPLE n=%d %s nu=%d tau=%d\n", g.n, line,
                        ctx.ex.nu_best, ctx.ex.tau_best);
            }
            p = ctx.ex.nu_best;
            c = ctx.ex.tau_best;
            packing = ctx.ex.nu_sol;
            cover = ctx.ex.tau_sol;
        }
        int64_t slack = 2 * (int64_t)p - (int64_t)c;
        if (slack < 0)
            fprintf(stderr, "CERTIFICATE FAILURE n=%d %s p=%d c=%d\n", g.n, line, p, c);
        st.max_slack = std::max(st.max_slack, slack);
        if (c == 2 * p) st.boundary++;
        st.certified++;
        if (opt.cert_every && (seq % (uint64_t)opt.cert_every) == 0) {
            ctx.certs.emplace_back(seq, std::string(line) + " P=" + packing_str(T, packing) +
                                            " C=" + cover_str(g, cover));
        } else if (c == 2 * p) {
            ctx.certs.emplace_back(seq, std::string(line) + " P=" + packing_str(T, packing) +
                                            " C=" + cover_str(g, cover));
        }
        return;
    }

    ExactStats& st = ctx.es[g.n];
    st.graphs++;
    if (ntri == 0) {
        st.triangle_free++;
        st.max_d = std::max<int64_t>(st.max_d, 0);
        st.min_d = std::min<int64_t>(st.min_d, 0);
        st.hist[0]++;
        return;
    }
    exact_solve(T, ntri, ctx.ex);
    int64_t d = (int64_t)ctx.ex.tau_best - 2 * (int64_t)ctx.ex.nu_best;
    st.max_d = std::max(st.max_d, d);
    st.min_d = std::min(st.min_d, d);
    st.max_nu = std::max<int64_t>(st.max_nu, ctx.ex.nu_best);
    st.max_tau = std::max<int64_t>(st.max_tau, ctx.ex.tau_best);
    st.hist[((uint64_t)ctx.ex.nu_best << 32) | (uint32_t)ctx.ex.tau_best]++;
    if (ctx.ex.nu_best > 0 && ctx.ex.tau_best == 2 * ctx.ex.nu_best) {
        st.extremal++;
        if (opt.emit_extremal) {
            char buf[128];
            snprintf(buf, sizeof buf, " %d %d", ctx.ex.nu_best, ctx.ex.tau_best);
            ctx.certs.emplace_back(seq, std::string(line) + buf);
        }
    }
    if (!has_k4(g) && ctx.ex.nu_best > 0) {
        st.k4free++;
        if ((int64_t)ctx.ex.tau_best * st.k4_best_nu >
            (int64_t)st.k4_best_tau * ctx.ex.nu_best) {
            st.k4_best_tau = ctx.ex.tau_best;
            st.k4_best_nu = ctx.ex.nu_best;
        }
    }
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------
int main(int argc, char** argv) {
    std::string mode;
    Options opt;
    int threads = 1;
    const char* cert_file = nullptr;
    const char* extremal_file = nullptr;
    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        if (a == "sweep" || a == "exact") mode = a;
        else if (a == "--max-n" && i + 1 < argc) opt.max_n = atoi(argv[++i]);
        else if (a == "--cert-every" && i + 1 < argc) opt.cert_every = atoi(argv[++i]);
        else if (a == "--cert-file" && i + 1 < argc) cert_file = argv[++i];
        else if (a == "--extremal-out" && i + 1 < argc) extremal_file = argv[++i];
        else if (a == "--threads" && i + 1 < argc) threads = atoi(argv[++i]);
        else {
            fprintf(stderr, "unknown argument: %s\n", argv[i]);
            return 2;
        }
    }
    if (mode.empty()) {
        fprintf(stderr, "usage: %s sweep|exact [options] < graph6\n", argv[0]);
        return 2;
    }
    opt.exact = (mode == "exact");
    if (extremal_file) {
        opt.emit_extremal = true;
        cert_file = extremal_file;
    }
    if (threads < 1) threads = 1;

    // bounded queue of blocks of lines
    constexpr size_t BLOCK = 4096;
    constexpr size_t MAX_BLOCKS = 8;
    std::mutex mu;
    std::condition_variable cv_not_empty, cv_not_full;
    std::deque<std::vector<std::string>> queue;
    bool eof = false;
    std::vector<Ctx> ctxs(threads);
    uint64_t fnv[MAXN + 1] = {0};

    auto worker = [&](int tid) {
        Ctx& ctx = ctxs[tid];
        for (;;) {
            std::vector<std::string> block;
            {
                std::unique_lock<std::mutex> lk(mu);
                cv_not_empty.wait(lk, [&] { return !queue.empty() || eof; });
                if (queue.empty()) {
                    if (eof) return;
                    continue;
                }
                block = std::move(queue.front());
                queue.pop_front();
                cv_not_full.notify_one();
            }
            for (auto& s : block) {
                // sequence number is encoded in the line prefix
                uint64_t seq = strtoull(s.c_str(), nullptr, 10);
                const char* g6 = strchr(s.c_str(), ' ') + 1;
                process_line(g6, (int)strlen(g6), seq, ctx, opt);
            }
        }
    };

    std::vector<std::thread> pool;
    for (int t = 1; t < threads; ++t) pool.emplace_back(worker, t);

    // reader / dispatcher (also worker 0 after feeding is done)
    {
        std::thread reader([&] { worker(0); });
        char line[256];
        uint64_t seq = 0;
        Fnv hfnv[MAXN + 1];
        std::vector<std::string> block;
        block.reserve(BLOCK);
        while (fgets(line, sizeof line, stdin)) {
            int len = (int)strlen(line);
            while (len > 0 && (line[len - 1] == '\n' || line[len - 1] == '\r'))
                line[--len] = 0;
            if (len == 0 || line[0] == '>') continue;
            {
                int nn = (unsigned char)line[0] - 63;
                if (nn >= 0 && nn <= MAXN && nn <= opt.max_n) hfnv[nn].add(line, len);
            }
            char buf[300];
            snprintf(buf, sizeof buf, "%" PRIu64 " %s", seq++, line);
            block.emplace_back(buf);
            if (block.size() == BLOCK) {
                std::unique_lock<std::mutex> lk(mu);
                cv_not_full.wait(lk, [&] { return queue.size() < MAX_BLOCKS; });
                queue.push_back(std::move(block));
                block = {};
                block.reserve(BLOCK);
                cv_not_empty.notify_one();
            }
        }
        {
            std::unique_lock<std::mutex> lk(mu);
            if (!block.empty()) queue.push_back(std::move(block));
            eof = true;
        }
        cv_not_empty.notify_all();
        reader.join();
        for (int n = 1; n <= MAXN; ++n) fnv[n] = hfnv[n].h;
    }
    for (auto& t : pool) t.join();

    // merge
    std::vector<SweepStats> ss(MAXN + 1);
    std::vector<ExactStats> es(MAXN + 1);
    std::vector<std::pair<uint64_t, std::string>> certs;
    for (auto& c : ctxs) {
        for (int n = 1; n <= MAXN; ++n) {
            ss[n].merge(c.ss[n]);
            es[n].merge(c.es[n]);
        }
        certs.insert(certs.end(), c.certs.begin(), c.certs.end());
    }
    std::sort(certs.begin(), certs.end(),
              [](const auto& a, const auto& b) { return a.first < b.first; });
    if (cert_file) {
        FILE* f = fopen(cert_file, "w");
        if (!f) {
            fprintf(stderr, "cannot open %s\n", cert_file);
            return 2;
        }
        for (auto& c : certs) fprintf(f, "%s\n", c.second.c_str());
        fclose(f);
    }

    for (int n = 1; n <= MAXN; ++n) {
        if (!opt.exact) {
            SweepStats& st = ss[n];
            if (!st.graphs) continue;
            printf("{\"mode\":\"sweep\",\"n\":%d,\"graphs\":%" PRIu64
                   ",\"triangle_free\":%" PRIu64 ",\"certified\":%" PRIu64
                   ",\"boundary_2P_eq_C\":%" PRIu64 ",\"fallbacks\":%" PRIu64
                   ",\"counterexamples\":%" PRIu64 ",\"max_slack\":%" PRId64
                   ",\"fnv64\":\"0x%016" PRIx64 "\",\"certs_emitted\":%" PRIu64 "}\n",
                   n, st.graphs, st.triangle_free, st.certified, st.boundary,
                   st.fallback, st.counterexamples, st.max_slack, fnv[n], st.certs);
        } else {
            ExactStats& st = es[n];
            if (!st.graphs) continue;
            printf("{\"mode\":\"exact\",\"n\":%d,\"graphs\":%" PRIu64
                   ",\"triangle_free\":%" PRIu64
                   ",\"max_tau_minus_2nu\":%" PRId64 ",\"min_tau_minus_2nu\":%" PRId64
                   ",\"max_nu\":%" PRId64 ",\"max_tau\":%" PRId64
                   ",\"extremal_tau_eq_2nu\":%" PRIu64 ",\"k4free\":%" PRIu64
                   ",\"k4free_best_tau\":%d,\"k4free_best_nu\":%d"
                   ",\"fnv64\":\"0x%016" PRIx64 "\"}\n",
                   n, st.graphs, st.triangle_free, st.max_d, st.min_d, st.max_nu,
                   st.max_tau, st.extremal, st.k4free, st.k4_best_tau, st.k4_best_nu,
                   fnv[n]);
            for (auto& kv : st.hist)
                printf("  hist n=%d nu=%" PRIu64 " tau=%" PRIu64 " count=%" PRIu64 "\n",
                       n, (uint64_t)(kv.first >> 32), (uint64_t)(kv.first & 0xffffffffull),
                       kv.second);
        }
    }
    return 0;
}
