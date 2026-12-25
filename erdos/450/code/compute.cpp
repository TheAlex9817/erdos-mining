// Exact computation of finite window thresholds y(epsilon, n) for Erdos problem 450.
//
// Definitions (see README.md):
//   D_n = {n+1, ..., 2n-1} (open interval (n, 2n));
//   f_n(m) = 1 iff some d in D_n divides m, 0 otherwise;
//   f_n is periodic mod L_n = lcm(D_n), with C_n = sum_{0 <= r < L_n} f_n(r).
//   For a window of y consecutive integers starting just after integer a:
//       W_n(a, y) = sum_{i=1..y} f_n(a+i).
//   epsilon = p/q (positive rational).  We report
//       Y(epsilon,n) = min { Y >= 1 : for all y' >= Y and all a, W_n(a,y') <= (p/q) y' },
//   or INF if no such Y exists.
//
// Periodicity reduction.  For boundary t, write t = j*L + i (0 <= i < L) and
//   P(t) = sum_{m=1..t} f_n(m),  h(i) = q P(i) - p i.
// Then Q(t) = q P(t) - p t = -j*D0 + h(i), with D0 = p L - q C.
// A failure of the window condition at (s,t) is Q(t) > Q(s).
// If epsilon <= rho = C/L (D0 <= 0), then no finite Y exists (for n >= 2).
// If D0 > 0, the maximum failing length is
//   max_{m>=0} ( m L + max { j-i : h(j)-h(i) > m D0 } ),
// and only m in {m_top, m_top-1} can maximize it, where
//   m_top = floor((Delta-1)/D0), Delta = max_i h(i) - min_i h(i).
// To see this, note that j-i lies in [-(L-1), L-1]; a candidate with
// m <= m_top-2 has length at most (m_top-1)L-1, while a pair attaining
// Delta with m = m_top has length at least (m_top-1)L+1.  For m = 0 we
// require j > i and h(j) > h(i).
//
// Build: g++ -O2 -std=c++17 -o compute compute.cpp
// Run:   nice -n 10 ./compute ../results

#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <sstream>
#include <string>
#include <vector>

using std::int32_t;
using std::int64_t;
using std::uint64_t;

static uint64_t gcd64(uint64_t a, uint64_t b) {
    while (b) { uint64_t t = a % b; a = b; b = t; }
    return a;
}

struct Eps { int p, q; };

struct Row {
    int n;
    int p, q;
    std::string status;  // "finite" or "infinite"
    int64_t y;           // Y(eps,n), 0 if infinite
    int64_t max_fail;    // Y-1 if finite
    int64_t w_start;     // witness boundary a: window (a, a+w_len)
    int64_t w_len;
    int64_t w_count;
    int64_t L;
    int64_t C;
    uint64_t rho_num;
    uint64_t rho_den;
    int64_t m_top;
    int64_t delta;
    int64_t D0;
};

static void update_best(int64_t cand_y, int64_t m, int64_t i, int64_t j,
                        int64_t &best_y, int64_t &best_m,
                        int64_t &best_i, int64_t &best_j) {
    if (cand_y > best_y) {
        best_y = cand_y; best_m = m; best_i = i; best_j = j;
    }
}

int main(int argc, char **argv) {
    std::string outdir = (argc > 1) ? argv[1] : "../results";
    int nmax = (argc > 2) ? std::atoi(argv[2]) : 9;

    const std::vector<Eps> eps_list = {
        {1,10}, {1,5}, {1,4}, {1,3}, {2,5}, {1,2},
        {3,5}, {2,3}, {3,4}, {4,5}, {9,10}, {1,1}
    };

    std::ofstream den(outdir + "/density.csv");
    assert(den.good());
    den << "n,L,C,rho_num,rho_den,rho_decimal\n";

    std::ofstream tab(outdir + "/table.csv");
    assert(tab.good());
    tab << "n,L,C,rho_num,rho_den,epsilon_num,epsilon_den,epsilon,status,y,max_failing_y,"
           "witness_start,witness_length,witness_count,m_top,delta,D0\n";

    std::ofstream js(outdir + "/certificates.json");
    assert(js.good());
    js << "{\n  \"definitions\": {\n"
       << "    \"divisor_set\": \"D_n = {n+1, ..., 2n-1}\",\n"
       << "    \"window\": \"W_n(a,y) = #{m in {a+1,...,a+y} : some d in D_n divides m}\",\n"
       << "    \"threshold\": \"Y(eps,n) = min{Y>=1 : for all y'>=Y and all integers a, W_n(a,y') <= eps*y'}, or INF\",\n"
       << "    \"epsilon_reduction\": \"eps=p/q; D0=p*L-q*C; h(i)=q*P(i)-p*i; Delta=max(h)-min(h); m_top=floor((Delta-1)/D0)\"\n"
       << "  },\n  \"rows\": [\n";

    std::vector<Row> rows;
    rows.reserve(nmax * eps_list.size());

    for (int n = 1; n <= nmax; ++n) {
        // Period L = lcm(n+1, ..., 2n-1)
        uint64_t L64 = 1;
        for (int d = n + 1; d <= 2 * n - 1; ++d) {
            uint64_t g = gcd64(L64, (uint64_t)d);
            L64 = L64 / g * (uint64_t)d;
        }
        int64_t L = (int64_t)L64;
        assert(L > 0 && L <= 100000000);  // guard memory for n <= 9

        std::vector<unsigned char> f((size_t)L, 0);
        for (int d = n + 1; d <= 2 * n - 1; ++d) {
            for (int64_t m = 0; m < L; m += d) f[(size_t)m] = 1;
        }
        int64_t C = 0;
        for (int64_t m = 0; m < L; ++m) C += f[(size_t)m];

        uint64_t g = gcd64((uint64_t)C, (uint64_t)L);
        uint64_t rho_num = (uint64_t)C / g;
        uint64_t rho_den = (uint64_t)L / g;

        double rho_dec = (double)C / (double)L;
        den << n << "," << L << "," << C << "," << rho_num << "," << rho_den << ","
            << std::fixed << std::setprecision(12) << rho_dec << "\n";

        // P[i] = sum_{r=1..i} f[r mod L], for i = 0..L-1 (positions 1..L-1).
        std::vector<int32_t> P((size_t)L, 0);
        for (int64_t i = 1; i < L; ++i) {
            P[(size_t)i] = P[(size_t)(i - 1)] + (int32_t)f[(size_t)i];
        }

        for (const auto &e : eps_list) {
            int p = e.p, q = e.q;
            int64_t D0 = (int64_t)p * L - (int64_t)q * C;
            Row row{};
            row.n = n; row.p = p; row.q = q;
            row.L = L; row.C = C;
            row.rho_num = rho_num; row.rho_den = rho_den;
            row.D0 = D0;
            row.m_top = -1; row.delta = 0;

            if (D0 <= 0) {
                row.status = "infinite";
                row.y = 0; row.max_fail = 0;
                row.w_start = -1; row.w_len = 0; row.w_count = 0;
                rows.push_back(row);
                continue;
            }

            // h[i] = q*P[i] - p*i, i=0..L-1.
            std::vector<int32_t> h((size_t)L);
            int32_t hmin = 0, hmax = 0;
            for (int64_t i = 0; i < L; ++i) {
                int64_t hv = (int64_t)q * (int64_t)P[(size_t)i] - (int64_t)p * i;
                assert(hv >= INT32_MIN && hv <= INT32_MAX);
                h[(size_t)i] = (int32_t)hv;
                if (hv < hmin) hmin = (int32_t)hv;
                if (hv > hmax) hmax = (int32_t)hv;
            }
            int64_t Delta = (int64_t)hmax - (int64_t)hmin;
            int64_t m_top = (Delta >= 1) ? (Delta - 1) / D0 : -1;
            row.delta = Delta;
            row.m_top = m_top;

            int64_t best_y = 0, best_m = -1, best_i = -1, best_j = -1;

            // Candidate m = 0: max j-i with i < j and h[j] > h[i].
            {
                std::vector<int32_t> stack;
                stack.reserve((size_t)L);
                for (int64_t i = 0; i < L; ++i) {
                    int32_t hv = h[(size_t)i];
                    if (stack.empty() || hv < h[(size_t)stack.back()]) {
                        stack.push_back((int32_t)i);
                    }
                }
                for (int64_t j = L - 1; j >= 0 && !stack.empty(); --j) {
                    while (!stack.empty() && h[(size_t)j] > h[(size_t)stack.back()]) {
                        int64_t i = stack.back();
                        stack.pop_back();
                        update_best(j - i, 0, i, j, best_y, best_m, best_i, best_j);
                    }
                }
            }

            // Candidate m in {m_top, m_top-1} intersect [1, inf).
            std::vector<int64_t> ms;
            if (m_top >= 1) ms.push_back(m_top);
            if (m_top - 1 >= 1) ms.push_back(m_top - 1);

            for (int64_t m : ms) {
                int64_t T = m * D0 + 1;  // need h[j] - h[i] >= T
                int64_t R = (int64_t)hmax - (int64_t)hmin + 1;
                assert(R > 0 && R <= 100000000);
                const int32_t INF = INT32_MAX;
                std::vector<int32_t> prefMin((size_t)R, INF);
                for (int64_t i = 0; i < L; ++i) {
                    int64_t k = (int64_t)h[(size_t)i] - (int64_t)hmin;
                    if ((int32_t)i < prefMin[(size_t)k]) prefMin[(size_t)k] = (int32_t)i;
                }
                int32_t cur = INF;
                for (int64_t k = 0; k < R; ++k) {
                    if (prefMin[(size_t)k] < cur) cur = prefMin[(size_t)k];
                    prefMin[(size_t)k] = cur;
                }
                for (int64_t j = 0; j < L; ++j) {
                    int64_t need = (int64_t)h[(size_t)j] - T;
                    if (need < (int64_t)hmin) continue;
                    if (need > (int64_t)hmax) need = hmax;
                    int64_t k = need - (int64_t)hmin;
                    int32_t i = prefMin[(size_t)k];
                    if (i == INF) continue;
                    int64_t d = j - (int64_t)i;
                    int64_t y = m * L + d;
                    if (y <= 0) continue;
                    update_best(y, m, i, j, best_y, best_m, best_i, best_j);
                }
            }

            row.status = "finite";
            row.y = best_y + 1;
            row.max_fail = best_y;
            if (best_y > 0) {
                int64_t m = best_m, i = best_i, j = best_j;
                int64_t y = m * L + (j - i);
                assert(y == best_y);
                int64_t cnt = m * C + (int64_t)P[(size_t)j] - (int64_t)P[(size_t)i];
                // Exact failing certificate: q*cnt > p*y.
                assert((int64_t)q * cnt > (int64_t)p * y);
                // Direct recount from f to catch indexing mistakes.
                int64_t cnt2 = 0;
                for (int64_t t = 0; t < y; ++t) {
                    int64_t pos = ((i + 1 + t) % L + L) % L;
                    cnt2 += f[(size_t)pos];
                }
                assert(cnt2 == cnt);
                assert(y == row.max_fail);
                row.w_start = i;
                row.w_len = y;
                row.w_count = cnt;
            } else {
                row.w_start = -1; row.w_len = 0; row.w_count = 0;
            }
            rows.push_back(row);
        }
    }

    for (size_t idx = 0; idx < rows.size(); ++idx) {
        const Row &r = rows[idx];
        double eps_dec = (double)r.p / (double)r.q;
        tab << r.n << "," << r.L << "," << r.C << "," << r.rho_num << "," << r.rho_den
            << "," << r.p << "," << r.q << "," << std::fixed << std::setprecision(12)
            << eps_dec << "," << r.status << ",";
        if (r.status == "finite") {
            tab << r.y << "," << r.max_fail << ",";
            if (r.w_len > 0) {
                tab << r.w_start << "," << r.w_len << "," << r.w_count;
            } else {
                tab << "none,0,0";
            }
            tab << "," << r.m_top << "," << r.delta << "," << r.D0;
        } else {
            tab << "INF,,none,0,0," << r.m_top << "," << r.delta << "," << r.D0;
        }
        tab << "\n";

        js << "    {\"n\":" << r.n
           << ",\"epsilon\":\"" << r.p << "/" << r.q << "\""
           << ",\"epsilon_num\":" << r.p << ",\"epsilon_den\":" << r.q
           << ",\"status\":\"" << r.status << "\"";
        if (r.status == "finite") {
            js << ",\"y\":" << r.y << ",\"max_failing_y\":" << r.max_fail;
            if (r.w_len > 0) {
                js << ",\"witness\":{\"start\":" << r.w_start
                   << ",\"length\":" << r.w_len
                   << ",\"count\":" << r.w_count << "}";
            } else {
                js << ",\"witness\":null";
            }
        } else {
            js << ",\"y\":null,\"max_failing_y\":null,\"witness\":null";
        }
        js << ",\"L\":" << r.L << ",\"C\":" << r.C
           << ",\"rho\":\"" << r.rho_num << "/" << r.rho_den << "\""
           << ",\"m_top\":" << r.m_top << ",\"delta\":" << r.delta
           << ",\"D0\":" << r.D0 << "}";
        if (idx + 1 < rows.size()) js << ",";
        js << "\n";
    }
    js << "  ]\n}\n";

    den.close(); tab.close(); js.close();
    std::cout << "WROTE " << rows.size() << " rows for n=1.." << nmax << "\n";
    std::cout << "DENSITY: " << outdir << "/density.csv\n";
    std::cout << "TABLE:   " << outdir << "/table.csv\n";
    std::cout << "CERTS:   " << outdir << "/certificates.json\n";
    return 0;
}
