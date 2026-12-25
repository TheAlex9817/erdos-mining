// Exhaustive exact computation of A388302 (Erdos #393).
//
// f(n) = min m >= 1 such that n! = a_1 * ... * a_t with
//        2 <= a_1 < ... < a_t = a_1 + m  (distinct positive integers).
//
// Completeness proof implemented here:
//   * n! is never a perfect power for n >= 2 (Erdos-Selfridge), so for t >= 2
//     G_t = (n!)^(1/t) is irrational and b_t := floor(G_t) < G_t < b_t + 1.
//   * Upper bound f(n) <= n-2 for n >= 3 (2*3*...*n = n!), hence t <= m+1 <= n-1.
//   * Every a_i divides n!.  With x = a_1 and G_t the geometric mean of t factors,
//     x <= G_t <= x + m <= x + (n-2), hence x is a divisor of n! in
//     [b_t - (n-3), b_t] (we use the slightly wider [b_t-(n-2), b_t]).
//   * All factors of such a factorization lie in [x, x + (n-2)].
//   * Therefore enumerating, for every t = 2..n-1, all such starting divisors x
//     and all divisors of n! in [x, x + current_best], and solving the exact
//     exponent-vector subset-product problem for each span m, is COMPLETE:
//     the smallest m found is the exact f(n), with an explicit certificate.
//
// No heuristic window restriction is used.

#include <gmp.h>
#include <algorithm>
#include <cassert>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

using namespace std;

static constexpr int MAXP = 160;
static constexpr int MAXW = 1024;

struct Z {
    mpz_t z;
    Z() { mpz_init(z); }
    Z(unsigned long v) { mpz_init_set_ui(z, v); }
    Z(const Z &o) { mpz_init_set(z, o.z); }
    Z(Z &&o) noexcept { mpz_init(z); mpz_swap(z, o.z); }
    Z &operator=(const Z &o) { mpz_set(z, o.z); return *this; }
    Z &operator=(Z &&o) noexcept { mpz_swap(z, o.z); return *this; }
    ~Z() { mpz_clear(z); }
    string str() const { return string(mpz_get_str(nullptr, 10, z)); }
};
static bool operator<(const Z &a, const Z &b) { return mpz_cmp(a.z, b.z) < 0; }
static bool operator==(const Z &a, const Z &b) { return mpz_cmp(a.z, b.z) == 0; }

struct Solver {
    int n, P;
    int primes[MAXP];
    int E[MAXP];
    double logp[MAXP];
    mpz_t fact, cur;

    int k;
    int vitem[MAXW][MAXP];
    int target[MAXP];
    int suf[MAXW + 1][MAXP];
    double litem[MAXW], sufLog[MAXW + 1];
    int sel[MAXW];
    long long nodes;

    void init(int nn) {
        n = nn;
        mpz_init(fact); mpz_fac_ui(fact, n);
        mpz_init(cur);
        P = 0;
        for (int d = 2; d <= n; ++d) {
            bool pr = true;
            for (int q = 2; q * q <= d; ++q) if (d % q == 0) { pr = false; break; }
            if (pr) {
                primes[P] = d;
                logp[P] = log((double)d);
                int e = 0;
                long long pk = d;
                while (pk <= n) {
                    e += n / pk;
                    if (pk > n / d) break;
                    pk *= d;
                }
                E[P] = e;
                ++P;
            }
        }
        assert(P <= MAXP);
    }
    void clear() { mpz_clear(fact); mpz_clear(cur); }

    void factorDiv(mpz_srcptr d, int out[MAXP]) {
        mpz_set(cur, d);
        for (int p = 0; p < P; ++p) {
            out[p] = 0;
            while (mpz_divisible_ui_p(cur, (unsigned long)primes[p])) {
                ++out[p];
                mpz_divexact_ui(cur, cur, (unsigned long)primes[p]);
            }
        }
        assert(mpz_cmp_ui(cur, 1) == 0);
    }

    bool allZero() const {
        for (int p = 0; p < P; ++p) if (target[p] != 0) return false;
        return true;
    }

    bool dfs(int pos, double logRem) {
        ++nodes;
        if (logRem > sufLog[pos] + 1e-6) return false;
        for (int p = 0; p < P; ++p)
            if (target[p] > suf[pos][p]) return false;
        if (allZero()) return true;
        if (pos >= k) return false;

        bool fits = true;
        for (int p = 0; p < P; ++p)
            if (vitem[pos][p] > target[p]) { fits = false; break; }
        if (fits) {
            for (int p = 0; p < P; ++p) target[p] -= vitem[pos][p];
            sel[pos] = 1;
            if (dfs(pos + 1, logRem - litem[pos])) return true;
            sel[pos] = 0;
            for (int p = 0; p < P; ++p) target[p] += vitem[pos][p];
        }
        if (dfs(pos + 1, logRem)) return true;
        return false;
    }

    void buildSuf() {
        for (int p = 0; p < P; ++p) suf[k][p] = 0;
        sufLog[k] = 0;
        for (int i = k - 1; i >= 0; --i) {
            for (int p = 0; p < P; ++p) suf[i][p] = suf[i + 1][p] + vitem[i][p];
            sufLog[i] = sufLog[i + 1] + litem[i];
        }
    }
};

struct Div {
    Z d;
    int v[MAXP];
    double logd;
};

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "usage: search_exact n_min n_max [out_file] [flush_every]\n");
        return 1;
    }
    int nmin = atoi(argv[1]), nmax = atoi(argv[2]);
    string outpath = argv[3];
    int cpevery = argc >= 5 ? atoi(argv[4]) : 0;
    ofstream fout(outpath, ios::app);
    ostream &out = fout;

    auto tstart = chrono::steady_clock::now();
    for (int n = nmin; n <= nmax; ++n) {
        auto tn0 = chrono::steady_clock::now();
        Solver S; S.init(n);
        int best = (n >= 3) ? n - 2 : 1;
        vector<Z> bestSol;
        for (int d = 2; d <= n; ++d) bestSol.push_back(Z(d));
        if (n == 2) { bestSol.insert(bestSol.begin(), Z(1)); }

        if (n >= 3) {
            vector<pair<Z, Z>> ivs;
            vector<Z> bs;
            for (int t = 2; t <= n - 1; ++t) {
                mpz_t b, lo, hi; mpz_init(b); mpz_init(lo); mpz_init(hi);
                mpz_root(b, S.fact, t);
                mpz_set_ui(lo, (unsigned long)(n - 2));
                if (mpz_cmp(b, lo) > 0) mpz_sub(lo, b, lo); else mpz_set_ui(lo, 2);
                mpz_add_ui(hi, b, (unsigned long)(n - 2));
                Z zlo, zhi, zb;
                mpz_set(zlo.z, lo); mpz_set(zhi.z, hi); mpz_set(zb.z, b);
                ivs.push_back({zlo, zhi});
                bs.push_back(zb);
                mpz_clear(b); mpz_clear(lo); mpz_clear(hi);
            }
            sort(bs.begin(), bs.end());
            sort(ivs.begin(), ivs.end(), [](const pair<Z, Z> &a, const pair<Z, Z> &b) {
                return a.first < b.first;
            });
            vector<pair<Z, Z>> merged;
            for (auto &iv : ivs) {
                if (!merged.empty() && !(merged.back().second < iv.first)) {
                    // overlapping: extend current range
                    if (merged.back().second < iv.second) merged.back().second = iv.second;
                } else {
                    merged.push_back(iv);
                }
            }
            ivs.clear();

            // Enumerate all divisors of n! in union of [A_j, B_j + best]
            vector<Div> D;
            Z d, lim;
            for (auto &rg : merged) {
                mpz_add_ui(lim.z, rg.second.z, (unsigned long)best);
                mpz_set(d.z, rg.first.z);
                while (mpz_cmp(d.z, lim.z) <= 0) {
                    if (mpz_divisible_p(S.fact, d.z)) {
                        Div item;
                        item.d = d;
                        S.factorDiv(d.z, item.v);
                        double dd = mpz_get_d(d.z);
                        if (dd <= 0) dd = 1;
                        item.logd = log(dd);
                        D.push_back(item);
                    }
                    mpz_add_ui(d.z, d.z, 1);
                }
            }
            sort(D.begin(), D.end(), [](const Div &a, const Div &b) { return a.d < b.d; });
            D.erase(unique(D.begin(), D.end(), [](const Div &a, const Div &b) { return a.d == b.d; }),
                    D.end());

            vector<int> xidx;
            // x is a valid start iff b_t - (n-2) <= x <= b_t for some t (bs sorted ascending)
            for (int i = 0; i < (int)D.size(); ++i) {
                auto it = lower_bound(bs.begin(), bs.end(), D[i].d);
                if (it != bs.end()) {
                    Z diff;
                    mpz_sub(diff.z, it->z, D[i].d.z);
                    if (mpz_cmp_ui(diff.z, (unsigned long)(n - 2)) <= 0) xidx.push_back(i);
                }
            }
            merged.clear(); bs.clear();

            long long totalNodes = 0, divPass = 0, dfsCalls = 0;
            for (int xi : xidx) {
                if (best <= 1) break;
                const Div &start = D[xi];
                Z xlim;
                mpz_add_ui(xlim.z, start.d.z, (unsigned long)best);
                vector<int> widx;
                for (int j = xi + 1; j < (int)D.size() && !(xlim < D[j].d); ++j)
                    widx.push_back(j);
                int wlen = (int)widx.size() + 1;
                if (wlen > MAXW) { fprintf(stderr, "MAXW exceeded n=%d (%d)\n", n, wlen); return 3; }

                int pref[MAXW + 1][MAXP];
                for (int p = 0; p < S.P; ++p) pref[0][p] = start.v[p];
                for (int j = 0; j < (int)widx.size(); ++j)
                    for (int p = 0; p < S.P; ++p) pref[j + 1][p] = pref[j][p] + D[widx[j]].v[p];

                for (int m = 1; m <= best; ++m) {
                    Z xm;
                    mpz_add_ui(xm.z, start.d.z, (unsigned long)m);
                    int jmax = -1;
                    for (int j = 0; j < (int)widx.size(); ++j)
                        if (D[widx[j]].d == xm) { jmax = j + 1; break; }
                    if (jmax < 0) continue;
                    int U[MAXP];
                    bool ok = true;
                    for (int p = 0; p < S.P; ++p) {
                        U[p] = pref[jmax][p] - S.E[p];
                        if (U[p] < 0) { ok = false; break; }
                    }
                    if (!ok) continue;
                    ++divPass;

                    vector<int> idx;
                    for (int j = 1; j < jmax; ++j) {
                        bool fits = true;
                        for (int p = 0; p < S.P; ++p) if (D[widx[j - 1]].v[p] > U[p]) { fits = false; break; }
                        if (fits) idx.push_back(j);
                    }
                    sort(idx.begin(), idx.end(), [&](int a, int b) {
                        int pa = 0, pb = 0;
                        for (int p = 0; p < S.P; ++p) {
                            if (D[widx[a - 1]].v[p]) pa = p;
                            if (D[widx[b - 1]].v[p]) pb = p;
                        }
                        if (pa != pb) return pa > pb;
                        return D[widx[b - 1]].d < D[widx[a - 1]].d;
                    });
                    S.k = (int)idx.size();
                    if (S.k > MAXW) continue;
                    double lsum = 0;
                    for (int p = 0; p < S.P; ++p) { S.target[p] = U[p]; lsum += (double)U[p] * S.logp[p]; }
                    for (int i = 0; i < S.k; ++i) {
                        const Div &it = D[widx[idx[i] - 1]];
                        for (int p = 0; p < S.P; ++p) S.vitem[i][p] = it.v[p];
                        S.litem[i] = it.logd;
                    }
                    S.buildSuf();
                    for (int i = 0; i < S.k; ++i) S.sel[i] = 0;
                    S.nodes = 0;
                    ++dfsCalls;
                    if (S.dfs(0, lsum)) {
                        vector<Z> sol;
                        sol.push_back(start.d);
                        sol.push_back(xm);
                        for (int j = 1; j < jmax; ++j) {
                            bool fits = true;
                            for (int p = 0; p < S.P; ++p) if (D[widx[j - 1]].v[p] > U[p]) { fits = false; break; }
                            if (!fits) sol.push_back(D[widx[j - 1]].d);
                        }
                        for (int i = 0; i < S.k; ++i) if (!S.sel[i]) sol.push_back(D[widx[idx[i] - 1]].d);
                        sort(sol.begin(), sol.end());
                        mpz_t prod; mpz_init_set_ui(prod, 1);
                        for (auto &q : sol) mpz_mul(prod, prod, q.z);
                        if (mpz_cmp(prod, S.fact) != 0) {
                            gmp_printf("MISMATCH n=%d x=%Zd m=%d\n", n, start.d.z, m);
                            return 2;
                        }
                        mpz_clear(prod);
                        best = m;
                        bestSol = sol;
                        break;
                    }
                    totalNodes += S.nodes;
                }
            }
            out << "n=" << n << " a=" << best << " t=" << bestSol.size()
                << " divs=" << D.size() << " cands=" << xidx.size()
                << " divPass=" << divPass << " dfsCalls=" << dfsCalls
                << " nodes=" << totalNodes
                << " time=" << chrono::duration<double>(chrono::steady_clock::now() - tn0).count() << "s"
                << " total=" << chrono::duration<double>(chrono::steady_clock::now() - tstart).count() << "s"
                << " sol=[";
            for (size_t i = 0; i < bestSol.size(); ++i) {
                if (i) out << ",";
                out << bestSol[i].str();
            }
            out << "]" << endl;
        } else {
            out << "n=" << n << " a=" << best << " t=" << bestSol.size()
                << " divs=0 cands=0 divPass=0 dfsCalls=0 nodes=0 time=0s"
                << " total=" << chrono::duration<double>(chrono::steady_clock::now() - tstart).count() << "s"
                << " sol=[" << bestSol[0].str() << "," << bestSol[1].str() << "]" << endl;
        }
        if (cpevery && (n % cpevery == 0)) out.flush();
        S.clear();
    }
    return 0;
}
