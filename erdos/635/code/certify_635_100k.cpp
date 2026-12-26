#include <iostream>
#include <vector>
#include <algorithm>
#include <cassert>
#include <chrono>

using namespace std;

bool certify_exact(int N, bool verbose = false) {
    vector<vector<int>> odd_divs(N + 1);
    for (int d = 3; d <= N; d += 2) {
        for (int m = 2 * d; m <= N; m += 2 * d) {
            odd_divs[m].push_back(d);
        }
    }
    vector<int> odd_d(N + 1, 0);
    vector<int> cov_cnt(N + 1, 0);

    auto assign = [&](int o, int d) {
        odd_d[o] = d;
        if (o - d >= 2) cov_cnt[o - d]++;
        if (o + d <= N) cov_cnt[o + d]++;
    };
    auto unassign = [&](int o) {
        int d = odd_d[o];
        odd_d[o] = 0;
        if (o - d >= 2) cov_cnt[o - d]--;
        if (o + d <= N) cov_cnt[o + d]--;
    };
    auto is_pow2 = [](int x) { return (x & (x - 1)) == 0; };

    vector<int> failed;
    for (int b = (N % 2 == 0 ? N : N - 1); b >= 2; b -= 2) {
        if (is_pow2(b) || cov_cnt[b] > 0) continue;
        bool ok = false;
        for (int d : odd_divs[b]) {
            if (b + d <= N && odd_d[b + d] == 0) {
                assign(b + d, d);
                ok = true;
                break;
            }
            if (b - d >= 1 && odd_d[b - d] == 0) {
                assign(b - d, d);
                ok = true;
                break;
            }
        }
        if (!ok) failed.push_back(b);
    }

    struct Move { int o, old_d, new_d; };
    vector<Move> log;
    vector<char> in_path(N + 1, 0);

    auto do_assign = [&](int o, int new_d) {
        int old_d = odd_d[o];
        log.push_back({o, old_d, new_d});
        if (old_d != 0) unassign(o);
        if (new_d != 0) assign(o, new_d);
    };
    auto rollback = [&](size_t sz) {
        while (log.size() > sz) {
            auto m = log.back(); log.pop_back();
            if (odd_d[m.o] != 0) unassign(m.o);
            if (m.old_d != 0) assign(m.o, m.old_d);
        }
    };

    int nodes = 0;
    auto dfs = [&](auto&& self, int b, int depth) -> bool {
        if (cov_cnt[b] > 0) return true;
        for (int d : odd_divs[b]) {
            for (int o : {b + d, b - d}) {
                if (o >= 1 && o <= N && odd_d[o] == 0) {
                    do_assign(o, d);
                    return true;
                }
            }
        }
        if (depth == 0 || ++nodes > 50000) return false;
        for (int d : odd_divs[b]) {
            for (int o : {b + d, b - d}) {
                if (o < 1 || o > N || in_path[o]) continue;
                in_path[o] = 1;
                size_t snap = log.size();
                int d_old = odd_d[o];
                do_assign(o, d);
                int b1 = (o - d_old >= 2 && !is_pow2(o - d_old) && cov_cnt[o - d_old] == 0) ? (o - d_old) : 0;
                int b2 = (o + d_old <= N && !is_pow2(o + d_old) && cov_cnt[o + d_old] == 0) ? (o + d_old) : 0;
                bool ok = true;
                if (b1 && !self(self, b1, depth - 1)) ok = false;
                if (ok && b2 && !self(self, b2, depth - 1)) ok = false;
                in_path[o] = 0;
                if (ok) return true;
                rollback(snap);
            }
        }
        return false;
    };

    int still_failed = 0;
    for (int b : failed) {
        if (cov_cnt[b] > 0) continue;
        bool ok = false;
        for (int max_d = 1; max_d <= 8 && !ok; ++max_d) {
            log.clear();
            nodes = 0;
            if (dfs(dfs, b, max_d)) ok = true;
        }
        if (!ok) still_failed++;
    }

    if (still_failed == 0) {
        vector<char> check_cov(N + 1, 0);
        for (int o = 1; o <= N; o += 2) {
            int d = odd_d[o];
            if (d == 0) continue;
            if (!(d >= 3 && (d % 2 == 1) && (o % d == 0))) { still_failed = -1; break; }
            if (o - d >= 2) check_cov[o - d] = 1;
            if (o + d <= N) check_cov[o + d] = 1;
        }
        if (still_failed != -1) {
            for (int b = 2; b <= N; b += 2) {
                if (!is_pow2(b)) {
                    if (check_cov[b] != 1) { still_failed = -2; break; }
                }
            }
        }
    }
    if (verbose) {
        cout << "N=" << N << ": init_failed=" << failed.size() << ", still_failed=" << still_failed << "\n";
    }
    return still_failed == 0;
}

int main(int argc, char** argv) {
    int lo = 2, hi = 100000;
    if (argc >= 2) lo = atoi(argv[1]);
    if (argc >= 3) hi = atoi(argv[2]);
    int fail_cnt = 0;
    vector<int> fails;
    auto t0 = chrono::steady_clock::now();
    for (int N = lo; N <= hi; ++N) {
        if (!certify_exact(N, false)) {
            cout << "FAILED at N=" << N << "\n";
            fail_cnt++;
            fails.push_back(N);
            if (fail_cnt > 20) { cout << "too many failures, aborting\n"; break; }
        }
        if (N % 5000 == 0) {
            auto t1 = chrono::steady_clock::now();
            double sec = chrono::duration<double>(t1-t0).count();
            cout << "progress N=" << N << " failures=" << fail_cnt << " elapsed=" << sec << "s\n" << flush;
        }
    }
    auto t1 = chrono::steady_clock::now();
    double sec = chrono::duration<double>(t1-t0).count();
    cout << "ALL N in [" << lo << ", " << hi << "]: failures = " << fail_cnt << " elapsed=" << sec << "s\n";
    if (!fails.empty()) {
        cout << "Failed Ns:";
        for (int n : fails) cout << " " << n;
        cout << "\n";
    }
    return fail_cnt == 0 ? 0 : 1;
}
