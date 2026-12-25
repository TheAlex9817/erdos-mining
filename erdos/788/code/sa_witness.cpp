// Stochastic local-search witness finder for upper bounds on g(N).
// NOT a proof of optimality: it only produces an explicit T and then computes
// alpha(G_T) exactly.  N <= 63, sums <= 125 use unsigned __int128 masks.
// Usage: sa_witness N K seed seconds
#include <bits/stdc++.h>
using namespace std;

int N, K; uint64_t compAdj[64]; int bestClique, cutoff;


static inline void colorSort(uint64_t P, vector<int>& ord_, vector<int>& col_){
    int c = 0; uint64_t rem = P;
    while(rem){
        c++; uint64_t avail = rem;
        while(avail){
            int v = __builtin_ctzll(avail);
            ord_.push_back(v); col_.push_back(c);
            rem &= ~(1ull << v); avail &= ~(1ull << v); avail &= ~compAdj[v];
        }
    }
}
void expand(uint64_t P, int sz){
    if(bestClique >= cutoff) return;
    if(!P){ if(sz > bestClique) bestClique = sz; return; }
    vector<int> ord_, col_; colorSort(P, ord_, col_);
    for(int i = (int)ord_.size() - 1; i >= 0; i--){
        if(sz + col_[i] <= bestClique) return;
        int v = ord_[i]; if(!(P & (1ull << v))) continue;
        expand(P & compAdj[v], sz + 1);
        if(bestClique >= cutoff) return;
        P &= ~(1ull << v);
    }
}
int alpha(unsigned __int128 T){
    for(int i = 0; i < N; i++){
        uint64_t a = 0; int vi = i + 1;
        for(int j = 0; j < N; j++) if(i != j){
            int s = vi + j + 1;
            if(!((T >> s) & 1)) a |= 1ull << j;
        }
        compAdj[i] = a;
    }
    bestClique = 0; cutoff = 1000000;
    uint64_t all = (N == 64) ? ~0ull : ((1ull << N) - 1);
    expand(all, 0);
    return bestClique;
}
int main(int argc, char** argv){
    N = atoi(argv[1]); K = atoi(argv[2]);
    unsigned long long seed = argc > 3 ? strtoull(argv[3], 0, 10) : 12345ULL;
    double seconds = argc > 4 ? atof(argv[4]) : 5.0;
    mt19937_64 rng(seed);
    int lo = 3, hi = 2 * N - 1;
    int globalBest = N + 1; unsigned __int128 globalT = 0;
    auto t0 = chrono::steady_clock::now();
    while(chrono::duration<double>(chrono::steady_clock::now() - t0).count() < seconds){
        vector<int> cur;
        while((int)cur.size() < K){
            int s = lo + rng() % (hi - lo + 1);
            if(find(cur.begin(), cur.end(), s) == cur.end()) cur.push_back(s);
        }
        unsigned __int128 T = 0; for(int s : cur) T |= ((unsigned __int128)1) << s;
        int curval = alpha(T);
        double temp = 1.5;
        for(int it = 0; it < 20000; it++){
            if(chrono::duration<double>(chrono::steady_clock::now() - t0).count() >= seconds) break;
            int out = cur[rng() % K], in;
            do { in = lo + rng() % (hi - lo + 1); } while(find(cur.begin(), cur.end(), in) != cur.end());
            unsigned __int128 T2 = T;
            T2 &= ~(((unsigned __int128)1) << out);
            T2 |= ((unsigned __int128)1) << in;
            int v2 = alpha(T2);
            if(v2 <= curval || (double)(rng() % 1000000) / 1e6 < exp((curval - v2) / temp)){
                T = T2; curval = v2;
                for(int& s : cur) if(s == out){ s = in; break; }
                if(curval < globalBest){ globalBest = curval; globalT = T; }
            }
            temp *= 0.9995;
            if(temp < 0.05) temp = 0.5 + 0.8 * (double)(rng() % 1000) / 1000.0;
        }
    }
    vector<int> ts;
    for(int s = lo; s <= hi; s++) if((globalT >> s) & 1) ts.push_back(s);
    printf("N=%d n=%d K=%d alpha=%d value=%d T=", N, N + 1, K, globalBest, K + globalBest);
    for(int i = 0; i < (int)ts.size(); i++) printf("%d%s", ts[i], i + 1 < (int)ts.size() ? "," : "");
    printf("\n");
}
