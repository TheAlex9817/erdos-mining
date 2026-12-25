// Minimal command-line wrapper around the PACE 2019 exact MIS
// branch-and-reduce kernel (Hespe, Lamm, Schulz, Strash).
// Input: first line "n m", then m 1-based undirected edges.
// Output: "OPT <size> ret <solver_ret> time <sec>" and "SOL <1-based vertices>".
#include <bits/stdc++.h>
#include "branch_and_reduce_algorithm.h"
#include "mis_config.h"
#include "timer.h"
using namespace std;
int main(int argc, char** argv) {
    ios::sync_with_stdio(false); cin.tie(0);
    if (argc < 2) { cerr << "usage: bnr edgefile [timelimit] [reduction]\n"; return 1; }
    ifstream in(argv[1]);
    int n, m;
    if (!(in >> n >> m)) { cerr << "bad input\n"; return 1; }
    vector<vector<int>> adj(n);
    for (int i = 0; i < m; i++) {
        int u, v; in >> u >> v; --u; --v;
        if (u == v) continue;
        adj[u].push_back(v); adj[v].push_back(u);
    }
    for (auto& v : adj) { sort(v.begin(), v.end()); v.erase(unique(v.begin(), v.end()), v.end()); }
    double tl = argc > 2 ? atof(argv[2]) : 3600.0;
    if (argc > 3) branch_and_reduce_algorithm::REDUCTION = atoi(argv[3]);
    timer t; t.restart();
    branch_and_reduce_algorithm alg(adj, n);
    int ret = alg.solve(t, tl);
    if (ret == -1) { cout << "TIMEOUT\n"; return 2; }
    vector<bool> sol(n, false);
    alg.get_solved_is(sol);
    int cnt = 0; for (bool b : sol) if (b) cnt++;
    cout << "OPT " << cnt << " ret " << ret << " time " << t.elapsed() << "\n";
    cout << "SOL";
    for (int i = 0; i < n; i++) if (sol[i]) cout << " " << (i + 1);
    cout << "\n";
    return 0;
}
